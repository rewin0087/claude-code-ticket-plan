"""ImplementationReport: build the report for the plan's current run.

  1. collect the diff since the plan's base commit (.plans/ left out)
  2. validate the report data against the plan (requirements, todos) and the diff (comment anchors)
  3. write .plans/reports/<ticket>-run<N>.html (and the data next to it)
  4. record it in the plan's Implementation log, with the suggestions to tick

Regenerate (the code changed after the report): the same steps, written as a new revision
<ticket>-run<N>-r<K>.html beside the earlier ones, with what changed since the last one (ReportDelta).
"""
import datetime
import json
import os

from ..core.errors import PlanError
from ..core.json_file import JsonFile
from ..scan.conventions.platform import Platform
from .data.coverage import Coverage
from .data.report_delta import ReportDelta
from .data.report_validator import ReportValidator
from .data.test_changes import TestChanges
from .diff.diff_collector import DiffCollector
from .output.chat_summary import ChatSummary
from .output.html_builder import HtmlBuilder
from .output.report_paths import ReportPaths


class ImplementationReport(object):
    def __init__(self, root, git, doc):
        self.root, self.git, self.doc = root, git, doc
        self.paths = ReportPaths(root)

    def build(self, data_path=None, regenerate=False):
        """-> {ok, errors, warnings, path, rel, coverage, summary[, delta]}. Nothing is written when there are errors.

        regenerate: write the next revision of the run's report, compared with the latest one."""
        d, ticket = self.doc, self.doc.front.get("ticket", "")
        run = self._run()
        previous = self._latest(ticket, run) if regenerate else None
        data_path = data_path or self.paths.data_file(ticket)
        if regenerate and not os.path.exists(data_path):
            data_path = previous[1][:-5] + ".json"
        data = JsonFile.load(data_path)
        files = DiffCollector(self.git).collect(d.front["base"])
        todos = d.todos().items()
        result = ReportValidator(data, files, d.requirements(), todos, self.git).run()
        out = {"ok": result.ok, "errors": result.errors, "warnings": result.warnings}
        if not result.ok:
            return out
        coverage = Coverage.of(data.get("requirements") or [])
        tests = TestChanges.of(files, data)
        for path in tests["untested"]:
            out["warnings"].append("%s changed but no test changed with it: add one, cite it in a requirement's 'tests', "
                                   "or explain it in 'untested': [{file, reason}]" % path)
        revision = previous[0] + 1 if previous else 1
        path = self.paths.report_file(ticket, run, revision)
        meta = self._meta(run, files, todos)
        meta.update(revision=revision, file=self.paths.relative(path))
        payload = {"meta": meta, "files": files, "report": data, "coverage": coverage, "tests": tests}
        if previous:
            if not data.get("changes_since"):
                out["warnings"].append("'changes_since' is empty: say what changed in the code since the last report, and why")
            before = ReportDelta.previous(previous[1])
            if data.get("changes_since") and data["changes_since"] == (before.get("report") or {}).get("changes_since"):
                out["warnings"].append("'changes_since' is the same as in %s: update it for this revision" % self.paths.relative(previous[1]))
            payload["delta"] = ReportDelta.compare(before, files, data, coverage, meta)
            payload["delta"]["previous"]["file"] = self.paths.relative(previous[1])
            out["delta"] = payload["delta"]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(HtmlBuilder().build(payload, "%s · %s · implementation report" % (ticket, meta["title"])))
        with open(path[:-5] + ".json", "w") as fh:
            json.dump(data, fh, indent=1)
        rel = self.paths.relative(path)
        self._record(rel, coverage, data.get("suggestions") or [], payload.get("delta"))
        out.update({"path": path, "rel": rel, "coverage": coverage,
                    "summary": ChatSummary.text(meta, data, coverage, rel, tests, payload.get("delta"))})
        return out

    def changes(self):
        """-> what changed in the code since the run's latest report, without writing anything (report.py --changes)."""
        ticket = self.doc.front.get("ticket", "")
        revision, path = self._latest(ticket, self._run())
        delta = ReportDelta.preview(ReportDelta.previous(path), DiffCollector(self.git).collect(self.doc.front["base"]))
        delta["previous"].update(revision=revision, file=self.paths.relative(path))
        return delta

    def _run(self):
        ticket, run = self.doc.front.get("ticket", ""), self.doc.implementation().runs()
        if not run or not self.doc.front.get("base"):
            raise PlanError("no implementation run for %s yet: run 'plan.py start %s' first" % (ticket, ticket))
        return run

    def _latest(self, ticket, run):
        found = self.paths.revisions(ticket, run)
        if not found:
            raise PlanError("run %d of %s has no report to regenerate yet: build it first with 'report.py %s'" % (run, ticket, ticket))
        return found[-1]

    def _meta(self, run, files, todos):
        f, base = self.doc.front, self.doc.front["base"]
        base_info = self.git.commit_info(base) or {"sha": base, "short": base[:9], "subject": "", "date": ""}
        return {
            "ticket": f.get("ticket", ""), "title": f.get("title", ""), "type": f.get("type", ""), "version": f.get("version", ""),
            "status": f.get("status", ""), "branch": self.git.branch() or f.get("branch", ""), "plan_branch": f.get("branch", ""),
            "repo": os.path.basename(self.root), "run": run, "base": base_info, "head": (self.git.head() or "")[:12],
            "plan_file": os.path.relpath(self.doc.path, self.root),
            "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "web_url": Platform.from_remote(self.git.remote_url()).get("web_url"),
            "todos_done": sum(1 for t in todos if t["done"]), "todos_total": len(todos),
            "stats": {"files": len(files), "additions": sum(x["additions"] for x in files),
                      "deletions": sum(x["deletions"] for x in files)},
        }

    def _record(self, rel, coverage, suggestions, delta=None):
        """Log the report once per file, and list its suggestions so the developer can tick the ones to apply."""
        log = self.doc.implementation()
        section = self.doc.section("implementation") or {"body": ""}
        if rel not in section["body"]:
            if delta:
                was = delta["numbers"]["coverage"][0]
                log.add("Report regenerated: `%s` · coverage %d%%%s · %d file(s) changed since `%s`" % (
                    rel, coverage["percent"], " (was %d%%)" % was if was != coverage["percent"] else "",
                    len(delta["files"]), delta["previous"]["file"]))
            else:
                log.add("Report: `%s` · coverage %d%%" % (rel, coverage["percent"]))
        log.add_suggestions([(s["id"], self._suggestion_line(s)) for s in suggestions])
        self.doc.save()

    @staticmethod
    def _suggestion_line(s):
        where = " — `%s%s`" % (s["file"], ":%s" % s["line"] if s.get("line") else "") if s.get("file") else ""
        return "%s (%s · %s · effort %s)%s" % (s.get("title", ""), s.get("priority"), s.get("kind"), s.get("effort"), where)
