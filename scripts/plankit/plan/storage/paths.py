"""Where plans and the scan cache live, relative to the project root.

  .plans/<ticket>-<slug>.md   e.g. .plans/112-keep-whole-order-on-validation-errors.md
  .plans/.context/            scan results and report data (kept out of git through .git/info/exclude)
  .plans/reports/             implementation reports (<ticket>-run<N>.html, regenerated: <ticket>-run<N>-r<K>.html) and plan review pages (<ticket>-plan-v<N>.html)
"""

PLANS_DIR = ".plans"
CONTEXT_DIR = ".context"
CONTEXT_FILE = "project.json"
REPORTS_DIR = "reports"
