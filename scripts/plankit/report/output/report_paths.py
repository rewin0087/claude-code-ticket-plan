"""ReportPaths: where a ticket's report data is read from and its reports are written.

  .plans/.context/report-<ticket>.json   the data Claude writes (scan cache folder: kept out of git)
  .plans/reports/<ticket>-run<N>.html    the report for run N, plus the data it was built from (.json)
"""
import os

from ...plan.storage.paths import CONTEXT_DIR, PLANS_DIR, REPORTS_DIR


class ReportPaths(object):
    def __init__(self, root):
        self.root = root

    def data_file(self, ticket):
        return os.path.join(self.root, PLANS_DIR, CONTEXT_DIR, "report-%s.json" % ticket)

    def report_file(self, ticket, run):
        return os.path.join(self.root, PLANS_DIR, REPORTS_DIR, "%s-run%d.html" % (ticket, run))

    def relative(self, path):
        return os.path.relpath(path, self.root)
