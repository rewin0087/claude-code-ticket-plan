"""report.py <ticket> [--data FILE] [--no-open]: build the implementation report and open it in the browser."""
import argparse
import sys

from ..core.errors import PlanError
from ..core.git import Git
from ..plan.naming.ticket_id import TicketId
from ..plan.storage.plan_store import PlanStore
from ..report.implementation_report import ImplementationReport
from ..report.output.browser import Browser
from .usage import REPORT_USAGE


def main(argv=None):
    ap = argparse.ArgumentParser(description=REPORT_USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ticket")
    ap.add_argument("--data", help="report data (default: .plans/.context/report-<ticket>.json)")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args(argv)
    try:
        root = Git(a.repo).root() or a.repo
        git = Git(root)
        ticket = TicketId.normalize(a.ticket)
        doc = PlanStore(root).find(ticket)
        if not doc:
            raise PlanError("no plan for %s in .plans/" % ticket)
        out = ImplementationReport(root, git, doc).build(a.data)
    except PlanError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    if not out["ok"]:
        print("NOT BUILT: the report data has %d error(s):" % len(out["errors"]))
        for e in out["errors"]:
            print("  - %s" % e)
        return 1
    print("REPORT  %s" % out["rel"])
    print("URL     %s" % Browser.url(out["path"]))
    print("COVER   %d%%" % out["coverage"]["percent"])
    print("----- SUMMARY (relay this) -----")
    print(out["summary"])
    if out["warnings"]:
        print("----- %d WARNING(S): fix them in the data and run report.py again, or say why not -----" % len(out["warnings"]))
        for w in out["warnings"]:
            print("  - %s" % w)
    if not a.no_open and Browser.open(out["path"]) is False:
        print("OPEN    could not open a browser: open the URL above")
    return 0
