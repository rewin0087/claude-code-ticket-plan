"""The sections every plan has, in order, and how to recognise each heading (by its first words)."""

# key, heading written in new plans, prefixes that also match a heading the developer renamed
SECTIONS = (
    ("overview", "Overview / problem", ("overview", "problem", "summary of the problem")),
    ("cause", "Cause / why", ("cause", "why", "root cause", "reason")),
    ("requirements", "Requirements", ("requirements", "acceptance criteria", "scope")),
    ("findings", "What the code does today", ("what the code does", "findings", "current behaviour", "current behavior", "codebase")),
    ("options", "Approach options", ("approach options", "options", "alternatives", "approaches")),
    ("approach", "Approach", ("approach", "chosen approach", "solution", "design", "proposed")),
    ("todos", "Todos", ("todos", "todo", "tasks", "steps", "implementation steps")),
    ("caveats", "Caveats", ("caveats",)),
    ("factors", "Other factors", ("other factors", "factors", "dependencies", "considerations")),
    ("impact", "Impact", ("impact",)),
    ("regression", "Regression risk", ("regression",)),
    ("qa", "QA notes", ("qa", "testing", "test plan")),
    ("review", "Code review notes", ("code review", "review notes", "reviewer")),
    ("conventions", "Conventions to follow", ("conventions", "house rules")),
    ("questions", "Open questions", ("open questions", "questions")),
    ("summary", "Ticket summary", ("ticket summary", "summary for the ticket", "tl;dr", "short summary")),
    ("log", "Revision log", ("revision log", "revisions", "changelog", "history")),
)
REQUIRED = tuple(k for k, _, _ in SECTIONS)
