"""How the diff is collected: context, limits, and what's left out."""
from ...plan.storage.paths import PLANS_DIR

CONTEXT_LINES = 3       # unchanged lines around each change
MAX_FILES = 300
MAX_LINES_PER_FILE = 4000
# the plans themselves are never part of the code diff
EXCLUDE_PATHSPEC = ":(exclude)%s" % PLANS_DIR
