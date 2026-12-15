# claude-code-ticket-plan: implementation plans for a ticket, before the code, with Claude Code

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-7c4dff)](https://github.com/rewin0087/claude-code-ticket-plan#setup)
[![Version](https://img.shields.io/github/v/tag/rewin0087/claude-code-ticket-plan?sort=semver&label=version)](https://github.com/rewin0087/claude-code-ticket-plan/tags)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Website](https://img.shields.io/badge/docs-website-blue)](https://rewin0087.github.io/claude-code-ticket-plan/)

**`/ticket-plan` is a skill and plugin for [Claude Code](https://claude.com/claude-code)** that turns a ticket into an **implementation plan** before anyone writes code. Give it the ticket number and the requirements. It learns the project's house rules, explores the code the ticket touches, has agents argue competing approaches against the code and external references, and writes `.plans/<ticket>-<goal>.md`. You shape the plan with feedback until it's right, then approve it. Then `/ticket-plan implement` builds it, todo by todo, stopping to ask when the plan and the code disagree. It opens an HTML report of what was done: requirement coverage in percent, the diff with highlighted change blocks and line comments, and suggestions you can feed back into the plan.

**Website:** https://rewin0087.github.io/claude-code-ticket-plan/

- [Overview](#overview)
- [Setup](#setup)
- [How to use](#how-to-use)
- [Reviewing the plan in the browser](#reviewing-the-plan-in-the-browser)
- [Implementing the plan](#implementing-the-plan)
- [Samples](#samples)
- [How it works](#how-it-works)
- [Code layout](#code-layout)

## Overview

```text
/ticket-plan 482            explore the code, compare approaches, write the first draft   → v1 draft
/ticket-plan refine 482     apply your feedback and '>>' comments, narrow it down         → v2, v3… refined
/ticket-plan report 482     open the whole plan in the browser: comment, choose, approve  → (no change)
/ticket-plan approve 482    final check, mark approved, copy the summary + ticket text,
                            reopen the page pre-approved: keep, comment or withdraw      → approved
/ticket-plan implement 482  build it todo by todo, halt on blockers, open the HTML report   → implemented
```

The review page builds the command to paste back: `approve`, `refine` with your comments, or
`refine --approve` to apply them and approve in one go. Until it's approved again, `implement` waits.

Suggestions from the report go back into the plan: approve the ones you want, `refine` turns them
into todos, then `approve` and `implement` again.

Every step updates the same file, `.plans/<ticket>-<goal>.md`, and ends with a short summary in the chat.

**A plan has three parts:**

| Part | For | What it is |
|---|---|---|
| **1 · Implementation plan** | Claude implements from it; developers and reviewers check it | The complete plan: a deep overview, the reasoning, the approach comparison, code snippets (the code today and a sketch of each change) and the **Evidence** behind every claim |
| **2 · Ticket description** | The ticket body | A shorter version of Part 1: problem, cause, acceptance criteria, approach and why, the changes with files and tests, risks, QA, out of scope |
| **3 · Summary** | The intro | The goal and the complete list of changes, in under ~200 words |

`approve` copies Part 3 then Part 2, which together are the whole ticket body.

**What Part 1 contains:**
- **Overview / problem** (a deep overview), **Cause / why** (with `path:line` evidence), **Requirements** as testable criteria, and **What the code does today**.
- **Evidence**: the proof, numbered E1, E2...: code excerpts at `path:line`, the commits that explain them, the tests that pin today's behaviour, and external references. The other sections cite them, and `implement` re-checks them before it edits.
- **Approach options**: 2-4 competing approaches compared side by side. Each one has its design pattern and logic, evidence for and against from your code, external references, size, risk and a verdict. The section ends with the **Decision**.
- **Approach**: the chosen option in full: pattern and fit, how it works step by step, components and interfaces, schema and API contracts, a diagram, errors and edge cases, with a code outline, and what is out of scope.
- **Todos**: ordered, specific, tied to requirements, each naming the files it changes **and the tests that prove it**, with a code sketch (today → after) for the non-trivial ones. Every requirement must be covered by a test, and approval is blocked until it is.
- **Caveats**, **Other factors** (performance, security, i18n...), **Impact** and **Regression risk**.
- **QA notes**, **Code review notes**, **Conventions to follow** and **Open questions**.
- Then **Part 2 · Ticket description**: a concise implementation plan derived from Part 1 (goal, context, approach, numbered steps with files and tests, contract, acceptance criteria, risks, QA, out of scope, open questions with a recommendation).
- **Part 3 · Summary**: the shorter version of Part 2.
- Concise wording, complete detail: bullets, one fact per line. Part 1 is never a summary; its Approach is written in full (flow step by step, components, schema, API contracts, diagrams, errors). Parts 2 and 3 are the short versions.
- Parts 2 and 3 stand alone: no plan ids (R1, T1, E1, Q1), no rejected options, no pointers to other parts. The checker warns if they slip in.
- Then a **Revision log**.

![A plan written by /ticket-plan: front matter, overview, cause with file:line evidence, approach options with the decision, todos tied to requirements, a developer's >> comment, regression risk and the summary](docs/images/plan-rendered.png)

**What it does well:**
- **Agents argue the approach; you decide.**
  - It formulates 2-4 genuinely different approaches:
    - a conservative one;
    - a structural one (a pattern, a new object);
    - the one the framework docs recommend;
    - any you proposed.
  - Each option gets its own agent that looks for evidence for **and** against it in your code.
  - A reference scout looks for external backing: framework docs for your versions, RFCs, advisories and pattern catalogues.
  - When two options are close, a challenge round tests each one against the others' objections.
  - Claude reads the code the agents cite, scores every option and records the decision. You can overrule it in the file.
- **It learns the house rules first:**
  - `CLAUDE.md` and `AGENTS.md`, Cursor, Copilot, Windsurf and Cline rules;
  - `CONTRIBUTING`, architecture docs and ADRs;
  - linter configs;
  - the closest similar feature in the code.
- **It uses your naming.** It learns the branch pattern from your existing branches and the commit style from `git log`, and suggests a branch name that fits. If a branch for the ticket already exists, it uses that one.
- **It explores instead of guessing.** It cites `path:line`, finds callers and tests, and pins the root cause of a bug. Anything it couldn't confirm is marked **(assumed)**.
- **It adapts to the ticket type:**
  - bugfixes start with a failing test;
  - refactors start with characterisation tests;
  - features reuse the closest existing feature;
  - cleanups prove the code is dead before deleting it.
- **It works on any stack:** Ruby, Python, JavaScript/TypeScript, Go, Rust, Java/Kotlin, C#, PHP, Elixir, Swift, Dart and more.
- **It implements, carefully, when you ask.** Only `implement` changes code, and only what the approved todos say: the files they name plus minimal companions, which it logs. When the plan is wrong about the code, a todo needs an out-of-scope change, or tests fail outside a todo, it **halts and asks you**: refine the plan, adjust, skip the todo, or stop.
- **The implementation report** opens in your browser:
  - what was done, and each requirement's coverage (100%, partial with a percent and the reason, or not done);
  - the diff with each **changed block** outlined (added, removed or changed) on top of line and word highlights, plus comments on the lines: risks, recommendations, suggestions, notes, praise;
  - the tests: which test files changed, and any changed source file with no test change (a requirement marked done must cite its tests);
  - the business logic before → after, and the history of the changed code (how it was, why, how it is now);
  - the design and structure, verification results, caveats, other factors, edge cases, pitfalls and holes;
  - suggestions you mark Apply or Skip, then copy as a ready-made `refine` command.
- **Nothing is pushed or posted.** Plans live in `.plans/`. Code changes stay uncommitted unless you pass `--commit` to implement.

## Setup

### 1. Requirements

- [Claude Code](https://claude.com/claude-code).
- Python 3.8+, standard library only. There is nothing to `pip install`.
- `git`, recommended for the branch and commit conventions.
- Optional: `glab` (GitLab) or `gh` (GitHub), logged in, to read the issue by its number.
- Optional: a clipboard tool, used to copy the summary on approval:
  - macOS: `pbcopy`;
  - Linux: `wl-copy`, `xclip` or `xsel`;
  - Windows/WSL: `clip.exe`.

### 2. Install

**Option A: as a Claude Code plugin (recommended).** In Claude Code:

```text
/plugin marketplace add rewin0087/claude-code-ticket-plan
/plugin install ticket-plan@rewin0087-ticket-plan
```

Or from a shell: `claude plugin marketplace add rewin0087/claude-code-ticket-plan && claude plugin install ticket-plan@rewin0087-ticket-plan`.

Claude Code namespaces plugin commands, so the plugin runs as **`/ticket-plan:ticket-plan`**. Update it with `claude plugin update ticket-plan@rewin0087-ticket-plan`.

**Option B: as a standalone skill, so you can type plain `/ticket-plan`.** For every project:

```bash
git clone https://github.com/rewin0087/claude-code-ticket-plan.git ~/.claude/skills/ticket-plan
```

For one project only (available when you start `claude` in that project):

```bash
git clone https://github.com/rewin0087/claude-code-ticket-plan.git <repo>/.claude/skills/ticket-plan
```

Update with `git -C ~/.claude/skills/ticket-plan pull`.

> Claude Code looks for project skills from the folder you start it in, up to that repo's root. If you work across several repos, install the skill globally so it's available in each one.

### 3. Check it works

Restart Claude Code (or start it in your project), type `/` and look for `ticket-plan`. Then try the scan on its own, from your project:

```bash
python3 ~/.claude/skills/ticket-plan/scripts/scan.py      # standalone install
```

It prints what the skill learns about your project (see [the sample](#the-project-scan)).

### 4. Permissions

The skill pre-approves only what it needs:
- its own scripts, `scan.py`, `plan.py` and `report.py`;
- read-only git commands: `log`, `show`, `grep`, `ls-files`, `status`, `diff`, `branch`, `blame`;
- `glab issue view` / `gh issue view`, to read the ticket;
- reading files, and writing inside `.plans/`;
- `WebSearch` and `WebFetch`, for external references and ticket URLs.

Anything else asks you first. That includes, in `implement`, editing your code and running your tests, unless your Claude Code permission settings already allow them.

## How to use

Run it from the project the ticket is for. Plugin installs type `/ticket-plan:ticket-plan` wherever these examples say `/ticket-plan`.

| Command | What it does |
|---|---|
| `/ticket-plan <ticket>` + requirements | Scan, explore, compare approaches, write the first draft (v1) |
| `/ticket-plan <ticket> --quick` | The same, with no agents: 1-2 options from Claude alone (the default for small tasks) |
| `/ticket-plan <ticket> --deep` | Up to 4 options and always a challenge round, for risky changes |
| `/ticket-plan refine <ticket>` + feedback | Apply the feedback and the `>>` comments in the file, verify them, narrow the plan |
| `/ticket-plan refine <ticket> compare` | Run the approach comparison again, for example after the scope changed |
| `/ticket-plan report <ticket>` | Open the plan review page: the whole plan in the browser, to comment on, choose an option, and approve or request changes |
| `/ticket-plan refine <ticket> --approve` + feedback | Refine with the feedback, then approve if nothing is left to ask (the review page builds this) |
| `/ticket-plan approve <ticket>` | Final check, mark approved, copy Part 3 + Part 2 (the ticket body), and open the review page pre-approved |
| `/ticket-plan implement <ticket>` | Build the approved plan, then open the implementation report |
| `/ticket-plan implement <ticket> --commit` | The same, with one commit per todo in your team's commit style |
| `/ticket-plan implement <ticket> --quick` | Skip the independent review agent at the end |
| `/ticket-plan regenerate <ticket>` | The code changed after the report: re-verify and write the next revision of the report, with what changed since the last one |
| `/ticket-plan show <ticket>` | Status, options and the decision, with no changes |
| `/ticket-plan list` | Every plan in `.plans/` |
| `... -- <instructions>` | Extra instructions for any step, for example `-- focus on the API; the UI is another ticket` |

**The ticket** can be `123`, `#123`, `ABC-123` or an issue URL. If you leave it out, it's taken from the branch name (`fix/482-...`).

**The requirements** can be:
- text on the lines after the command;
- a file (`.md`, `.txt`, `.pdf`, `.docx`);
- a screenshot or a mockup;
- a URL;
- nothing, when `glab` or `gh` can read the issue.

```text
/ticket-plan ABC-123 docs/tickets/abc-123.md
/ticket-plan 482 ./screenshots/order-error.png
/ticket-plan https://gitlab.example.com/shop/app/-/issues/482
```

**Feedback in the file:** write lines starting with `>>` anywhere in the plan, then run `refine`. Each one is checked against the code, then applied or answered with a reason, and removed. To answer an open question, tick it and write the answer: `- [x] Q1: ... **Drop the line** (PO, 7 Dec)`.

**Shaping the approach:**

| Write in the plan | What happens |
|---|---|
| `>> choose C` | C becomes the decision, and the Approach, Todos, risk sections, QA notes, and Parts 2 and 3 are rewritten to match |
| `>> option: <your idea>` | Your idea becomes the next option, researched and scored like the others. It is never dropped silently |
| `>> challenge B: <objection>` | The objection is checked against the code, and the answer is recorded under the option |
| `>> pattern: ...`, or a comment on the logic | The chosen option's design and logic are reshaped, then the todos |

**Approval** is refused while any of these is still true:
- a `>>` comment is left in the file;
- an open question has no answer (unless you choose to approve with it open);
- the Decision doesn't name one of the options.

### The plan file

```text
.plans/
  482-return-whole-order-with-every-line-error.md
  ABC-123-add-partial-refunds.md
  .context/project.json       scan cache, kept out of git through .git/info/exclude
```

- **Name:** the slug is the core goal of the change. If the goal changes during refine, the file is renamed to match.
- **Front matter:** `ticket`, `title`, `type`, `status` (draft → refined → approved), `version`, `branch` and the dates.
- **Rules:** see [references/plan-format.md](references/plan-format.md) for the rules and a full example.
- **In git:** the plans are plain Markdown. You can commit them and review them in a merge request, or keep them local; that's up to the team.

## Reviewing the plan in the browser

`/ticket-plan report 482` opens the whole plan as a page: every part and section, the options
table, the todos with their code sketches. `/ticket-plan approve 482` opens the same page for the
approved version, **pre-approved**.

![The plan review page, approved: keep the approval or withdraw it, an overall comment, and the refine --approve command it builds](docs/images/plan-review.png)

- Hover any paragraph, todo, table row or code block and click **+** to comment: a **Change**, a
  **Question** or a **Note**. Or comment on a whole section.
- **Choose** another approach option.
- Decide: **Approve** or **Request changes**. On an approved plan, **Keep approved** or **Withdraw
  approval**.
- **Copy command** and paste it into Claude Code.

![Comments on the plan's todos: a question pinned under T2, and a change being written on T3](docs/images/plan-review-comments.png)

| You chose | It builds |
|---|---|
| Approve, no comments | `/ticket-plan approve 482` |
| Approve or keep approved, with comments | `/ticket-plan refine 482 --approve` + your comments |
| Request changes, or withdraw approval | `/ticket-plan refine 482` + your comments |
| Keep approved, no comments | `/ticket-plan implement 482` |

Your comments arrive as `>> [Todos › T2 · Split normalising…] question: …` lines, so refine
verifies them like any `>>` comment. Refining an approved plan sets it back to `refined`, so
nothing is implemented until it's approved again. Comments stay in your browser, per version. The
format is in [references/plan-review.md](references/plan-review.md).

## Implementing the plan

```text
/ticket-plan implement 482
```

1. **Start:** it checks the plan is approved, that you're on the plan's branch, and that the tree is clean before the first run. If not, it asks you. It records the base commit the report will diff against.
2. **Each todo, in order:**
   - re-read the code, then make the smallest change, in the house style;
   - stay in scope;
   - run the todo's tests and tick it in the plan.

   A different but equivalent way of doing it is logged as a deviation.
3. **Halts:** when the plan doesn't match the code, a requirement is ambiguous, or a fix needs out-of-scope changes, it records the blocker and asks you what to do. If you choose **refine**, it updates the plan, you approve it, and the run resumes.
4. **Verify and review:**
   - tests and linters;
   - a self-review of the diff;
   - one independent review agent, looking for holes and pitfalls;
   - the git history of every changed block.
5. **Report:** `.plans/reports/482-run1.html` opens in your browser, and the plan gets an **Implementation log** with the run, the halts, the report and its suggestions.

![The implementation report: overview with 90% of requirements covered, todos done, files changed, and the requirements coverage table with done, partial and percent](docs/images/report-overview.png)

![The report's diff: changed blocks outlined as added, removed or changed, word-level highlights, and risk, note and praise comments on the lines](docs/images/report-diff.png)

**Applying suggestions:** mark them **Apply** or **Skip** in the report and click **Copy refine command**. Or tick them in the plan:

```markdown
**Suggestions from the report** (tick the ones to apply, then run `/ticket-plan refine 482`)

- [x] S1 · Treat a non-numeric quantity as a line error (recommended · fix · effort low) — `shop/orders/create.py:23`
- [ ] S2 · Find where the order form lives, to finish T5 (optional · docs · effort low)
```

`refine` turns each approved suggestion into a todo and marks it `→ T6`. Approval is blocked until every approved suggestion has a todo. Then `approve` and `implement` again: run 2 starts from the same base, so its report shows the whole change.

**Regenerating the report:** when the code moves on after the report (review fixes, your own edits, another iteration), run:

```text
/ticket-plan regenerate 482
```

Claude lists what changed since the last report (`report.py 482 --changes`), re-runs the checks, updates the report data and writes the next revision, `.plans/reports/482-run1-r2.html`. Earlier revisions are kept. The new one opens with a **Since the last report** panel: what changed and why, the files that are new, updated or reverted, coverage and other numbers before → after, and the requirements, checks and suggestions that moved. Lines that are new since the last report are marked in the diff, and **Updates only** (`u`) hides the files that didn't change. It never changes code or the plan's status.

## Samples

### Asking for a plan

```text
/ticket-plan 482
When an order has several invalid lines, only the first error shows and the
other lines lose what was typed. All errors should show and nothing typed is lost.
```

### The chat summary after each step

```text
**482: Return the whole order with every line error** · bugfix · v1 draft
Plan: .plans/482-return-whole-order-with-every-line-error.md · Branch: fix/482-return-whole-order-with-every-line-error

**Problem:** an order with several invalid lines shows only the first error, and the other lines lose their input.
**Cause:** Orders::Create returns on the first invalid line (app/services/orders/create.rb:33), before the lines are assigned.
**Options:** A Collect errors in the loop (rejected) · **B Assign, validate, then price (chosen)** · C Order form object (alternative)
**Approach:** B, because only it keeps the input (R2) and it matches Returns::Create; C stays a follow-up.
**Todos (5):** T1 Failing specs · T2 Split normalising from pricing · T3 Preload and validate all lines · T4 Price valid orders only · T5 Controller and form
**Risks:** Medium: order totals; pricing moves after validation, guarded by the existing totals specs.
**Open:** 1 question · 0 '>>' comments (Q1: deleted product: line error or drop the line?)
```

### Approach options in the plan

```markdown
## Approach options

**Decision:** B · Assign, validate, then price: the only option that meets R1-R4 in the shape the codebase already uses (`Returns::Create`) (chosen by agents, v1)

| | A · Collect errors in the loop | B · Assign, validate, then price | C · Order form object |
|---|---|---|---|
| Meets R1-R4 | Partly: input still lost (R2) | Yes | Yes |
| Fits the house rules | OK | Good: like `Returns::Create` | Poor: no form objects in the app yet |
| Size | S | M | L |
| Regression risk | Low | Medium: totals | Medium: controller, views, params |

### B · Assign, validate, then price
- **Source:** codebase (structural), backed by external practice
- **Design and logic:** normalise → assign → validate every line → return the whole order on errors → price → total → save
- **For:** `Returns::Create` (`app/services/returns/create.rb:10-30`) already has this shape
- **Against:** pricing moves, so totals could shift (covered by the existing totals specs)
- **External reference:** [Replacing Throwing Exceptions with Notification in Validations](https://martinfowler.com/articles/replaceThrowWithNotification.html): collect every error before acting
- **Size:** M
- **Verdict:** Chosen
```

The full example plan is in [references/plan-format.md](references/plan-format.md#example).

### Refining it

```text
/ticket-plan refine 482
Reuse Orders::LineValidator instead of a new validation. Deleted products should be dropped, not errors.
```

Or in the file:

```markdown
**Decision:** B · Assign, validate, then price: ... (chosen by agents, v1)
>> choose C, we're adding an admin order form next sprint
>> challenge B: moving pricing will change rounding on discounts
```

The reply starts with **What changed**: what was applied, what was rejected and why, and what is still open.

### Approving it

```text
/ticket-plan approve 482
```

```text
OK    every section present, todos well formed, nothing to fix
STAMPED .plans/482-return-whole-order-with-every-line-error.md  v3 approved
COPIED  Summary + ticket description copied to the clipboard (pbcopy)
```

Part 3, the summary, which is the intro (Part 2, the ticket description, follows it in the clipboard):

```markdown
**Goal:** every invalid line on an order shows its own error, and nothing the customer typed is lost.
**Problem:** An order with several invalid lines shows only the first error, and the other lines lose their input.
**Cause:** `Orders::Create` returns on the first invalid line, before the submitted lines are assigned to the order.
**Approach:** Normalise → assign → validate every line → return the whole order on errors → price → total → save, the same shape as `Returns::Create`.
**Alternatives:** collecting errors in the loop (still loses input); a form object (a new concept for one form; kept as a follow-up)

**Changes**
- Validate every line before pricing, and keep all submitted values on errors
- Load products once instead of once per line
- Specs for multi-error orders and deleted products

**Risk:** Medium (order totals); the existing totals specs must pass unchanged
**QA focus:** two invalid lines; a deleted product; a valid order's total unchanged
**Branch:** `fix/482-return-whole-order-with-every-line-error` · Plan v3 (approved)
```

### The project scan

```text
$ python3 scripts/scan.py
PROJECT  shop  (1840 files)
BRANCH   fix/482-order-errors  (default: main)  ticket in branch: 482
HOST     gitlab  https://gitlab.example.com/shop/app  (glab installed: can read tickets)
LANGS    Ruby 612, Ruby (ERB) 204, TypeScript 96
STACK    Ruby on Rails, Sidekiq
TESTS    RSpec
         511 test files in spec/; named *_spec.rb
MIGRATE  db/migrate

READ FIRST (house rules for structure, naming, tests and workflow)
  [ai]   CLAUDE.md (147 lines): Project Overview | Services | Testing | Code Quality
  [ai]   .cursor/rules/services.mdc (40 lines)
  [doc]  CONTRIBUTING.md (88 lines)
  [adr]  12 decision records, latest: docs/adr/0012-result-objects.md
  [lint] RuboCop (.rubocop.yml), EditorConfig (.editorconfig)

BRANCHES <type>/<ticket>-<slug>   from 140 branches; prefixes: fix (52), feat (41), chore (30)
COMMITS  Conventional Commits 91%; types fix, feat, chore, refactor; median 46 chars
```

## How it works

1. **`scan.py`** reads the project and writes `.plans/.context/project.json`:
   - the stack, tests, migrations and layout;
   - the house rules to read: AI guides, dev docs, ADRs, linters, CI and templates;
   - the branch pattern, the commit style and the existing plans.
2. **Claude reads the house rules and the requirements**, decides the ticket type, and explores the code: the entry point, the flow, the root cause, the callers, the tests and the closest similar feature.
3. **Agents compare the approaches.**
   - One Explore agent per option looks for evidence for and against it in the code.
   - A reference scout looks for external docs and patterns, using generic queries only: never your code, ticket text or names.
   - A challenge round runs when the options are close.
   - Claude verifies the cited code, scores the options and decides.
4. **`plan.py new`** creates the plan file with its front matter and a branch name. Claude writes the plan. **`plan.py check`** then verifies it: every section present, todos well formed, a valid decision, and no placeholders, local paths or secrets.
5. **Refine:** `plan.py feedback` lists the `>>` comments and open questions. Claude verifies each one against the code and updates the plan. `plan.py stamp` bumps the version and logs the change.
6. **Review and approve:** `plan.py review` writes the review page for the plan's version. `plan.py approve` runs the approval check, marks the plan approved, copies Part 3 + Part 2, and writes the page again, pre-approved.
7. **Implement:** `plan.py start`, `tick`, `halt`, `note` and `finish` keep the plan's Implementation log as Claude edits the code. `report.py` collects the diff since the base (through a temporary index, so your staging is untouched), validates Claude's report data against the plan and the diff, writes the HTML and opens it.

The workflow Claude follows is in [SKILL.md](SKILL.md). Comparing approaches is described in [references/approach-options.md](references/approach-options.md), and type-specific planning in [references/plan-types.md](references/plan-types.md).

## Code layout

```text
SKILL.md                          the workflow Claude follows (plan, refine, approve)
references/
  plan-format.md                  the three parts, sections, rules and a full example
  plan-types.md                   how to plan a bugfix, refactor, feature, task or cleanup
  implement.md                    implementing: scope guard, halts, verification, review, report
  report-schema.md                the implementation report data Claude writes
  plan-review.md                  the plan review page: what it builds, and how refine reads it
  approach-options.md             comparing approaches: agent prompts, scoring, references, refine
scripts/
  scan.py · plan.py · report.py   entry points (thin: they call plankit/cli)
  plankit/
    core/                         foundations: PlanError, Git, JsonFile, Clipboard
    scan/                         reading a project
      catalog/                      data only: languages, manifests, guides, tooling, git naming, hosts
      project/                      FileIndex, ProjectLayout, StackDetector
      rules/                        GuideFinder, ToolingFinder
      conventions/                  BranchConvention, CommitConvention, Platform
      project_scanner.py            ProjectScanner: runs them all
      scan_digest.py                ScanDigest: the text Claude reads
    plan/                         one plan file
      schema/                       data only: vocabulary, parts and sections, guides, Markdown patterns, testing, safety, limits
      naming/                       TicketId, Slug, BranchName, BranchResolver, TestPath
      document/                     PlanDocument and its parts: FrontMatter, SectionReader, Feedback,
                                    ApproachOptions, TodoList, RequirementList, ImplementationLog,
                                    RevisionLog, PartWords; PlanTemplate
      checks/                       PlanChecker running one check per concern: front matter, sections,
                                    todos, tests, options, depth (Part 1), ticket (Part 2), summary
                                    (Part 3), content, feedback
      storage/                      PlanStore, GitExclude, paths
      lifecycle/                    PlanStamper, PlanRenamer, ImplementationRun
    report/                       the implementation report
      catalog/                      data only: diff settings and format, languages, the template, the report's vocabulary
      diff/                         DiffCollector (temp index: your real index is untouched), DiffParser, ChangeBlocks
      data/                         ReportValidator, ValidationResult, AnchorIndex, Coverage, TestChanges
      output/                       ReportPaths, HtmlBuilder, ChatSummary, Browser
      implementation_report.py      ImplementationReport: puts them together
    review/                       the plan review page: PlanOutline (parts and sections), PlanReview
    cli/
      scan_app.py · report_app.py   scan.py · report.py (help text in usage.py)
      plan/                         plan.py: PlanContext, PlanArguments, registry, SummaryPrinter, ReviewPublisher
        commands/read/              find, feedback, options, check, summary, list, ticket, review
        commands/write/             new, stamp, rename, approve
        commands/implement/         start, tick, halt, note, finish, progress, suggestions
templates/implementation-report.html   the report page (self-contained; data embedded at build time)
templates/plan-review.html             the plan review page (self-contained, the same way)
docs/                             the GitHub Pages site
```

**Conventions:**
- One class per file, named after the file.
- Data (file lists, patterns, thresholds, labels, help text) lives in `catalog/`, `schema/` and the `usage.py` / `paths.py` / `words.py` / `patterns.py` modules, not in the logic.
- To support a new linter, manifest or AI guide, edit `scan/catalog/` only.
- To add a check, add a class in `plan/checks/` and list it in `plan_checker.py`.
- To add a subcommand, add a class in `cli/plan/commands/` and register it in `registry.py`.

## Related

- [`/branch-pr`](https://github.com/rewin0087/claude-code-branch-pr): the PR/MR description for your branch, after the plan is built.
- [`/branch-review`](https://github.com/rewin0087/claude-code-review): AI code review of your branch.
- [`/branch-qa`](https://github.com/rewin0087/claude-code-branch-qa): headless E2E and functional QA of your branch against its ticket.
- [`/investigate`](https://rewin0087.github.io/claude-code-investigate/): trace a flow and reproduce bugs.

## Contributing

Issues and pull requests are welcome. If `/ticket-plan` saved you time, a ⭐ on GitHub helps other developers find it.

See [CHANGELOG.md](CHANGELOG.md) for release notes.

## License

MIT
