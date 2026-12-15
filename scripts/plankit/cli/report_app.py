"""report.py <ticket> [--data FILE] [--no-open] [--regenerate | --changes]: build the implementation report and open it.

--regenerate writes the next revision of the run's report, compared with the latest one; --changes only lists
what changed in the code since that report.
"""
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
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--regenerate", action="store_true", help="write the next revision of the report, with what changed since the last one")
    mode.add_argument("--changes", action="store_true", help="list what changed in the code since the last report; write nothing")
    a = ap.parse_args(argv)
    try:
        root = Git(a.repo).root() or a.repo
        git = Git(root)
        ticket = TicketId.normalize(a.ticket)
        doc = PlanStore(root).find(ticket)
        if not doc:
            raise PlanError("no plan for %s in .plans/" % ticket)
        report = ImplementationReport(root, git, doc)
        if a.changes:
            return _print_changes(report.changes())
        out = report.build(a.data, regenerate=a.regenerate)
    except PlanError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    if not out["ok"]:
        print("NOT BUILT: the report data has %d error(s):" % len(out["errors"]))
        for e in out["errors"]:
            print("  - %s" % e)
        return 1
    print("REPORT  %s" % out["rel"])
    if out.get("delta"):
        print("SINCE   %s" % out["delta"]["previous"]["file"])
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


def _print_changes(delta):
    prev = delta["previous"]
    print("SINCE   %s  (revision %d%s)" % (prev["file"], prev["revision"], ", " + prev["generated"] if prev.get("generated") else ""))
    if not delta["files"]:
        print("NONE    the code is the same as in that report")
        return 0
    for f in delta["files"]:
        b, n = f["before"] or {}, f["after"] or {}
        stat = "+%d -%d" % (n.get("additions", 0), n.get("deletions", 0)) if n else "was +%d -%d" % (b.get("additions", 0), b.get("deletions", 0))
        print("%-9s %s  %s%s" % (f["change"].upper(), f["path"], stat, "  (%d new line(s))" % f["fresh"] if f["fresh"] else ""))
    print("SAME    %d file(s) unchanged" % delta["unchanged"])
    return 0
