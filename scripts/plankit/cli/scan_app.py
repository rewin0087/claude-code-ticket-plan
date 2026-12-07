"""scan.py: scan the project and print the digest (or the JSON)."""
import argparse
import json
import sys

from ..core.errors import PlanError
from ..scan.project_scanner import ProjectScanner
from ..scan.scan_digest import ScanDigest
from .usage import SCAN_USAGE


def main(argv=None):
    ap = argparse.ArgumentParser(description=SCAN_USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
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
