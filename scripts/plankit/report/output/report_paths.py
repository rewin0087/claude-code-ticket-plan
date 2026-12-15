"""ReportPaths: where a ticket's report data is read from and its reports are written.

  .plans/.context/report-<ticket>.json   the data Claude writes (scan cache folder: kept out of git)
  .plans/reports/<ticket>-run<N>.html    the report for run N, plus the data it was built from (.json)
  .plans/reports/<ticket>-run<N>-r<K>.html  revision K of run N's report (regenerate), kept beside the earlier ones
  .plans/reports/<ticket>-plan-v<N>.html the plan review page for version N (report and approve)
"""
import os
import re

from ...plan.storage.paths import CONTEXT_DIR, PLANS_DIR, REPORTS_DIR


class ReportPaths(object):
    def __init__(self, root):
        self.root = root

    def data_file(self, ticket):
        return os.path.join(self.root, PLANS_DIR, CONTEXT_DIR, "report-%s.json" % ticket)

    def report_file(self, ticket, run, revision=1):
        suffix = "" if revision <= 1 else "-r%d" % revision
        return os.path.join(self.root, PLANS_DIR, REPORTS_DIR, "%s-run%d%s.html" % (ticket, run, suffix))

    def revisions(self, ticket, run):
        """-> [(revision, path)] of run N's reports that exist, oldest first."""
        folder = os.path.join(self.root, PLANS_DIR, REPORTS_DIR)
        pattern = re.compile(r"^%s-run%d(?:-r(\d+))?\.html$" % (re.escape(ticket), run))
        found = []
        for name in os.listdir(folder) if os.path.isdir(folder) else []:
            m = pattern.match(name)
            if m:
                found.append((int(m.group(1) or 1), os.path.join(folder, name)))
        return sorted(found)

    def plan_review_file(self, ticket, version):
        return os.path.join(self.root, PLANS_DIR, REPORTS_DIR, "%s-plan-v%d.html" % (ticket, version))

    def relative(self, path):
        return os.path.relpath(path, self.root)
