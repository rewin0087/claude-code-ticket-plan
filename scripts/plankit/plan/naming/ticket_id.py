"""TicketId: '123', '#123', 'ABC-123' or an issue URL -> the id used in the file name ('123', 'ABC-123')."""
from ...core.errors import PlanError
from .patterns import IN_BRANCH, KEY, NO_TICKET_BRANCHES, NUM, URL_ID


class TicketId(object):
    @staticmethod
    def normalize(raw):
        value = (raw or "").strip().strip("[]()").lstrip("#")
        if value.startswith(("http://", "https://")):
            m = URL_ID.search(value)
            if not m:
                raise PlanError("no ticket number found in the URL %s" % raw)
            value = m.group(1)
        if NUM.match(value):
            return str(int(value)) if value.strip("0") else value
        if KEY.match(value):
            return value.upper()
        raise PlanError("'%s' is not a ticket id: use 123, #123, ABC-123 or an issue URL" % raw)

    @staticmethod
    def looks_like(raw):
        try:
            TicketId.normalize(raw)
            return True
        except PlanError:
            return False

    @staticmethod
    def from_branch(branch):
        """fix/112-refactor-invoice -> '112'; feature/ABC-42-x -> 'ABC-42'; main -> None."""
        if not branch or branch in NO_TICKET_BRANCHES:
            return None
        tail = branch.split("/", 1)[-1]
        m = IN_BRANCH.search(tail) or IN_BRANCH.search(branch)
        return m.group(1) if m else None

    @staticmethod
    def same(a, b):
        return (a or "").upper() == (b or "").upper()
