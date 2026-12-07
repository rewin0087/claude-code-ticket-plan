"""StackDetector: ecosystems from manifest files, frameworks and test tools from what they declare."""
import re

from ..catalog.manifests import CSPROJ_SIGNALS, KIND_ORDER, MANIFESTS, SIGNALS, SUFFIX_MANIFESTS


class StackDetector(object):
    def __init__(self, index):
        self.index = index

    def as_dict(self):
        manifests, found = [], {}
        for path in self.index.glob_names(set(MANIFESTS), max_depth=2):
            name = path.rsplit("/", 1)[-1]
            manifests.append({"path": path, "ecosystem": MANIFESTS[name]})
            text = self.index.read(path)
            for label, kind, names, rx in SIGNALS:
                if name in names and re.search(rx, text, re.M):
                    found.setdefault(label, {"name": label, "kind": kind, "from": path})
        for path in self.index.paths:
            if path.count("/") > 3:
                continue
            for suffix, eco in SUFFIX_MANIFESTS:
                if path.endswith(suffix):
                    manifests.append({"path": path, "ecosystem": eco})
                    if suffix == ".csproj":
                        self._csproj(path, found)
        manifests.sort(key=lambda m: (m["path"].count("/"), m["path"]))
        return {"manifests": manifests[:30],
                "detected": sorted(found.values(), key=lambda f: (KIND_ORDER.get(f["kind"], 9), f["name"]))}

    def _csproj(self, path, found):
        text = self.index.read(path)
        for label, kind, rx in CSPROJ_SIGNALS:
            if re.search(rx, text):
                found.setdefault(label, {"name": label, "kind": kind, "from": path})
