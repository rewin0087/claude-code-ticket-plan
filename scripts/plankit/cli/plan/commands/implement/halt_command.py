"""plan.py halt <ticket> --reason R [--todo T3]: record why implementation stopped, for the developer to decide."""
from .....plan.lifecycle.implementation_run import ImplementationRun
from ...command import Command


class HaltCommand(Command):
    def run(self):
        d = self.ctx.doc()
        ImplementationRun(self.ctx.git).halt(d, self.args.todo, self.args.reason)
        print("HALTED  %s%s: %s" % (self.ctx.rel(d.path), " at " + self.args.todo.upper() if self.args.todo else "", self.args.reason))
        return 0
