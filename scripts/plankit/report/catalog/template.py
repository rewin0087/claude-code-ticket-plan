"""The report page: where its template is, and the placeholders the builder fills in."""
import os

# <skill>/templates/implementation-report.html
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "templates", "implementation-report.html")
DATA, TITLE = "__REPORT_DATA__", "__TITLE__"
