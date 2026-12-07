"""FileIndex: every project file (git ls-files, or a directory walk outside git), heavy folders skipped."""
import os

from ..catalog.file_index import LIMIT, SKIP_DIRS


class FileIndex(object):
    def __init__(self, root, git):
        self.root = root
        files = git.files() if git.root() else []
        self.paths = [p for p in (files or self._walk()) if not self._skipped(p)][:LIMIT]
        self.names = set(self.paths)

    def _walk(self):
        out = []
        for d, dirs, names in os.walk(self.root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".git")]
            rel = os.path.relpath(d, self.root)
            for n in names:
                out.append(n if rel == "." else os.path.join(rel, n).replace(os.sep, "/"))
            if len(out) > LIMIT:
                break
        return sorted(out)

    @staticmethod
    def _skipped(path):
        parts = path.split("/")
        return any(p in SKIP_DIRS for p in parts[:-1])

    def exists(self, path):
        return path in self.names or os.path.exists(os.path.join(self.root, path))

    def glob_names(self, basenames, max_depth=3):
        """Paths whose file name is in basenames, at most max_depth folders deep."""
        return [p for p in self.paths if p.rsplit("/", 1)[-1] in basenames and p.count("/") <= max_depth]

    def under(self, prefix):
        return [p for p in self.paths if p.startswith(prefix)]

    def read(self, path, limit=200000):
        try:
            with open(os.path.join(self.root, path), errors="replace") as fh:
                return fh.read(limit)
        except (OSError, IOError):
            return ""
