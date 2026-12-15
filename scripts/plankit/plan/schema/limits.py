"""Thresholds the checker warns at."""

SUMMARY_WORDS = 220   # Part 3, the summary: an intro, read in a minute
TICKET_WORDS = 900    # Part 2 prose, the ticket description: a ticket body, not the whole plan
SECTION_WORDS = 600   # one narrative Part 1 section's prose (overview, cause, caveats...): past this it is saying things twice
NARRATIVE = ("overview", "cause", "caveats", "factors", "impact", "regression", "review")  # Approach, options, evidence, todos: full detail, no cap
MAX_TODOS = 20        # more suggests splitting the ticket
