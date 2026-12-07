"""plan.py summary <ticket> [--copy]: print (and copy) the Ticket summary section."""
from ...command import Command
from ...summary_printer import SummaryPrinter


class SummaryCommand(Command):
    def run(self):
        return SummaryPrinter(self.ctx).print(self.ctx.doc(), copy=self.args.copy)
