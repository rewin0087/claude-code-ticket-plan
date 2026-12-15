"""ReportDelta: what changed between the last report of a run and the one being built now (regenerate).

The previous report is read back from its own page (the payload is embedded in it), so nothing else has to be
kept. The comparison covers:

  files          new in the diff, updated (their changed lines differ), or reverted (no longer in the diff)
  lines          each added/removed line that wasn't in the previous diff of its file gets "f": 1 (fresh)
  numbers        files, +/-, coverage, todos done, line comments: before -> after
  requirements   the ones whose status or percent changed
  suggestions    added and dropped ids
  verification   checks whose status changed, or that are new
"""
import json
import re
from collections import Counter

from ...core.errors import PlanError

EMBEDDED = re.compile(r'<script id="data" type="application/json">(.*?)</script>', re.S)


class ReportDelta(object):
    @staticmethod
    def load(path):
        """-> the payload embedded in a report page."""
        try:
            with open(path) as fh:
                m = EMBEDDED.search(fh.read())
            return json.loads(m.group(1)) if m else None
        except (IOError, ValueError):
            return None

    @staticmethod
    def previous(path):
        payload = ReportDelta.load(path)
        if not payload or "files" not in payload:
            raise PlanError("can't read the previous report %s: build it again without --regenerate" % path)
        return payload

    @staticmethod
    def compare(prev, files, data, coverage, meta):
        """Mark fresh lines on 'files' (in place) and -> the delta for the page and the chat summary."""
        before = dict((f["path"], f) for f in prev.get("files") or [])
        now = set(f["path"] for f in files)
        changes, unchanged, fresh = [], 0, 0
        for f in files:
            old = before.get(f["path"])
            n = ReportDelta._mark_fresh(f, old)
            fresh += n
            if old is None:
                changes.append(ReportDelta._entry(f["path"], "new", None, f))
                f["delta"] = "new"
            elif n or ReportDelta._fingerprint(old) != ReportDelta._fingerprint(f):
                changes.append(ReportDelta._entry(f["path"], "updated", old, f))
                f["delta"] = "updated"
            else:
                unchanged += 1
        for path, old in before.items():
            if path not in now:
                changes.append(ReportDelta._entry(path, "reverted", old, None))
        pm, pr, pc = prev.get("meta") or {}, prev.get("report") or {}, prev.get("coverage") or {}
        return {
            "previous": {"revision": pm.get("revision", 1), "generated": pm.get("generated", ""), "head": pm.get("head", ""),
                         "file": pm.get("file", "")},
            "note": data.get("changes_since") or "",
            "files": changes, "unchanged": unchanged, "fresh_lines": fresh,
            "numbers": {
                "files": [(pm.get("stats") or {}).get("files", 0), meta["stats"]["files"]],
                "additions": [(pm.get("stats") or {}).get("additions", 0), meta["stats"]["additions"]],
                "deletions": [(pm.get("stats") or {}).get("deletions", 0), meta["stats"]["deletions"]],
                "coverage": [pc.get("percent", 0), coverage["percent"]],
                "todos_done": [pm.get("todos_done", 0), meta["todos_done"]],
                "comments": [len(pr.get("comments") or []), len(data.get("comments") or [])],
            },
            "requirements": ReportDelta._requirements(pr.get("requirements") or [], data.get("requirements") or []),
            "suggestions": ReportDelta._ids(pr.get("suggestions") or [], data.get("suggestions") or []),
            "verification": ReportDelta._checks(pr.get("verification") or [], data.get("verification") or []),
        }

    @staticmethod
    def preview(prev, files):
        """-> the file changes only, without marking anything (report.py --changes)."""
        copies = [dict(f, hunks=[dict(h, lines=[dict(l) for l in h["lines"]]) for h in f["hunks"]]) for f in files]
        empty = {"stats": {"files": 0, "additions": 0, "deletions": 0}, "todos_done": 0}
        return ReportDelta.compare(prev, copies, {}, {"percent": 0}, empty)

    # ---- files ---------------------------------------------------------------------------------------
    @staticmethod
    def _changed(f):
        return [(l["t"], l["c"]) for h in f.get("hunks") or [] for l in h["lines"] if l["t"] in ("add", "del")]

    @staticmethod
    def _fingerprint(f):
        return (f.get("status"), f.get("old_path"), f.get("binary"), f.get("additions"), f.get("deletions"), tuple(ReportDelta._changed(f)))

    @staticmethod
    def _mark_fresh(f, old):
        """Flag each changed line the previous diff of this file didn't have. -> how many."""
        seen = Counter(ReportDelta._changed(old)) if old else Counter()
        n = 0
        for h in f.get("hunks") or []:
            for l in h["lines"]:
                if l["t"] not in ("add", "del"):
                    continue
                key = (l["t"], l["c"])
                if seen[key]:
                    seen[key] -= 1
                else:
                    l["f"] = 1
                    n += 1
        return n

    @staticmethod
    def _entry(path, change, old, new):
        side = lambda f: {"additions": f.get("additions", 0), "deletions": f.get("deletions", 0), "status": f.get("status")} if f else None
        fresh = sum(1 for h in (new or {}).get("hunks") or [] for l in h["lines"] if l.get("f"))
        return {"path": path, "change": change, "before": side(old), "after": side(new), "fresh": fresh}

    # ---- the report data -------------------------------------------------------------------------------
    @staticmethod
    def _requirements(old, new):
        was = dict((r.get("id"), r) for r in old)
        out = []
        for r in new:
            o = was.get(r.get("id")) or {}
            if (o.get("status"), o.get("percent")) != (r.get("status"), r.get("percent")):
                out.append({"id": r.get("id"), "before": o.get("status"), "before_percent": o.get("percent"),
                            "after": r.get("status"), "after_percent": r.get("percent")})
        return out

    @staticmethod
    def _ids(old, new):
        a, b = [s.get("id") for s in old], [s.get("id") for s in new]
        return {"added": [i for i in b if i not in a], "dropped": [i for i in a if i not in b]}

    @staticmethod
    def _checks(old, new):
        was = dict((c.get("command"), c.get("status")) for c in old)
        return [{"command": c.get("command"), "before": was.get(c.get("command")), "after": c.get("status")}
                for c in new if was.get(c.get("command")) != c.get("status")]
