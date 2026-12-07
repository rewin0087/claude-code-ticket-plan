"""PlanArguments: the argparse parser for plan.py."""
import argparse

from ...plan.schema.vocabulary import TYPES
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
        sub.add_parser("list")
        sub.add_parser("ticket")
        return ap
