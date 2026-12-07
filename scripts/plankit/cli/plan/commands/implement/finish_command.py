"""plan.py finish <ticket> [--partial] [--note N]: end the run; the plan is implemented when every todo is done."""
from .....plan.lifecycle.implementation_run import ImplementationRun
from ...command import Command


class FinishCommand(Command):
    def run(self):
        d = self.ctx.doc()
        status, summary = ImplementationRun(self.ctx.git).finish(d, self.args.partial, self.args.note)
        print("FINISHED %s  %s (%s)" % (self.ctx.rel(d.path), status, summary))
        return 0
