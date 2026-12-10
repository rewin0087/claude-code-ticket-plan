"""Thresholds the checker warns at."""

SUMMARY_WORDS = 220   # Part 3, the summary: an intro, read in a minute
TICKET_WORDS = 900    # Part 2 prose, the ticket description: a ticket body, not the whole plan
PLAN_WORDS = 3000     # Part 1 prose: past this it reads as a story; tighten it (code, schema and contracts don't count)
SECTION_WORDS = 600   # one Part 1 section's prose: past this it is probably saying things twice
MAX_TODOS = 20        # more suggests splitting the ticket
