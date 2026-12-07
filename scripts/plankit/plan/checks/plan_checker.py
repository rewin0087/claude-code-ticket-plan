"""PlanChecker: runs every check, in order, and collects one CheckResult."""
from .check_result import CheckResult
from .content_check import ContentCheck
from .feedback_check import FeedbackCheck
from .front_matter_check import FrontMatterCheck
from .options_check import OptionsCheck
from .sections_check import SectionsCheck
from .depth_check import DepthCheck
from .summary_check import SummaryCheck
from .ticket_check import TicketCheck
from .tests_check import TestsCheck
from .todos_check import TodosCheck

CHECKS = (FrontMatterCheck, SectionsCheck, TodosCheck, TestsCheck, OptionsCheck, DepthCheck, TicketCheck, SummaryCheck,
          ContentCheck, FeedbackCheck)


class PlanChecker(object):
    def __init__(self, doc, stage, expected_ticket=None, allow_open=False):
        self.doc, self.stage, self.ticket, self.allow_open = doc, stage, expected_ticket, allow_open
        self.result = CheckResult()

    def run(self):
        for check in CHECKS:
            check(self.doc, self.stage, self.ticket, self.allow_open).run(self.result)
        return self

    @property
    def ok(self):
        return self.result.ok

    @property
    def fails(self):
        return self.result.fails

    @property
    def warns(self):
        return self.result.warns

    def report(self):
        return self.result.report()
