"""CommitConvention: how commit subjects are written here (Conventional Commits? ticket refs? which types and scopes?)."""
from collections import Counter

from ..catalog.git_naming import COMMIT_REFS, CONVENTIONAL, GENERATED_SUBJECTS


class CommitConvention(object):
    def __init__(self, subjects):
        self.subjects = [s for s in subjects if not s.startswith(GENERATED_SUBJECTS)]

    def as_dict(self):
        n = len(self.subjects)
        if not n:
            return {"sample": 0}
        types, scopes, conv = Counter(), Counter(), 0
        for s in self.subjects:
            m = CONVENTIONAL.match(s)
            if m:
                conv += 1
                types[m.group("type")] += 1
                if m.group("scope"):
                    scopes[m.group("scope")] += 1
        lengths = sorted(len(s) for s in self.subjects)
        return {
            "sample": n,
            "conventional_share": round(conv / float(n), 2),
            "types": [t for t, _ in types.most_common(10)],
            "scopes": [s for s, _ in scopes.most_common(12)],
            "ticket_refs": [{"style": k, "share": round(v / float(n), 2)} for k, v in self._refs().most_common()],
            "median_length": lengths[n // 2],
            "examples": self.subjects[:6],
        }

    def _refs(self):
        """How subjects reference tickets: the first style each subject matches."""
        refs = Counter()
        for s in self.subjects:
            for label, rx in COMMIT_REFS:
                if rx.search(s):
                    refs[label] += 1
                    break
        return refs
