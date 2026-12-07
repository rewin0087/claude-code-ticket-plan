"""Where plans and the scan cache live, relative to the project root.

  .plans/<ticket>-<slug>.md   e.g. .plans/112-keep-whole-order-on-validation-errors.md
  .plans/.context/            scan results (kept out of git through .git/info/exclude)
"""

PLANS_DIR = ".plans"
CONTEXT_DIR = ".context"
CONTEXT_FILE = "project.json"
