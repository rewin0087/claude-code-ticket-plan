"""TicketCheck: Part 2, the ticket description, is a concise implementation plan derived from Part 1,
not a copy of it, and stands alone."""
from ..document.part_words import PartWords
from ..schema.limits import TICKET_WORDS
from .isolation import warn_references
from .plan_check import PlanCheck


class TicketCheck(PlanCheck):
    def run(self, result):
        s = self.doc.section("ticket")
        if not s or not s["body"]:
            return
        words = PartWords.of(self.doc)
        part1, part2 = words.get(1, 0), words.get(2, 0)
        if part2 > TICKET_WORDS:
            result.warn("Ticket description (Part 2) is %d words; keep it under %d: the details live in Part 1" % (part2, TICKET_WORDS))
        if part1 and part2 >= part1 * 0.8:
            result.warn("Ticket description (Part 2, %d words) is nearly as long as the implementation plan (Part 1, %d): "
                        "Part 2 is the shorter version" % (part2, part1))
        warn_references(result, s["body"], "Ticket description (Part 2)")
