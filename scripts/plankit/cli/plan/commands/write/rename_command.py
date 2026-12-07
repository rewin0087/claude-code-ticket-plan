"""plan.py rename <ticket> --title T: a new title -> a new file name and front matter title."""
from .....plan.lifecycle.plan_renamer import PlanRenamer
from ...command import Command


class RenameCommand(Command):
    def run(self):
        new_path = PlanRenamer(self.ctx.store).rename(self.ctx.doc(), self.ctx.ticket(), self.args.title)
        print("RENAMED %s" % self.ctx.rel(new_path))
        return 0
