"""TodosCheck: todos are a checklist with bold titles, they name files, and there aren't too many."""
from ..schema.limits import MAX_TODOS
from ..schema.markdown import TODO_ITEM, TODO_TITLE
from .plan_check import PlanCheck


class TodosCheck(PlanCheck):
    def run(self, result):
        t = self.doc.section("todos")
        if not t:
            return
        items = [l for l in t["body"].split("\n") if TODO_ITEM.match(l)]
        if not items:
            result.fail("Todos: no checklist items ('- [ ] **T1 · Title**: ...')")
            return
        untitled = [l.strip()[:60] for l in items if not TODO_TITLE.match(l)]
        if untitled:
            result.warn("Todos without a bold title: %s" % "; ".join(untitled[:3]))
        if "`" not in t["body"]:
            result.warn("Todos name no files: point each at the code it changes (`path/to/file`)")
        if len(items) > MAX_TODOS:
            result.warn("Todos: %d items; consider splitting the ticket" % len(items))
