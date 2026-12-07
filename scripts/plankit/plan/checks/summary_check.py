"""SummaryCheck: Part 3, the summary, is short and plain enough to paste as an intro."""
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
            result.warn("Summary (Part 3) is %d words; keep it under %d: it's the intro" % (words, SUMMARY_WORDS))
        if "`" * 3 in s["body"]:
            result.warn("Summary (Part 3) has a code block; keep it plain")
