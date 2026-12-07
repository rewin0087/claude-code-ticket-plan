"""Words for names: what a slug may drop, and the branch prefixes each plan type uses."""

# dropped from a slug when it is too long
FILLER = {"a", "an", "the", "of", "for", "to", "and", "in", "on", "with", "that", "so", "it", "is", "be", "we", "our"}

# plan type -> branch prefixes teams use for it, most common first
TYPE_PREFIXES = {
    "bugfix": ("fix", "bugfix", "bug", "hotfix"),
    "feature": ("feat", "feature", "features"),
    "refactor": ("refactor", "chore", "improvement"),
    "cleanup": ("cleanup", "chore", "refactor", "maintenance"),
    "task": ("chore", "task", "feat", "feature"),
}
DEFAULT_PREFIXES = ("feat",)
