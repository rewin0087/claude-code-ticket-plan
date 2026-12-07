"""ToolingFinder: linters and formatters, CI, issue / MR templates, editor config."""
import re

from ..catalog.tooling import CI, LINTERS, PYPROJECT_TOOLS, TEMPLATES


class ToolingFinder(object):
    def __init__(self, index):
        self.index = index

    def as_dict(self):
        return {"linters": self._linters(), "ci": self._ci(), "templates": self._templates()[:20]}

    def _linters(self):
        linters = []
        for path, name in LINTERS:
            if self.index.exists(path) and name not in [l["name"] for l in linters]:
                linters.append({"name": name, "path": path})
        if self.index.exists("pyproject.toml") and re.search(PYPROJECT_TOOLS, self.index.read("pyproject.toml")):
            linters.append({"name": "Python tools in pyproject.toml", "path": "pyproject.toml"})
        return linters

    def _ci(self):
        ci = []
        for path, name in CI:
            hits = self._hits(path)
            if hits:
                ci.append({"name": name, "paths": hits[:8]})
        return ci

    def _templates(self):
        templates = []
        for t in TEMPLATES:
            templates += self._hits(t)
        return templates

    def _hits(self, path):
        """A folder ('x/') -> every file under it; a file -> itself if it exists."""
        return self.index.under(path) if path.endswith("/") else ([path] if self.index.exists(path) else [])
