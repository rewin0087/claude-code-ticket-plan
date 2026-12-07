"""TestChanges: which changed files are tests, and which changed source files have no test change with them.

A source file counts as tested when a changed test file's name contains its name ('create.py' ->
'test_create.py', 'create_spec.rb', 'create.test.ts'), when the report data cites a test for it, or when
the data explains why it has none ('untested': [{file, reason}]). This is a heuristic, shown as such.
"""
from ...plan.naming.test_path import TestPath
from ..catalog.languages import NOT_CODE


class TestChanges(object):
    @staticmethod
    def of(files, data):
        tests = [f for f in files if TestPath.matches(f["path"])]
        explained = dict((u.get("file"), u.get("reason", "")) for u in data.get("untested") or [] if u.get("file"))
        cited = " ".join(TestChanges._cited(data)).lower()
        test_names = [f["path"].rsplit("/", 1)[-1].lower() for f in tests]
        untested, covered = [], []
        for f in files:
            if f in tests or f.get("generated") or f.get("language") in NOT_CODE or f["status"] == "deleted":
                continue
            stem = f["path"].rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()
            if f["path"] in explained:
                continue
            if any(stem and stem in n for n in test_names) or f["path"].lower() in cited:
                covered.append(f["path"])
            else:
                untested.append(f["path"])
        return {
            "tests": [{"path": f["path"], "status": f["status"], "additions": f["additions"], "deletions": f["deletions"]} for f in tests],
            "covered": covered, "untested": untested,
            "explained": [{"file": k, "reason": v} for k, v in explained.items()],
            "note": data.get("tests_note", ""),
        }

    @staticmethod
    def _cited(data):
        for r in data.get("requirements") or []:
            for t in r.get("tests") or []:
                yield str(t)
            for ev in r.get("evidence") or []:
                if ev.get("tested_by"):
                    yield str(ev.get("file", ""))
