"""SummaryCheck: Part 3, the summary, is the shorter version of Part 2: plain enough to paste as an intro,
and it stands alone."""
import re

from ..document.part_words import PartWords
from ..schema.limits import SUMMARY_WORDS
from .isolation import warn_references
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
        part2 = PartWords.of(self.doc).get(2, 0)
        if part2 and words >= part2:
            result.warn("Summary (Part 3, %d words) is as long as the ticket description (Part 2, %d): "
                        "Part 3 is the shorter version of Part 2" % (words, part2))
        warn_references(result, s["body"], "Summary (Part 3)")
