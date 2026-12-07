"""ReportValidator: check the report data against the plan and the diff, and fill in what can be derived.

Errors stop the report (a requirement missing, an unknown id, a partial without a reason). Warnings are
for Claude to fix if it can (a comment on a line outside the diff, a commit that doesn't exist).
"""
from ..catalog.report_vocabulary import (CHECK_STATUSES, COMMENT_KINDS, EFFORTS, REQUIRED_TOP, REQUIREMENT_STATUSES,
                                         RUN_STATUSES, SUGGESTION_ID, SUGGESTION_KINDS, SUGGESTION_PRIORITIES,
                                         TODO_STATUSES)
from .anchor_index import AnchorIndex
from .validation_result import ValidationResult


class ReportValidator(object):
    def __init__(self, data, files, plan_requirements, plan_todos, git):
        self.data, self.git = data, git
        self.anchors = AnchorIndex(files)
        self.plan_reqs = plan_requirements
        self.plan_todos = plan_todos
        self.result = ValidationResult()

    def run(self):
        d = self.data
        for key in REQUIRED_TOP:
            if not d.get(key):
                self.result.error("'%s' is missing" % key)
        self._enum(d, "status", RUN_STATUSES, "the report", default="complete")
        self._requirements()
        self._todos()
        suggestion_ids = self._suggestions()
        self._comments(suggestion_ids)
        self._history()
        for v in d.get("verification") or []:
            self._enum(v, "status", CHECK_STATUSES, "verification '%s'" % v.get("command", "?"), default="not_run")
        return self.result

    # ---- requirements: every plan requirement, once, with a percent and a reason when not done ----------
    def _requirements(self):
        items = self.data.get("requirements") or []
        known = dict((r["id"], r["text"]) for r in self.plan_reqs)
        seen = set()
        for r in items:
            rid = str(r.get("id", "")).upper()
            r["id"] = rid
            if rid not in known:
                self.result.error("requirement %s is not in the plan (plan: %s)" % (rid or "?", ", ".join(known) or "none"))
                continue
            if rid in seen:
                self.result.error("requirement %s is listed twice" % rid)
            seen.add(rid)
            r.setdefault("text", known[rid])
            self._enum(r, "status", REQUIREMENT_STATUSES, "requirement " + rid)
            self._percent(r)
            for ev in r.get("evidence") or []:
                if ev.get("file") and not self.anchors.has_file(ev["file"]):
                    ev["_outside"] = True
        for rid in known:
            if rid not in seen:
                self.result.error("requirement %s from the plan is missing from the report" % rid)

    def _percent(self, r):
        status = r.get("status")
        if status == "done":
            r["percent"] = 100
        elif status == "not_done":
            r["percent"] = 0
        elif status == "partial":
            p = r.get("percent")
            if not isinstance(p, int) or not 0 < p < 100:
                self.result.error("requirement %s is partial: give 'percent' between 1 and 99" % r["id"])
                r["percent"] = 50
        if status in ("partial", "not_done", "not_applicable") and not r.get("reason"):
            self.result.error("requirement %s is %s: say why in 'reason'" % (r["id"], status))
        if status in ("done", "partial") and not r.get("tests") and not r.get("untested_reason"):
            self.result.error("requirement %s is %s: list the 'tests' that prove it (file or file::test), "
                              "or say why there are none in 'untested_reason'" % (r["id"], status))

    # ---- todos: from the plan, with the report's status and notes --------------------------------------
    def _todos(self):
        given = dict((str(t.get("id", "")).upper(), t) for t in self.data.get("todos") or [])
        unknown = [i for i in given if i not in [t["id"] for t in self.plan_todos]]
        if unknown:
            self.result.error("todo(s) %s are not in the plan" % ", ".join(unknown))
        merged = []
        for t in self.plan_todos:
            g = dict(given.get(t["id"], {}))
            g.update({"id": t["id"], "title": t["title"]})
            g.setdefault("status", "done" if t["done"] else "not_done")
            self._enum(g, "status", TODO_STATUSES, "todo " + t["id"])
            if g["status"] == "done" and not t["done"]:
                self.result.warn("todo %s is 'done' in the report but not ticked in the plan: run plan.py tick" % t["id"])
            if g["status"] != "done" and not g.get("note"):
                self.result.error("todo %s is %s: say why in 'note'" % (t["id"], g["status"]))
            merged.append(g)
        self.data["todos"] = merged

    # ---- suggestions and comments ---------------------------------------------------------------------
    def _suggestions(self):
        ids = []
        for s in self.data.get("suggestions") or []:
            sid = str(s.get("id", "")).upper()
            s["id"] = sid
            if not SUGGESTION_ID.match(sid):
                self.result.error("suggestion id '%s' must be S1, S2..." % sid)
            if sid in ids:
                self.result.error("suggestion %s is listed twice" % sid)
            ids.append(sid)
            if not s.get("title"):
                self.result.error("suggestion %s has no title" % sid)
            self._enum(s, "priority", SUGGESTION_PRIORITIES, "suggestion " + sid, default="optional")
            self._enum(s, "kind", SUGGESTION_KINDS, "suggestion " + sid, default="improvement")
            self._enum(s, "effort", EFFORTS, "suggestion " + sid, default="low")
            if s.get("file") and s.get("line") and not self.anchors.visible(s["file"], s["line"], s.get("side", "new")):
                s["_outside"] = True
        return ids

    def _comments(self, suggestion_ids):
        seen = set()
        for i, c in enumerate(self.data.get("comments") or []):
            c.setdefault("id", "c%d" % (i + 1))
            if c["id"] in seen:
                self.result.error("comment id '%s' is used twice" % c["id"])
            seen.add(c["id"])
            self._enum(c, "kind", COMMENT_KINDS, "comment " + c["id"], default="note")
            if not c.get("file") or not self.anchors.has_file(c["file"]):
                self.result.error("comment %s: '%s' is not a changed file" % (c["id"], c.get("file")))
                continue
            line, side = c.get("line"), c.get("side", "new")
            if line is not None and not self.anchors.visible(c["file"], line, side):
                c["_unanchored"] = True
                self.result.warn("comment %s: %s:%s (%s) is outside the diff; it's shown at the top of the file" % (c["id"], c["file"], line, side))
            if c.get("suggestion") and str(c["suggestion"]).upper() not in suggestion_ids:
                self.result.error("comment %s links suggestion %s, which doesn't exist" % (c["id"], c["suggestion"]))

    # ---- history: the commits it cites must exist ------------------------------------------------------
    def _history(self):
        h = self.data.get("history") or {}
        for item in h.get("timeline") or []:
            info = self.git.commit_info(str(item.get("sha", "")))
            if not info:
                item["_missing"] = True
                self.result.warn("history: commit %s not found in this repo" % item.get("sha"))
                continue
            item["sha"], item["short"] = info["sha"], info["short"]
            item.setdefault("date", info["date"])
            item.setdefault("subject", info["subject"])

    def _enum(self, obj, key, allowed, where, default=None):
        if not obj.get(key) and default:
            obj[key] = default
        if obj.get(key) not in allowed:
            self.result.error("%s: %s '%s' is not one of %s" % (where, key, obj.get(key), ", ".join(allowed)))
