"""PlanReview: build the review page for a plan's current version and write it next to the reports.

  .plans/reports/<ticket>-plan-v<N>.html

The page shows the whole plan (every part, rendered), lets the developer comment on any block or
section, choose an approach option, and approve or request changes. A static page can't write back
to the plan, so it builds the /ticket-plan command to paste: approve, refine with the comments, or
refine and approve again. 'report' builds it for review; 'approve' rebuilds it pre-approved.
"""
import datetime
import os

from ..report.catalog.template import PLAN_TEMPLATE
from ..report.output.html_builder import HtmlBuilder
from ..report.output.report_paths import ReportPaths
from ..scan.conventions.platform import Platform
from .plan_outline import PlanOutline


class PlanReview(object):
    def __init__(self, root, git, doc):
        self.root, self.git, self.doc = root, git, doc
        self.paths = ReportPaths(root)

    def build(self):
        """-> {path, rel, version, status}"""
        d, f = self.doc, self.doc.front
        ticket, version = f.get("ticket", ""), int(f.get("version") or 0)
        path = self.paths.plan_review_file(ticket, version)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        payload = dict(PlanOutline.of(d), meta=self._meta(), options=d.options(), decision=d.decision(),
                       comments=d.comments(), questions=d.open_questions(), requirements=d.requirements(),
                       todos=[{"id": t["id"], "title": t["title"], "done": t["done"]} for t in d.todos().items()])
        title = "%s · %s · plan v%d" % (ticket, payload["meta"]["title"], version)
        with open(path, "w") as fh:
            fh.write(HtmlBuilder(PLAN_TEMPLATE).build(payload, title))
        return {"path": path, "rel": self.paths.relative(path), "version": version, "status": f.get("status", "")}

    def _meta(self):
        f = self.doc.front
        return {
            "ticket": f.get("ticket", ""), "title": f.get("title") or self.doc.title_line(), "type": f.get("type", ""),
            "status": f.get("status", ""), "version": f.get("version", ""), "branch": f.get("branch", ""),
            "created": f.get("created", ""), "updated": f.get("updated", ""), "approved": f.get("approved", ""),
            "repo": os.path.basename(os.path.abspath(self.root)),
            "plan_file": os.path.relpath(self.doc.path, self.root),
            "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "web_url": Platform.from_remote(self.git.remote_url()).get("web_url"),
        }
