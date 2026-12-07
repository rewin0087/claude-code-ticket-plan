"""ImplementationRun: the plan's side of '/ticket-plan implement': start or resume a run, tick todos off,
record halts, deviations and checks, and finish. It never touches application code: Claude does that.

  approved      -> start -> implementing (a new '### Run N' in the Implementation log)
  implementing  -> start -> implementing (resumed: same run)
  implementing  -> finish -> implemented
"""
import datetime

from ...core.errors import PlanError
from ...core.git import Git
from ..schema.vocabulary import IMPLEMENTABLE, NOTE_KINDS
from ..storage.paths import PLANS_DIR
from .plan_stamper import PlanStamper


class ImplementationRun(object):
    def __init__(self, git):
        self.git = git

    # ---- before starting: what the developer should confirm -----------------------------------------
    def preflight(self, doc):
        """-> {status, branch, current, branch_ok, branch_exists, dirty, first_run} without changing anything."""
        status = doc.front.get("status", "")
        if status not in IMPLEMENTABLE:
            hint = "approve it first: /ticket-plan approve %s" % doc.front.get("ticket", "")
            if status == "implemented":
                hint = "it's implemented; to change it, refine and approve it again"
            raise PlanError("the plan is '%s', not approved: %s" % (status or "?", hint))
        branch, current = doc.front.get("branch", ""), self.git.branch()
        first = not doc.front.get("base")
        return {"status": status, "branch": branch, "current": current, "branch_ok": not branch or branch == current,
                "branch_exists": bool(branch) and self.git.has_branch(branch), "first_run": first,
                "dirty": self.git.changed_files(PLANS_DIR + "/") if first else []}

    # ---- the run -----------------------------------------------------------------------------------
    def start(self, doc):
        """-> (run number, resumed?). Records the base commit on the first run."""
        base = doc.front.get("base") or self.git.head() or Git.EMPTY_TREE
        log = doc.implementation()
        if doc.front.get("status") == "implementing" and log.runs():
            log.add("Resumed (%s)" % datetime.date.today().isoformat())
            run, resumed = log.runs(), True
        else:
            run, resumed = log.start_run(base, self.git.branch()), False
        doc.set_front(status="implementing", base=base, updated=datetime.date.today().isoformat())
        doc.save()
        return run, resumed

    def tick(self, doc, todo_id, note=None):
        self._require_running(doc)
        todo = doc.todos().tick(todo_id)
        doc.implementation().add("%s done%s" % (todo["id"], ": " + note if note else ""))
        doc.save()
        return todo

    def halt(self, doc, todo_id, reason):
        self._require_running(doc)
        todo = doc.todos().find(todo_id) if todo_id else None
        doc.implementation().add("Halted%s: %s" % (" at " + todo["id"] if todo else "", reason))
        doc.save()

    def note(self, doc, kind, text, todo_id=None):
        self._require_running(doc)
        label = NOTE_KINDS[kind] + (" (%s)" % todo_id.upper() if todo_id else "")
        doc.implementation().add("%s: %s" % (label, text))
        doc.save()

    def finish(self, doc, partial=False, note=None):
        """Mark the plan implemented. Open todos block it unless 'partial' (then it stays implementing)."""
        self._require_running(doc)
        todos = doc.todos()
        open_ids = [t["id"] for t in todos.open_items()]
        done = len(todos.items()) - len(open_ids)
        if open_ids and not partial:
            raise PlanError("todos still open: %s. Implement them, or finish with --partial and say why" % ", ".join(open_ids))
        log = doc.implementation()
        summary = "%d/%d todos" % (done, len(todos.items())) + (", open: " + ", ".join(open_ids) if open_ids else "")
        log.add("Finished run %d: %s%s" % (log.runs(), summary, ". " + note if note else ""))
        if open_ids:
            doc.save()
            return "implementing", summary
        doc.set_front(implemented=datetime.date.today().isoformat())
        PlanStamper.stamp(doc, "implemented", "Implemented (run %d): %s" % (log.runs(), summary), bump=False)
        return "implemented", summary

    @staticmethod
    def _require_running(doc):
        if doc.front.get("status") != "implementing":
            raise PlanError("no implementation in progress (status '%s'): run 'plan.py start' first" % doc.front.get("status", "?"))
