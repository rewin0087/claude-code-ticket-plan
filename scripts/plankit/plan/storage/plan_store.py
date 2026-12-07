"""PlanStore: the .plans/ folder: create it, name plan files, and find plans by ticket."""
import os
import re

from ...core.errors import PlanError
from ..document.plan_document import PlanDocument
from ..naming.slug import Slug
from .git_exclude import GitExclude
from .paths import CONTEXT_DIR, CONTEXT_FILE, PLANS_DIR


class PlanStore(object):
    def __init__(self, root):
        self.root = root
        self.dir = os.path.join(root, PLANS_DIR)

    def create(self, git=None):
        os.makedirs(os.path.join(self.dir, CONTEXT_DIR), exist_ok=True)
        if git is not None:
            # keep the scan cache out of git; the plans themselves are the team's to commit or not
            GitExclude.add(git, "%s/%s/" % (PLANS_DIR, CONTEXT_DIR))
        return self

    def context_file(self):
        return os.path.join(self.dir, CONTEXT_DIR, CONTEXT_FILE)

    def path_for(self, ticket, title):
        return os.path.join(self.dir, "%s-%s.md" % (ticket, Slug.of(title, ticket=ticket)))

    def matches(self, ticket):
        if not os.path.isdir(self.dir):
            return []
        rx = re.compile(r"^%s(?:-.*)?\.md$" % re.escape(ticket), re.I)
        return sorted(os.path.join(self.dir, n) for n in os.listdir(self.dir) if rx.match(n))

    def find(self, ticket):
        """The plan for this ticket, or None. Several matching files is an error the user resolves."""
        found = self.matches(ticket)
        if len(found) > 1:
            raise PlanError("several plans for %s: %s. Keep one (or pass --file)." %
                            (ticket, ", ".join(os.path.basename(f) for f in found)))
        return PlanDocument(found[0]) if found else None

    def all(self):
        if not os.path.isdir(self.dir):
            return []
        docs = []
        for n in sorted(os.listdir(self.dir)):
            if n.endswith(".md") and not n.startswith("."):
                try:
                    docs.append(PlanDocument(os.path.join(self.dir, n)))
                except PlanError:
                    pass
        return sorted(docs, key=lambda d: d.front.get("updated", ""), reverse=True)

    def relative(self, path):
        return os.path.relpath(path, self.root)
