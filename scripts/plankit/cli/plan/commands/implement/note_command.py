"""plan.py note <ticket> --kind deviation|verify|decision|note --text T [--todo T3]: add to the Implementation log."""
from .....plan.lifecycle.implementation_run import ImplementationRun
from ...command import Command


class NoteCommand(Command):
    def run(self):
        d = self.ctx.doc()
        ImplementationRun(self.ctx.git).note(d, self.args.kind, self.args.text, self.args.todo)
        print("LOGGED  %s: %s" % (self.args.kind, self.args.text))
        return 0
