"""SummaryPrinter: print a plan's ticket-facing parts between rules, and copy them to the clipboard if asked.

  summary  Part 3, the intro         ticket  Part 2, the ticket description
  both     Part 3 then Part 2, separated by a rule: the whole ticket body
"""
from ...core.clipboard import Clipboard
from ...core.errors import PlanError
from ...plan.schema.section_names import SectionNames
from ...plan.schema.sections import TICKET_PARTS


class SummaryPrinter(object):
    def __init__(self, ctx):
        self.ctx = ctx

    def text(self, doc, part):
        bodies = []
        for key in TICKET_PARTS[part][0]:
            s = doc.section(key)
            if not s or not s["body"]:
                raise PlanError("the plan has no %s section yet" % SectionNames.heading_of(key))
            bodies.append(s["body"].strip())
        return "\n\n---\n\n".join(bodies) + "\n"

    def print(self, doc, copy, part="summary"):
        text, label = self.text(doc, part), TICKET_PARTS[part][1]
        if copy:
            tool = Clipboard.copy(text)
            print("COPIED  %s copied to the clipboard (%s)" % (label, tool) if tool else "COPY    no clipboard tool found; copy it from below")
        print("SUMMARY %s: %d words  (%s)" % (label, len(text.split()), self.ctx.rel(doc.path)))
        print("-" * 72)
        print(text.rstrip())
        print("-" * 72)
        return 0
