"""The help text scan.py and report.py print (plan.py's is in plan/usage.py)."""

SCAN_USAGE = """Scan the project for /ticket-plan: stack, layout, AI guides, tooling, branch and commit conventions, plans.

  python3 scan.py [--repo DIR] [--json]

Writes .plans/.context/project.json (kept out of git) and prints a short digest.
"""

REPORT_USAGE = """Build the implementation report for a ticket's plan: the diff since the plan's base commit, with
what was done, requirement coverage, line comments, history, before/after behaviour, risks and suggestions.

  python3 report.py <ticket> [--data .plans/.context/report-<ticket>.json] [--no-open] [--repo DIR]

The data format is in references/report-schema.md. Exit 1: the data has errors (listed); nothing is written.
"""
