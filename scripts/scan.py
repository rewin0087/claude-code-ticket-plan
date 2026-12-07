#!/usr/bin/env python3
"""Scan the project for /ticket-plan. Run 'scan.py --help' for the options; the code is in plankit/cli/scan_app.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plankit.cli.scan_app import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
