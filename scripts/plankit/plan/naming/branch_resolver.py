"""BranchResolver: the branch a new plan records: given, already existing for the ticket, or suggested."""
from ...core.errors import PlanError
from ...core.json_file import JsonFile
from .branch_name import BranchName
from .ticket_id import TicketId


class BranchResolver(object):
    def __init__(self, git, store):
        self.git, self.store = git, store

    def resolve(self, ticket, plan_type, title, given=None):
        return given or self.existing(ticket) or BranchName(self.convention()).suggest(plan_type, ticket, title)

    def existing(self, ticket):
        """The current branch, or another existing one, when its name already carries this ticket."""
        current = self.git.branch()
        if current and TicketId.same(TicketId.from_branch(current), ticket):
            return current
        return next((b for b in self.git.branches() if TicketId.same(TicketId.from_branch(b), ticket)), None)

    def convention(self):
        """The branch convention the last scan learned, or {} when there is no scan yet."""
        try:
            return JsonFile.load(self.store.context_file()).get("branches") or {}
        except PlanError:
            return {}
