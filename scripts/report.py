#!/usr/bin/env python3
"""Build the /ticket-plan implementation report. Run 'report.py --help'; the code is in plankit/report/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plankit.cli.report_app import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
