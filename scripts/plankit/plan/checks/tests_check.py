"""TestsCheck: every todo says which tests prove it ('Tests: ...', or a test file it changes), or why it has
none ('No test: <reason>'); every requirement is covered by at least one tested todo.

Warnings while drafting; on approval, an untested todo fails and an untested requirement fails.
"""
from ..naming.test_path import TestPath
from ..schema.testing import COVERS, NO_TEST, PATH, TESTS_LABEL
from .plan_check import PlanCheck


class TestsCheck(PlanCheck):
    def run(self, result):
        todos = self.doc.todos().items()
        if not todos:
            return
        untested, tested_reqs, exempt_reqs = [], set(), set()
        for t in todos:
            kind = self.kind(t["body"])
            reqs = set(COVERS.findall(t["body"]))
            if kind == "tested":
                tested_reqs |= reqs
            elif kind == "exempt":
                exempt_reqs |= reqs
            else:
                untested.append(t["id"])
        report = result.fail if self.approving else result.warn
        if untested:
            report("Todos without tests: %s. Add 'Tests: `path` (new|update): what it checks', or 'No test: <why>'"
                   % ", ".join(untested))
        reqs = [r["id"] for r in self.doc.requirements()]
        uncovered = [r for r in reqs if r not in tested_reqs and r not in exempt_reqs]
        if uncovered:
            report("Requirements no tested todo covers: %s. Name the test that proves each one ('Covers R1' on a todo with Tests:)"
                   % ", ".join(uncovered))

    @staticmethod
    def kind(body):
        """'tested' | 'exempt' | 'missing'."""
        if NO_TEST.search(body):
            return "exempt"
        if TESTS_LABEL.search(body) or any(TestPath.matches(p) for p in PATH.findall(body)):
            return "tested"
        return "missing"
