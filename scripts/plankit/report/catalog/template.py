"""The report pages: where their templates are, and the placeholders the builder fills in."""
import os

TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "templates")
# the implementation report (report.py) and the plan review page (plan.py review, plan.py approve)
TEMPLATE = os.path.join(TEMPLATES, "implementation-report.html")
PLAN_TEMPLATE = os.path.join(TEMPLATES, "plan-review.html")
DATA, TITLE = "__REPORT_DATA__", "__TITLE__"
