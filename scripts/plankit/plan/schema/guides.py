"""The one-line guide each section of a new plan starts with, as a '<!-- plan: ... -->' comment.

The checker fails while any guide is left, so each one gets replaced by real content.
"""

GUIDES = {
    "overview": "A deep overview: the context, who is affected and what they see or need, how the flow works today, what this ticket changes, and how the pieces fit.",
    "cause": "Why the change is needed. Bugfix: the root cause with file:line evidence. Refactor: the cost of the current shape. Feature: the need behind it.",
    "requirements": "R1, R2...: each requirement as a testable acceptance criterion. Mark anything assumed as (assumed).",
    "findings": "What the code does today: entry points, the flow, the files and functions involved (path:line), similar code to copy. Cite the evidence (E1...).",
    "evidence": "The proof behind the plan, numbered E1, E2...: the code excerpts it relies on (path:line + a short fenced snippet), the commits that explain them, tests that pin today's behaviour, external references. Other sections cite them (E1).",
    "options": "**Decision:** <id> · <name>: why (chosen by agents vN). A comparison table, then '### A · Name' per option: idea, design pattern and logic, where it lands, for, against, external reference, size, verdict.",
    "approach": "The chosen option in detail: design pattern, logic flow step by step, new names, data and contracts, with code sketches; what is out of scope.",
    "todos": "- [ ] **T1 · Title** (`path/to/file`): what to change, how, done when... Tests: `path/to/test` (new|update): what it checks. Covers R1. Indented under it: a code sketch (today -> after). Every todo names its tests, or 'No test: <why>'.",
    "caveats": "Things that could bite: migrations, data backfills, config / env vars / flags, deploy order, breaking contracts, limits.",
    "factors": "Performance, security, permissions, i18n, accessibility, observability, dependencies, other teams or tickets.",
    "impact": "Who and what is affected: users, APIs, jobs, reports, other modules that call the changed code.",
    "regression": "What could break next to the change, how likely, and which existing tests cover it (or not).",
    "qa": "- [ ] Scenario: steps -> expected result. Happy path, validation, errors, edge cases, permissions, one regression check.",
    "review": "What a reviewer should look at closely, and what they can skim.",
    "conventions": "The house rules this change follows: from the AI guides, linters and similar code; branch and commit naming.",
    "questions": "- [ ] Q1: a question for product or the team, with the default you will take if nobody answers. 'None.' when settled.",
    "ticket": "Part 2, the ticket description: a concise implementation plan derived from Part 1 (~300-700 words, plain Markdown): Goal, Context (problem and cause), Approach (the decision only), Implementation steps (numbered, files and tests), Contract if any, Acceptance criteria, Risks, QA, Out of scope, Open questions (question + recommendation). Stands alone: no R1/T1/E1/Q1 ids, no rejected options, no pointers to Part 1.",
    "summary": "Part 3, the summary: the shorter version of Part 2 (under ~200 words): goal, problem and cause, approach, changes, out of scope, risk, QA focus, branch. Stands alone: no ids, no pointers to other parts.",
    "log": "",
}

