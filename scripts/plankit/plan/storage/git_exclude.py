"""GitExclude: add a path to .git/info/exclude, so it stays out of git without touching .gitignore."""
import os


class GitExclude(object):
    @staticmethod
    def add(git, entry):
        git_dir = git.git_dir()
        if not git_dir:
            return
        exclude = os.path.join(git_dir, "info", "exclude")
        try:
            os.makedirs(os.path.dirname(exclude), exist_ok=True)
            existing = open(exclude).read() if os.path.exists(exclude) else ""
            if entry not in existing.split("\n"):
                with open(exclude, "a") as fh:
                    fh.write(("" if existing.endswith("\n") or not existing else "\n") + entry + "\n")
        except OSError:
            pass
