"""The one-line guide each section of a new plan starts with, as a '<!-- plan: ... -->' comment.

The checker fails while any guide is left, so each one gets replaced by real content.
"""

GUIDES = {
    "overview": "2-4 sentences: who is affected, what they see or need, and what this ticket changes about it.",
    "cause": "Why the change is needed. Bugfix: the root cause with file:line evidence. Refactor: the cost of the current shape. Feature: the need behind it.",
    "requirements": "R1, R2...: each requirement as a testable acceptance criterion. Mark anything assumed as (assumed).",
    "findings": "What the code does today: entry points, the flow, the files and functions involved (path:line), similar code to copy.",
    "options": "**Decision:** <id> · <name>: why (chosen by agents vN). A comparison table, then '### A · Name' per option: idea, design pattern and logic, where it lands, for, against, external reference, size, verdict.",
    "approach": "The chosen option in detail: design pattern, logic flow step by step, new names, data and contracts; what is out of scope.",
    "todos": "- [ ] **T1 · Title** (`path/to/file`): what to change, how, done when... Covers R1. Order them so the build stays green.",
    "caveats": "Things that could bite: migrations, data backfills, config / env vars / flags, deploy order, breaking contracts, limits.",
    "factors": "Performance, security, permissions, i18n, accessibility, observability, dependencies, other teams or tickets.",
    "impact": "Who and what is affected: users, APIs, jobs, reports, other modules that call the changed code.",
    "regression": "What could break next to the change, how likely, and which existing tests cover it (or not).",
    "qa": "- [ ] Scenario: steps -> expected result. Happy path, validation, errors, edge cases, permissions, one regression check.",
    "review": "What a reviewer should look at closely, and what they can skim.",
    "conventions": "The house rules this change follows: from the AI guides, linters and similar code; branch and commit naming.",
    "questions": "- [ ] Q1: a question for product or the team, with the default you will take if nobody answers. 'None.' when settled.",
    "summary": "Under ~200 words, plain Markdown, to paste into the ticket for approval: problem, cause, approach, scope, risk, QA focus.",
    "log": "",
}

