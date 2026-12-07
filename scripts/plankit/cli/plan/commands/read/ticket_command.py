"""plan.py ticket: the ticket id in the current branch name, as JSON; exit 1 when there is none."""
import json

from .....plan.naming.ticket_id import TicketId
from ...command import Command


class TicketCommand(Command):
    def run(self):
        branch = self.ctx.git.branch()
        t = TicketId.from_branch(branch)
        print(json.dumps({"branch": branch, "ticket": t}))
        return 0 if t else 1
