"""SummaryCheck: the ticket summary is short and plain enough to paste into a ticket."""
import re

from ..schema.limits import SUMMARY_WORDS
from .plan_check import PlanCheck


class SummaryCheck(PlanCheck):
    def run(self, result):
        s = self.doc.section("summary")
        if not s:
            return
        words = len(re.findall(r"\S+", s["body"]))
        if words > SUMMARY_WORDS:
            result.warn("Ticket summary is %d words; keep it under %d so it pastes cleanly" % (words, SUMMARY_WORDS))
        if "`" * 3 in s["body"]:
            result.warn("Ticket summary has a code block; keep it plain for the ticket")
