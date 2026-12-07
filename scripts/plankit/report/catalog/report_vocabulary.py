"""The values the report data may use. See references/report-schema.md."""
import re

REQUIREMENT_STATUSES = ("done", "partial", "not_done", "not_applicable")
TODO_STATUSES = ("done", "partial", "skipped", "not_done")
RUN_STATUSES = ("complete", "partial", "blocked")
COMMENT_KINDS = ("risk", "recommendation", "suggestion", "note", "praise")
SUGGESTION_PRIORITIES = ("recommended", "optional")
SUGGESTION_KINDS = ("fix", "improvement", "test", "refactor", "performance", "security", "docs")
EFFORTS = ("low", "medium", "high")
CHECK_STATUSES = ("pass", "fail", "warn", "not_run")
REQUIRED_TOP = ("headline", "overview", "requirements")
# lists of markdown strings
NOTE_LISTS = ("caveats", "factors", "pitfalls", "holes")
SUGGESTION_ID = re.compile(r"^S\d+$")
