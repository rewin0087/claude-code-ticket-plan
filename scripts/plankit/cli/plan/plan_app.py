"""plan.py: parse the arguments, build the context, run the subcommand. PlanError -> exit 2."""
import sys

from ...core.errors import PlanError
from .arguments import PlanArguments
from .plan_context import PlanContext
from .registry import COMMANDS


def main(argv=None):
    ap = PlanArguments.parser()
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 2
    ctx = PlanContext(a)
    try:
        return COMMANDS[a.cmd](ctx).run()
    except PlanError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
