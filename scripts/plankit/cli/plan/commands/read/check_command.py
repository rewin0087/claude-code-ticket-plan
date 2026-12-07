"""plan.py check <ticket> --stage draft|refine|approve: is the plan complete enough for its stage?"""
from .....plan.checks.plan_checker import PlanChecker
from ...command import Command


class CheckCommand(Command):
    def run(self):
        d = self.ctx.doc()
        c = PlanChecker(d, self.args.stage, self.ctx.ticket(), self.args.allow_open).run()
        print("PLAN    %s  (%d lines, %d todos, %d QA notes)" % (self.ctx.rel(d.path), len(d.lines()),
                                                                  self._count(d, "todos"), self._count(d, "qa")))
        print(c.report())
        return 0 if c.ok else 1

    @staticmethod
    def _count(d, key):
        s = d.section(key)
        return sum(1 for l in s["body"].split("\n") if l.strip().startswith("- [")) if s else 0
