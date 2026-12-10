"""The parts and sections every plan has, in order, and how to recognise each heading (by its first words).

A plan has three parts, each under its own '# Part N · ...' heading, then the logs:

  Part 1 · Implementation plan   the full plan Claude implements from: deep overview, reasoning, the
                                 approach comparison, code snippets, and the evidence behind every claim
  Part 2 · Ticket description    a concise implementation plan derived from Part 1, for the ticket body
  Part 3 · Summary               the shorter version of Part 2: the intro

Parts 2 and 3 stand alone: each is read without the others, so neither refers to plan ids or other parts.
  Logs                           the implementation log and the revision log (written by the scripts)
"""

# key, heading written in new plans, prefixes that also match a heading the developer renamed
SECTIONS = (
    ("overview", "Overview / problem", ("overview", "problem", "summary of the problem")),
    ("cause", "Cause / why", ("cause", "why", "root cause", "reason")),
    ("requirements", "Requirements", ("requirements", "acceptance criteria", "scope")),
    ("findings", "What the code does today", ("what the code does", "findings", "current behaviour", "current behavior", "codebase")),
    ("evidence", "Evidence", ("evidence", "proof", "sources")),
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
    ("ticket", "Ticket description", ("ticket description", "description for the ticket", "description")),
    ("summary", "Summary", ("summary", "ticket summary", "intro", "tl;dr", "short summary")),
    ("implementation", "Implementation log", ("implementation log", "implementation")),
    ("log", "Revision log", ("revision log", "revisions", "changelog", "history")),
)
# written by the scripts once implementation starts; not part of a new plan
OPTIONAL = ("implementation",)
REQUIRED = tuple(k for k, _, _ in SECTIONS if k not in OPTIONAL)

# the '# ' part headings, and the sections each one holds
PARTS = (
    ("Part 1 · Implementation plan", ("overview", "cause", "requirements", "findings", "evidence", "options", "approach",
                                      "todos", "caveats", "factors", "impact", "regression", "qa", "review",
                                      "conventions", "questions")),
    ("Part 2 · Ticket description", ("ticket",)),
    ("Part 3 · Summary", ("summary",)),
    ("Logs", ("implementation", "log")),
)
PART_OF = dict((key, i) for i, (_, keys) in enumerate(PARTS) for key in keys)

# what approve and 'plan.py summary --part' print and copy: name -> (section keys, label)
TICKET_PARTS = {
    "summary": (("summary",), "Summary (Part 3)"),
    "ticket": (("ticket",), "Ticket description (Part 2)"),
    "both": (("summary", "ticket"), "Summary + ticket description"),
}
