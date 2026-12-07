"""plan.py summary <ticket> [--part summary|ticket|both] [--copy]: print (and copy) Part 3, Part 2, or both."""
from ...command import Command
from ...summary_printer import SummaryPrinter


class SummaryCommand(Command):
    def run(self):
        return SummaryPrinter(self.ctx).print(self.ctx.doc(), copy=self.args.copy, part=self.args.part)
