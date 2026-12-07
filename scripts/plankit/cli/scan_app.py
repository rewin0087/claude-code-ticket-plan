"""scan.py: scan the project and print the digest (or the JSON)."""
import argparse
import json
import sys

from ..core.errors import PlanError
from ..scan.project_scanner import ProjectScanner
from ..scan.scan_digest import ScanDigest

USAGE = """Scan the project for /ticket-plan: stack, layout, AI guides, tooling, branch and commit conventions, plans.

  python3 scan.py [--repo DIR] [--json]

Writes .plans/.context/project.json (kept out of git) and prints a short digest.
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".", help="project directory (default: current; the git root is used)")
    ap.add_argument("--json", action="store_true", help="print project.json instead of the digest")
    a = ap.parse_args(argv)
    try:
        project = ProjectScanner(a.repo).run()
    except PlanError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(project, indent=1) if a.json else ScanDigest(project).format())
    return 0
