"""ProjectLayout: languages by file count, top-level folders, where tests live, migration folders."""
import re
from collections import Counter

from ..catalog.languages import LANGS, MIGRATION_DIRS, TEST_NAMING, TEST_PATH, TEST_ROOT_DIR


class ProjectLayout(object):
    def __init__(self, index):
        self.index = index

    def as_dict(self):
        paths = self.index.paths
        langs = Counter()
        for p in paths:
            ext = p.rsplit(".", 1)[-1].lower() if "." in p.rsplit("/", 1)[-1] else ""
            if ext in LANGS and not TEST_PATH.search(p):
                langs[LANGS[ext]] += 1
        tops = Counter(p.split("/", 1)[0] + "/" for p in paths if "/" in p)
        tests = [p for p in paths if TEST_PATH.search(p)]
        test_roots = Counter(self._test_root(p) for p in tests)
        test_suffixes = Counter(self._test_naming(p) for p in tests if self._test_naming(p))
        migrations = [d for d in MIGRATION_DIRS if any(p.startswith(d + "/") or ("/" + d + "/") in p for p in paths)]
        return {
            "files": len(paths),
            "languages": [{"name": n, "files": c} for n, c in langs.most_common(8)],
            "top_level": [{"path": n, "files": c} for n, c in sorted(tops.items(), key=lambda x: -x[1])[:24]],
            "tests": {"files": len(tests), "roots": [r for r, _ in test_roots.most_common(6)],
                      "naming": [s for s, _ in test_suffixes.most_common(4)]},
            "migration_dirs": migrations,
        }

    @staticmethod
    def _test_root(path):
        parts = path.split("/")
        for i, part in enumerate(parts[:-1]):
            if TEST_ROOT_DIR.match(part):
                return "/".join(parts[:i + 1]) + "/"
        return (parts[0] + "/") if len(parts) > 1 else "./"

    @staticmethod
    def _test_naming(path):
        name = path.rsplit("/", 1)[-1]
        for rx, label in TEST_NAMING:
            if re.search(rx, name):
                return label
        return ""
