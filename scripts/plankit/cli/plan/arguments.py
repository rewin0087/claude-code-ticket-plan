"""PlanArguments: the argparse parser for plan.py."""
import argparse

from ...plan.schema.sections import TICKET_PARTS
from ...plan.schema.vocabulary import NOTE_KINDS, TYPES
from .usage import USAGE


class PlanArguments(object):
    @staticmethod
    def parser():
        ap = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
        ap.add_argument("--repo", default=".", help="project directory (default: current)")
        sub = ap.add_subparsers(dest="cmd")
        p = sub.add_parser("new")
        p.add_argument("ticket")
        p.add_argument("--title", required=True)
        p.add_argument("--type", required=True, choices=TYPES)
        p.add_argument("--branch", help="branch name (default: suggested from the team's convention)")
        p.add_argument("--force", action="store_true", help="replace an existing plan for the ticket")
        for name in ("find", "feedback", "options", "summary"):
            p = sub.add_parser(name)
            p.add_argument("ticket")
            if name == "summary":
                p.add_argument("--copy", action="store_true")
                p.add_argument("--part", choices=sorted(TICKET_PARTS), default="summary",
                               help="Part 3 (summary, the default), Part 2 (ticket), or both")
        p = sub.add_parser("check")
        p.add_argument("ticket")
        p.add_argument("--stage", choices=["draft", "refine", "approve"], default="draft")
        p.add_argument("--allow-open", action="store_true")
        p = sub.add_parser("stamp")
        p.add_argument("ticket")
        p.add_argument("--status", required=True, choices=["draft", "refined"])
        p.add_argument("--note")
        p.add_argument("--no-bump", action="store_true", help="keep the version (the first draft is v1)")
        p = sub.add_parser("rename")
        p.add_argument("ticket")
        p.add_argument("--title", required=True)
        p = sub.add_parser("approve")
        p.add_argument("ticket")
        p.add_argument("--allow-open", action="store_true")
        p.add_argument("--no-copy", action="store_true")
        p.add_argument("--part", choices=sorted(TICKET_PARTS), default="both",
                       help="what to print and copy: Part 3 + Part 2 (both, the default), or one of them")
        p.add_argument("--no-review", action="store_true", help="don't write the review page")
        p.add_argument("--no-open", action="store_true", help="write the review page but don't open it")
        p = sub.add_parser("review")
        p.add_argument("ticket")
        p.add_argument("--no-open", action="store_true", help="write the page but don't open it")
        sub.add_parser("list")
        sub.add_parser("ticket")
        PlanArguments._implement(sub)
        return ap

    @staticmethod
    def _implement(sub):
        p = sub.add_parser("start")
        p.add_argument("ticket")
        p.add_argument("--any-branch", action="store_true", help="implement on the current branch, not the plan's")
        p.add_argument("--allow-dirty", action="store_true", help="start although there are uncommitted changes")
        p = sub.add_parser("tick")
        p.add_argument("ticket")
        p.add_argument("todo")
        p.add_argument("--note")
        p = sub.add_parser("halt")
        p.add_argument("ticket")
        p.add_argument("--reason", required=True)
        p.add_argument("--todo")
        p = sub.add_parser("note")
        p.add_argument("ticket")
        p.add_argument("--kind", required=True, choices=sorted(NOTE_KINDS))
        p.add_argument("--text", required=True)
        p.add_argument("--todo")
        p = sub.add_parser("finish")
        p.add_argument("ticket")
        p.add_argument("--partial", action="store_true", help="end the run with todos still open")
        p.add_argument("--note")
        for name in ("progress", "suggestions"):
            sub.add_parser(name).add_argument("ticket")
