"""plan.py list: every plan in .plans/, newest first."""
from ...command import Command


class ListCommand(Command):
    def run(self):
        plans = self.ctx.store.all()
        if not plans:
            print("NONE    no plans in .plans/")
            return 0
        for d in plans:
            s = d.summary()
            print("%-10s v%-3s %-9s %-9s %-11s %s%s" % (s["ticket"], s["version"], s["status"], s["type"], s["updated"],
                                                     self.ctx.rel(d.path), "  (%d comments)" % s["comments"] if s["comments"] else ""))
        return 0
