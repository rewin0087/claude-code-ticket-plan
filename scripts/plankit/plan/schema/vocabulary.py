"""The words a plan's front matter may use."""

TYPES = ("bugfix", "refactor", "feature", "task", "cleanup")
# draft -> refined -> approved -> implementing -> implemented; a refine after that goes back to refined
STATUSES = ("draft", "refined", "approved", "implementing", "implemented")
# the statuses implement can start or resume from
IMPLEMENTABLE = ("approved", "implementing")
# the types that should weigh more than one approach option
WEIGHED_TYPES = ("bugfix", "refactor", "feature")
# front matter keys, in the order they are written
FRONT_KEYS = ("ticket", "title", "type", "status", "version", "branch", "created", "updated", "approved", "base", "implemented")
# keys that must not be empty
REQUIRED_FRONT_KEYS = ("ticket", "title", "type", "status", "version", "branch")
# implementation log notes: kind -> how the line starts
NOTE_KINDS = {"deviation": "Deviation", "verify": "Verified", "decision": "Decision", "note": "Note"}
