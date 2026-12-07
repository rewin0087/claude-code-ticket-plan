"""SummaryPrinter: print the plan's Ticket summary between rules, and copy it to the clipboard if asked."""
from ...core.clipboard import Clipboard
from ...core.errors import PlanError


class SummaryPrinter(object):
    def __init__(self, ctx):
        self.ctx = ctx

    def print(self, doc, copy):
        s = doc.section("summary")
        if not s or not s["body"]:
            raise PlanError("the plan has no Ticket summary section yet")
        text = s["body"].strip() + "\n"
        if copy:
            tool = Clipboard.copy(text)
            print("COPIED  ticket summary copied to the clipboard (%s)" % tool if tool else "COPY    no clipboard tool found; copy it from below")
        print("SUMMARY %d words  (%s)" % (len(text.split()), self.ctx.rel(doc.path)))
        print("-" * 72)
        print(text.rstrip())
        print("-" * 72)
        return 0
