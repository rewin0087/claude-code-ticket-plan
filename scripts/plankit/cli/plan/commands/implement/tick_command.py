"""plan.py tick <ticket> <todo> [--note N]: tick a todo off and log it in the Implementation log."""
from .....plan.lifecycle.implementation_run import ImplementationRun
from ...command import Command


class TickCommand(Command):
    def run(self):
        d = self.ctx.doc()
        todo = ImplementationRun(self.ctx.git).tick(d, self.args.todo, self.args.note)
        left = d.todos().open_items()
        print("TICKED  %s · %s%s" % (todo["id"], todo["title"], "  (was already ticked)" if todo["done"] else ""))
        print("NEXT    %s" % ("%s · %s" % (left[0]["id"], left[0]["title"]) if left else "none: every todo is done"))
        return 0
