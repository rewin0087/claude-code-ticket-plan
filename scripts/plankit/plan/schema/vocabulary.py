"""The words a plan's front matter may use."""

TYPES = ("bugfix", "refactor", "feature", "task", "cleanup")
STATUSES = ("draft", "refined", "approved")
# the types that should weigh more than one approach option
WEIGHED_TYPES = ("bugfix", "refactor", "feature")
# front matter keys, in the order they are written
FRONT_KEYS = ("ticket", "title", "type", "status", "version", "branch", "created", "updated", "approved")
# keys that must not be empty
REQUIRED_FRONT_KEYS = ("ticket", "title", "type", "status", "version", "branch")
