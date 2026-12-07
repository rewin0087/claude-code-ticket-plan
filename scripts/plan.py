#!/usr/bin/env python3
"""Manage /ticket-plan plan files in .plans/. Run 'plan.py --help' for the commands; the code is in plankit/cli/plan/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plankit.cli.plan.plan_app import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
