"""PlanRenamer: a new title -> a new front matter title, '# ' heading and file name."""
import os

from ...core.errors import PlanError


class PlanRenamer(object):
    def __init__(self, store):
        self.store = store

    def rename(self, doc, ticket, title):
        """-> the plan's new path."""
        new_path = self.store.path_for(ticket, title)
        doc.set_front(title=title.replace(":", " -"))
        doc.set_title_line("%s: %s" % (ticket, title))
        doc.save()
        if new_path != doc.path:
            if os.path.exists(new_path):
                raise PlanError("%s already exists" % self.store.relative(new_path))
            os.rename(doc.path, new_path)
        return new_path
