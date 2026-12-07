"""BranchName: suggest a branch for the plan that follows the team's convention (see scan/conventions)."""
from .slug import Slug
from .words import DEFAULT_PREFIXES, TYPE_PREFIXES


class BranchName(object):
    def __init__(self, convention):
        self.c = convention or {}

    def suggest(self, plan_type, ticket, title):
        sep = self.c.get("word_separator") or "-"
        slug = Slug.of(title, max_len=40, ticket=ticket).replace("-", sep)
        position = self.c.get("ticket_position") or "start"
        if position == "none" and self.c.get("pattern"):
            body = slug
        elif position == "end":
            body = slug + sep + ticket
        else:
            body = ticket + sep + slug
        if self.c.get("pattern") and not self.c.get("prefix_separator"):
            return body
        if self.c.get("prefix_kind") == "owner":
            return "<you>/" + body
        return self.prefix(plan_type) + (self.c.get("prefix_separator") or "/") + body

    def prefix(self, plan_type):
        used = [p["prefix"] for p in self.c.get("prefixes") or []]
        candidates = TYPE_PREFIXES.get(plan_type, DEFAULT_PREFIXES)
        for cand in candidates:
            for u in used:
                if u.lower() == cand:
                    return u
        return candidates[0]
