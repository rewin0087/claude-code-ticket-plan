"""Patterns for reading the team's branch and commit names."""
import re

# branches that aren't someone's work: never used to learn the convention
PERMANENT_BRANCH = re.compile(r"^(main|master|develop|development|dev|staging|stage|production|prod|qa|uat|trunk|gh-pages"
                              r"|release|releases?/.*|v?\d+\.\d+.*|HEAD)$", re.I)
# a ticket id inside a branch name: ABC-123, #ABC-123 or a 2-7 digit number
BRANCH_TICKET = re.compile(r"(?<![A-Za-z0-9])(#?[A-Z][A-Z0-9]{1,9}-\d+|\d{2,7})(?![A-Za-z0-9])")
# a branch prefix that names a kind of work (rather than a person)
TYPE_WORDS = {"feat", "feature", "features", "fix", "bugfix", "bug", "hotfix", "refactor", "chore", "task",
              "cleanup", "docs", "doc", "test", "tests", "perf", "ci", "build", "style", "spike", "improvement",
              "enhancement", "maintenance", "deps", "release", "revert"}

# commit subjects
CONVENTIONAL = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?!?: \S")
COMMIT_REFS = (("[ABC-123]", re.compile(r"\[[A-Z][A-Z0-9]+-\d+\]")), ("ABC-123", re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")),
               ("#123", re.compile(r"(?<![\w&])#\d+\b")), ("!123 (MR)", re.compile(r"(?<!\w)!\d+\b")))
GENERATED_SUBJECTS = ("Merge ", "Revert \"", "fixup!", "squash!")
