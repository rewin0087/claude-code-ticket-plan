"""Git: read-only queries against one repository. Every query returns "" / [] outside a repo."""
import os
import subprocess


class Git(object):
    # the tree of an empty repository: what to diff against before the first commit
    EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

    def __init__(self, cwd):
        self.cwd = cwd

    def run(self, args, ok_codes=(0,), env=None):
        try:
            r = subprocess.run(["git", "-c", "core.quotepath=off"] + list(args), cwd=self.cwd,
                               capture_output=True, text=True, errors="replace",
                               env=dict(os.environ, **env) if env else None)
        except OSError:
            return ""
        return r.stdout if r.returncode in ok_codes else ""

    def root(self):
        return self.run(["rev-parse", "--show-toplevel"]).strip()

    def git_dir(self):
        d = self.run(["rev-parse", "--git-common-dir"]).strip()
        return d if not d or os.path.isabs(d) else os.path.join(self.cwd, d)

    def git_path(self, name):
        """The path of a file inside .git (worktree-aware), e.g. 'index'."""
        p = self.run(["rev-parse", "--git-path", name]).strip()
        return p if not p or os.path.isabs(p) else os.path.join(self.cwd, p)

    def branch(self):
        b = self.run(["rev-parse", "--abbrev-ref", "HEAD"]).strip()
        return "" if b == "HEAD" else b

    def remote_url(self):
        return self.run(["config", "--get", "remote.origin.url"]).strip()

    def origin_head(self):
        """origin's default branch name ('main'), or ''."""
        ref = self.run(["symbolic-ref", "--quiet", "refs/remotes/origin/HEAD"]).strip()
        return ref.rsplit("/", 1)[-1] if ref else ""

    def files(self):
        """Tracked and untracked (not ignored) files, relative to the root."""
        out = self.run(["ls-files", "--cached", "--others", "--exclude-standard"])
        return sorted(set(p for p in out.split("\n") if p))

    def branches(self, limit=400):
        """Local and remote branch names, most recently committed first, 'origin/' stripped, unique."""
        out = self.run(["for-each-ref", "--sort=-committerdate", "--count=%d" % limit,
                        "--format=%(refname:short)", "refs/heads", "refs/remotes"])
        seen, names = set(), []
        for raw in out.split("\n"):
            name = raw.strip()
            if not name or name.endswith("/HEAD") or name == "origin":
                continue
            if name.startswith("origin/"):
                name = name[len("origin/"):]
            if name not in seen:
                seen.add(name)
                names.append(name)
        return names

    def subjects(self, n=150):
        out = self.run(["log", "--no-merges", "--format=%s", "-n", str(n)])
        return [s for s in out.split("\n") if s.strip()]

    def head(self):
        """The full SHA of HEAD; '' in a repo without commits."""
        return self.run(["rev-parse", "--verify", "--quiet", "HEAD"]).strip()

    def changed_files(self, exclude_prefix=None):
        """Paths with uncommitted changes (staged, unstaged or untracked), optionally leaving a folder out."""
        out = self.run(["status", "--porcelain", "--untracked-files=all"])
        paths = [line[3:].split(" -> ")[-1].strip('"') for line in out.split("\n") if len(line) > 3]
        return [p for p in paths if not (exclude_prefix and p.startswith(exclude_prefix))]

    def commit_info(self, sha):
        """{sha, short, date, subject} for a commit that exists, else None."""
        out = self.run(["log", "-1", "--format=%H%x1f%h%x1f%ad%x1f%s", "--date=short", sha + "^{commit}", "--"]).strip()
        if not out:
            return None
        full, short, date, subject = (out.split("\x1f") + ["", "", "", ""])[:4]
        return {"sha": full, "short": short, "date": date, "subject": subject}

    def has_branch(self, name):
        return bool(self.run(["rev-parse", "--verify", "--quiet", name]).strip() or
                    self.run(["rev-parse", "--verify", "--quiet", "origin/" + name]).strip())
