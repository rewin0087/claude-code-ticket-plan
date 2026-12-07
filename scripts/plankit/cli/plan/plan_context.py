"""PlanContext: what every command needs: the parsed arguments, the repo root, git, and the plan store."""
import os

from ...core.errors import PlanError
from ...core.git import Git
from ...plan.naming.ticket_id import TicketId
from ...plan.storage.plan_store import PlanStore


class PlanContext(object):
    def __init__(self, args):
        self.args = args
        start = os.path.abspath(args.repo)
        self.root = Git(start).root() or start
        self.git = Git(self.root)
        self.store = PlanStore(self.root)

    def ticket(self):
        return TicketId.normalize(self.args.ticket)

    def doc(self):
        """The plan for the ticket in the arguments; an error when there is none yet."""
        d = self.store.find(self.ticket())
        if not d:
            raise PlanError("no plan for %s in .plans/: create it with /ticket-plan %s <requirements>" % (self.ticket(), self.ticket()))
        return d

    def rel(self, path):
        return self.store.relative(path)
