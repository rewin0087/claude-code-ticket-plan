"""plan.py approve <ticket>: the approval check, then mark it approved, print (and copy) Part 3 + Part 2,
and write the review page pre-approved, where the developer can still comment or withdraw the approval."""
from .....plan.checks.plan_checker import PlanChecker
from ...command import Command
from ...review_publisher import ReviewPublisher
from ...summary_printer import SummaryPrinter
from .stamp_command import StampCommand


class ApproveCommand(Command):
    def run(self):
        c = PlanChecker(self.ctx.doc(), "approve", self.ctx.ticket(), self.args.allow_open).run()
        print(c.report())
        if not c.ok:
            print("NOT APPROVED: fix the FAIL lines, then approve again")
            return 1
        d = StampCommand(self.ctx).stamp("approved", "Approved", bump=True)
        if not self.args.no_review:
            ReviewPublisher(self.ctx).publish(d, open_browser=not self.args.no_open)
        return SummaryPrinter(self.ctx).print(d, copy=not self.args.no_copy, part=self.args.part)
