"""plan.py stamp <ticket> --status draft|refined [--note N] [--no-bump]: version, date and revision log."""
from .....plan.lifecycle.plan_stamper import PlanStamper
from ...command import Command


class StampCommand(Command):
    def run(self):
        self.stamp(self.args.status, self.args.note, bump=not self.args.no_bump)
        return 0

    def stamp(self, status, note, bump):
        d = self.ctx.doc()
        version = PlanStamper.stamp(d, status, note, bump)
        print("STAMPED %s  v%d %s" % (self.ctx.rel(d.path), version, status))
        return d
