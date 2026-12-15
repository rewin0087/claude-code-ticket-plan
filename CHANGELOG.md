# Changelog

## 1.4.0

- **`/ticket-plan regenerate <ticket>`** (or `regen`): rebuild the implementation report after the code changed (review fixes, manual edits, more iterations).
  - It writes the next revision, `.plans/reports/<ticket>-run<N>-r<K>.html`, and keeps the earlier ones.
  - A **Since the last report** panel: the new `changes_since` note, files new, updated or reverted, coverage, todos, +/- and comments before → after, requirements and checks that moved, suggestions added or dropped.
  - Lines that are new since the last report are marked in the diff. **Updates only** (`u`) hides the unchanged files, and files that changed reopen even if they were marked viewed.
  - The plan's Implementation log gets a `Report regenerated` line. It never changes code or the plan's status.
- **`report.py <ticket> --changes`** lists what changed since the run's latest report, without writing anything. **`report.py <ticket> --regenerate`** builds the next revision.

## 1.3.0

- **Parts are isolated.** Part 1 is the complete plan. Part 2 is derived from it, and Part 3 from Part 2. Each stands alone.
- **Part 2 uses an implementation-plan format:** Goal, Context, Approach (the decision only), numbered Implementation steps with files and tests, Contract, Acceptance criteria, Risks, QA, Out of scope, Open questions (question + recommendation).
- **Part 3 is the shorter version of Part 2.**
- **Concise wording, complete detail.** Bullets and short sentences, one fact per line, with each thing said once. Part 1 is never a summary: the Approach, options, evidence and todos are written in full, and DB schema, API contracts and diagrams get the most room. Parts 2 and 3 are the short versions.
- **The Approach is spelled out in full:** pattern and fit, how it works step by step, components and their interfaces, data and contracts, a diagram, errors and edge cases, and what's out of scope.
- **Refine rewrites in place and never appends,** but never drops Part 1 detail that is still true.
- **Length checks count prose only** (code blocks don't count).
  - The checker caps only the narrative sections (overview, cause, caveats...) at 600 words.
  - It warns when the Approach reads like a summary.
- **The checker warns** when Part 2 or Part 3 use plan ids (R1, T1, E1, Q1) or point at another part, and when Part 3 isn't shorter than Part 2.

## 1.2.0

- **`/ticket-plan report <ticket>`**: the **plan review page**, `.plans/reports/<ticket>-plan-v<N>.html`.
  - The whole plan, rendered in the browser: every part and section, the options table, todos and code sketches, with an outline.
  - Comment on any paragraph, list item, todo, table row, code block or section, as a Change, Question or Note.
  - **Choose** an approach option. Add an overall comment.
  - Decide **Approve** or **Request changes**. Then **Copy command**: `approve`, `refine` with the comments, or `refine --approve`.
  - Comments are kept in the browser, per plan version.
- **`approve` writes the page too, pre-approved.** The developer can keep the approval, comment (refine, then approve again), or **withdraw** it (refine only). Implement waits until it's approved again. `--no-review` skips the page; `--no-open` doesn't open it.
- **`refine --approve`**: refine with the feedback, then approve when nothing is left to ask.
- Refine reads pasted review-page feedback: `>> [Section › quote] kind: text`, `>> choose C`, `Overall:`.
- `plan.py review <ticket> [--no-open]`. `TICKET_PLAN_NO_OPEN=1` stops any page from opening (tests, CI).

## 1.1.0

- **`/ticket-plan implement <ticket>`**: builds an approved plan todo by todo.
  - It stays in each todo's scope: the files it names, plus minimal companions, which it logs.
  - It runs each todo's tests and ticks the todo off in the plan.
  - It **halts and asks** when:
    - the plan is wrong about the code;
    - a todo needs an out-of-scope change;
    - a requirement is ambiguous;
    - tests fail outside the todo.

    The choices are: refine the plan (then approve, then resume), adjust, skip, or stop.
  - It ends with verification, a self-review and an independent review agent (skip with `--quick`).
  - `--commit` makes one commit per todo in the team's style. Without it, nothing is committed.
- **Implementation report** (`report.py`): a self-contained HTML page that opens in the browser. It shows:
  - what was done, and each requirement's coverage (done, partial with a percent and the reason, or not done);
  - the diff since the plan's base commit, with each **changed block** outlined (added, removed or changed), word-level highlights, and line comments (risk, recommendation, suggestion, note, praise);
  - the business logic before → after, and the history of the changed code;
  - design and structure, verification, deviations and halts, caveats, other factors, edge cases, pitfalls and holes;
  - suggestions with Apply / Skip and **Copy refine command**.
- **Suggestions loop:** the report's suggestions are listed in the plan's new **Implementation log**. Approved ones (ticked, or pasted as a refine command) must become todos (`→ T6`) before the plan can be approved again; the next run diffs from the same base.
- `plan.py`: `start`, `tick`, `halt`, `note`, `finish`, `progress` and `suggestions`; statuses `implementing` and `implemented`; front matter `base` and `implemented`.
- **Three parts in every plan:**
  - **Part 1 · Implementation plan**: what Claude implements from. A deep overview, reasoning, the approach comparison, code snippets (a code outline in the Approach, today → after sketches under the todos) and a new **Evidence** section: code excerpts at `path:line`, commits, tests and references, numbered E1, E2... and cited by the other sections. `implement` re-checks the evidence before editing and halts when it no longer holds.
  - **Part 2 · Ticket description**: a shorter version of Part 1 for the ticket body.
  - **Part 3 · Summary**: the intro, with the goal and the complete list of changes (the old Ticket summary; a `## Ticket summary` heading still counts as Part 3).
  - `approve` copies Part 3 + Part 2; `plan.py summary --part summary|ticket|both`.
  - New checks: Part 1 has code snippets and cited evidence; Part 2 is shorter than Part 1; the part headings are present.
- **Every change has a test.**
  - Every todo names its tests (`Tests: \`path\` (new|update): what it checks`), or says `No test: <why>`.
  - Every requirement is covered by a tested todo. `check` warns about gaps, and `approve` refuses them.
  - `implement` writes the named tests with each todo.
  - In the report, `done` and `partial` requirements must cite their tests.
  - A new **Tests** section lists the changed tests, and flags changed source files with no test change.
- The diff is collected through a temporary index, so the developer's staging is never touched.

## 1.0.0

- `/ticket-plan <ticket>`: scans the project, reads its house rules, explores the code the ticket touches, and writes `.plans/<ticket>-<goal>.md` (draft, v1). The plan covers:
  - overview / problem, cause, requirements, what the code does today, approach;
  - todos, caveats, other factors, impact, regression risk;
  - QA notes, code review notes, conventions to follow, open questions;
  - a ticket summary to paste into GitLab or GitHub, and a revision log.
- **Approach options:** before choosing a design, 2-4 competing approaches are compared. One Explore agent per option finds evidence for and against it in the code; a reference scout finds external backing (framework docs for the version in use, RFCs, advisories, pattern catalogues) with generic, privacy-safe queries; a challenge round runs when it's close. The plan records a comparison table, each option's pattern, logic, evidence, references, size and verdict, and the **Decision**. `--quick` skips the agents; `--deep` widens the comparison.
- `/ticket-plan refine <ticket>`: applies the feedback typed after the command, plus `>>` comments and answered questions in the file. It checks each piece of feedback against the code, narrows the plan and bumps the version. When the goal changes, the file is renamed. For the approach, the developer can `>> choose C`, add `>> option: ...` or `>> challenge B: ...`, and `refine <ticket> compare` re-runs the comparison.
- `/ticket-plan approve <ticket>`: final check (a decided approach option, no open `>>` comments, questions answered or deliberately left open), marks the plan approved, shows it, and copies the ticket summary to the clipboard.
- `scan.py`: languages, frameworks and test tools from the manifests; test and migration folders; AI assistant guides (`CLAUDE.md`, `AGENTS.md`, Cursor, Copilot, Windsurf and Cline rules), contributing docs, ADRs, linters, CI and templates; the team's branch naming pattern and commit style; the existing plans.
- `plan.py`: `new`, `find`, `feedback`, `options`, `check`, `stamp`, `rename`, `approve`, `summary`, `list` and `ticket`. Suggests a branch name that follows the team's pattern, or uses the existing branch for the ticket.
- Any language or framework; Python 3.8+ standard library only.
- Code layout: `plankit/` is grouped by concern (`core`, `scan/{catalog,project,rules,conventions}`, `plan/{schema,naming,document,checks,storage,lifecycle}`, `cli/plan/commands/{read,write}`), one class per file, with data kept apart from logic.
