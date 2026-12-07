"""plan.py new <ticket> --title T --type X: create .plans/<ticket>-<slug>.md from the template."""
import os

from .....plan.document.plan_template import PlanTemplate
from .....plan.naming.branch_resolver import BranchResolver
from ...command import Command


class NewCommand(Command):
    def run(self):
        ticket, store = self.ctx.ticket(), self.ctx.store
        existing = store.matches(ticket)
        if existing and not self.args.force:
            print("EXISTS  %s  (refine it, or pass --force to start over)" % ", ".join(self.ctx.rel(p) for p in existing))
            return 3
        for p in existing:
            os.remove(p)
        store.create(self.ctx.git)
        path = store.path_for(ticket, self.args.title)
        branch = BranchResolver(self.ctx.git, store).resolve(ticket, self.args.type, self.args.title, self.args.branch)
        with open(path, "w") as fh:
            fh.write(PlanTemplate.render(ticket, self.args.title, self.args.type, branch))
        print("CREATED %s" % self.ctx.rel(path))
        print("BRANCH  %s" % branch)
        return 0
