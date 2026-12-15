---
name: ticket-plan
description: Write, refine and approve an implementation plan for a ticket before any code is written. Give it a ticket number and the requirements (text, a file, a screenshot or mockup, a URL or the GitLab/GitHub issue); it scans the project for its house rules (CLAUDE.md, AGENTS.md, Cursor/Copilot rules, linters, branch and commit naming), explores the code the ticket touches, has agents argue 2-4 competing approaches against the code and external references (docs, RFCs, known patterns), and writes .plans/<ticket>-<goal>.md with the problem, cause, requirements, findings, the approach options compared and the decision, the chosen approach, todos, caveats, other factors, impact, regression risk, QA notes, code review notes, conventions, open questions, in three parts: Part 1, the full implementation plan Claude implements from (complete and concisely worded: overview, reasoning, approach comparison, the chosen approach in full, code snippets, schema, API contracts, diagrams and the evidence behind every claim); Part 2, the ticket description: a concise implementation plan derived from Part 1; Part 3, the summary: a shorter version of Part 2. Parts 2 and 3 stand alone, with no plan ids or pointers to other parts. `refine` narrows it down with the developer's feedback and '>>' comments, including choosing, adding or challenging an approach option; `report` opens the whole plan as an HTML page to comment on and approve; `approve` makes it final and reopens that page pre-approved, to keep, comment on or withdraw before implementing. `implement` then builds it todo by todo, halting to ask when the plan and the code disagree, and opens an HTML report: what was done, requirement coverage in percent, the diff with highlighted change blocks and line comments, history, before/after behaviour, risks and suggestions to feed back into the plan. `regenerate` rebuilds that report after the code changed (review fixes, manual edits, more iterations) as a new revision beside the old one, with what changed since the last report. Any language or framework. Bugfix, refactor, feature, task or cleanup.
argument-hint: "<ticket> [--quick|--deep] [requirements on the next lines | file | URL] | refine <ticket> [compare] [--approve] [feedback] | report <ticket> | approve <ticket> | implement <ticket> [--commit] [--quick] | regenerate <ticket> | show <ticket> | list  [-- instructions]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/scan.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/report.py *) Bash(git rev-parse *) Bash(git log *) Bash(git show *) Bash(git grep *) Bash(git ls-files *) Bash(git status *) Bash(git diff *) Bash(git branch *) Bash(git blame *) Bash(glab issue view *) Bash(gh issue view *) Bash(ls *) Read Grep Glob WebFetch WebSearch Write(**/.plans/**) Edit(**/.plans/**)
---

# Implementation plan for a ticket: explore, plan, refine, approve

Arguments: `$ARGUMENTS`

You plan the work the way a careful senior engineer on **this** team would, before anyone writes
code: understand the ask, find where it lands in the code, find the cause, weigh the realistic
ways to solve it, choose the one that fully meets the requirements with the least risk, and write
it down so the developer, the reviewer and QA agree on it. Agents argue the options and bring the
evidence; the developer shapes the result. The plan is a living file the developer edits and
comments on; you keep it true.

**Only `implement` changes application code**, and only what the approved plan's todos say. Every
other mode only reads the project and writes inside `.plans/`. Nothing is pushed or posted, and
nothing is committed unless the developer passes `--commit` to implement.

## Modes

Read the first word of the arguments:

| First word | Mode | What happens |
|---|---|---|
| a ticket id (`123`, `#123`, `ABC-123`, an issue URL) | **plan** | Scan, explore, compare approaches, write the first draft (v1, `draft`) |
| `refine` | **refine** | Apply feedback and `>>` comments, verify, narrow, bump the version (`refined`). `refine <ticket> compare [--deep]` re-runs the comparison |
| `report` | **report** | Write and open the plan review page: the whole plan in the browser, to comment on, choose an option, and approve or request changes |
| `approve` | **approve** | Final check, mark `approved`, copy Part 3 + Part 2 (the ticket body), and open the review page pre-approved |
| `implement` | **implement** | Build the approved plan todo by todo, halt and ask on blockers, verify, then write and open the HTML report |
| `regenerate` (or `regen`) | **regenerate** | The code changed after the report: re-verify, update the report data, and write the next revision of the report, with what changed since the last one. Never changes application code |
| `show` | show | `plan.py find` + `plan.py options`: status, options and decision: no changes |
| `list` | list | `plan.py list`: every plan, newest first |

- **No ticket id given:** run `python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py ticket`. It reads the
  ticket from the current branch name (`fix/112-...` gives `112`). If that finds nothing, ask the
  user for the ticket number with AskUserQuestion. Never invent one.
- **A plan already exists** for the ticket in plan mode: say so and switch to **refine**, treating
  the new text as feedback, unless the user says to start over (then pass `--force` to `new`).
- `--quick` / `--deep` (plan mode, or `refine <ticket> compare`) set how hard the approaches are
  compared: see step 5.
- Everything after ` -- ` is extra instructions (focus, tone, things to leave out).
- Run the scripts from the project, or pass `--repo <dir>` to both. If the current folder is not
  the project, look one level down for a repo (`ls -d */.git`) and use the only one, or ask.

## Mode: plan (explore and write the first draft)

### 1. Scan the project

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/scan.py
```

It prints a digest and saves `.plans/.context/project.json` (kept out of git). It covers:
- the languages, frameworks and test tools;
- where the tests live and how they are named, and the migration folders;
- the **house rules** to read: AI assistant guides (`CLAUDE.md`, `AGENTS.md`, Cursor, Copilot,
  Windsurf and Cline rules, nested `CLAUDE.md`), contributing and architecture docs, ADRs,
  linters and formatters, CI, and issue and MR templates;
- the team's **branch naming pattern** (learned from existing branches) and **commit style**;
- the plans already in `.plans/`.

### 2. Learn the house rules

Read every `[ai]` guide in the digest (they are written for exactly this), plus the
`CONTRIBUTING`/architecture docs and any ADR whose title touches the ticket's area. Skim the
linter configs only for naming rules. Note what applies to this ticket: where each kind of code
lives, naming, patterns to use or avoid, testing rules, the workflow (branch, commit, MR). These
rules go in the plan's **Conventions to follow** section. **Do not restate** generic rules that the
ticket doesn't touch. Where the docs say nothing, the convention is whatever the **closest similar
existing code** does: find it in step 4 and follow it.

### 3. Read the requirements

From any of:
- the text after the ticket id, on the same line or the lines below (a description, acceptance
  criteria, steps to reproduce, a todo list);
- a file (`.md`, `.txt`, `.pdf`, `.docx`) or an **image** (screenshot, mockup, diagram, error):
  read it with Read and describe what it shows that matters;
- a URL: WebFetch it. If it needs a login and fails, say so in one line and continue;
- the issue itself, when the repo is on GitLab or GitHub, the digest says the CLI is installed,
  and the user gave no other text: `glab issue view <n> --comments` / `gh issue view <n> --comments`.
  If it fails, continue with what you have.

Then decide the **type**: `bugfix` (wrong behaviour), `refactor` (same behaviour, better shape),
`feature` (new capability), `task` (a change in config, dependencies or copy, or a small
addition), or `cleanup` (removing dead or duplicated code, flags or deprecations). Write each
requirement as a testable criterion (R1, R2...). If something is ambiguous, keep going with a
stated assumption and add it to **Open questions** with the default you took. Ask the user only
when the ambiguity changes which code you would explore.

### 4. Explore the code

Find where the ticket lands, any language or framework, and **read** the code: don't guess from
file names.

1. **Entry points:** the route, controller, handler, CLI command, job, consumer, component or
   API field that the behaviour starts from. Search for user-visible words from the ticket (labels,
   error messages, URL paths) and for domain nouns.
2. **Follow the flow** from that entry point through services, models, queries and views to the
   output, and note each hop as `path:line`. For a bug, find the exact line where the behaviour
   goes wrong and **why**, and check `git log -L` or `git blame` on it when the history explains
   the intent.
3. **Callers and blast radius:** `git grep` the functions, classes, columns and keys you would
   change. Every caller is an impact or a regression risk.
4. **Tests:** the specs or tests that cover this flow today, and the gaps.
5. **The closest similar feature:** how the codebase already solves a similar problem, so the
   plan reuses its helpers, structure and naming instead of inventing new ones.
6. Data and config: schema and migrations, env vars, feature flags, permissions, background jobs,
   caches, i18n strings, and API contracts that the change touches.

For a large codebase, explore in parallel: start up to 3 Explore subagents, each with one
question ("where is X computed and who calls it", "which tests cover Y") and the paths the scan
suggests. Read the key files yourself afterwards. Stop exploring once you can name every file the
todos touch and the reason for each change.

Follow the type-specific guidance in [references/plan-types.md](references/plan-types.md).

### 5. Weigh the approach options

Before settling on a design, compare the realistic ways to do it. Follow
[references/approach-options.md](references/approach-options.md): it has the agent prompts, the
scoring and the format.

1. **Depth:** `--quick` (no agents; 1-2 options from your own exploration; the default for `task`
   and small `cleanup` tickets), standard (the default for `bugfix`, `refactor` and `feature`), or
   `--deep` (asked for, or a risky change: schema, public API, money, auth, many callers).
2. **Formulate 2-4 genuinely different options**, lettered A, B, C...: a conservative one (extend
   what exists), a structural one (a pattern, a new object, a moved responsibility), the one the
   framework docs or a known pattern recommend if it differs, and any the ticket or developer
   proposed. No straw men.
3. **Send the agents in one message:** one Explore agent per option, to find evidence for **and**
   against it in the code, plus one **reference scout** (an Explore agent with WebSearch and
   WebFetch) to find external references for each option: the framework's docs for the version in
   use, RFCs, advisories, known pattern catalogues. The scout may bring back a standard approach
   none of the options covers: add it as an option. **Search queries stay generic:** language,
   framework, version and pattern names only, never code, ticket text, or company, customer or
   repository names. Cite only pages that were actually opened.
4. **Challenge round** when two options are both viable or the agents contradict each other (always
   in `--deep`): a fresh agent per surviving option checks the strongest objections the others raised.
5. **Judge it yourself:** read the lines the agents cite for the leading options, score every option
   (requirements, fit with the house rules, size, regression risk, testability, performance and
   security, reversibility, what backs it), and decide. The house rules beat an external reference
   unless they cause the problem. On a tie, take the conservative option and name the other as a
   follow-up.

The comparison goes into **Approach options**; the chosen option, in full, into **Approach**.

### 6. Write the plan

Pick a short title for the **core goal of the change** (what will be true afterwards, not the
ticket's wording): "Return the whole order with every line error". Then create the file:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py new <ticket> --title "<title>" --type <type>
```

It creates `.plans/<ticket>-<slug>.md` with the front matter filled in, including a branch name
that follows the team's convention, or the existing branch if one already carries the ticket. It
also adds every section heading with a `<!-- plan: ... -->` guide. Read it, then write the whole
file with Write, keeping the front matter. The format, rules and a full example are in
[references/plan-format.md](references/plan-format.md). The plan has **three parts**, each under its
own `# Part N · ...` heading:

**Part 1 · Implementation plan**: the complete plan. `implement` works from it, so it must hold
up without you: a clear overview, the reasoning, the full comparison, code snippets and proof.
Part 1 is never summarised: tight wording, complete content (see **Concise wording, complete
detail** below).
1. **Overview / problem**: who is affected and what they see, how the flow works today, what
   changes, and how the pieces fit, in a few short paragraphs or bullets.
2. **Cause / why**
3. **Requirements**
4. **What the code does today**
5. **Evidence**: the proof, numbered E1, E2.... Each item is a short code excerpt copied from the
   code at `path:line`, the commit that explains it (`git log -L`), the tests that pin today's
   behaviour, or an external reference. Other sections cite it: "returns early (E1)".
6. **Approach options**: the **Decision** line, a comparison table, and one `### A · Name` block
   per option (source, idea, design and logic, lands in, for, against, external reference, size,
   verdict).
7. **Approach**: the chosen option **in full**, the section `implement` leans on most. Never cut it
   down to a summary:
   - **Pattern and fit:** the pattern, which existing code it follows or reuses (`path:line`), and
     why it fits this codebase.
   - **How it works, step by step:** the flow from trigger to result (request → controller →
     service → job → storage, or the UI flow), each step naming its class, method and file, with a
     **code outline** of the key parts.
   - **Components:** each new or changed class, module, endpoint or component: its responsibility,
     public interface (signatures), inputs and outputs.
   - **Data and contracts:** DB schema and migrations, API request and response shapes with
     examples and errors, events or job payloads, where each value comes from.
   - **Diagram** when more than two pieces interact (a small Mermaid or text sequence or data-flow
     diagram).
   - **Errors, edge cases and limits:** failures, retries, timeouts, batching, permissions,
     performance.
   - **Out of scope:** what this deliberately doesn't do.
8. **Todos**: `- [ ] **T1 · Title** (`path`): what, how, done when. Tests: `path` (new|update):
   what it checks. Covers R1.` Non-trivial todos carry a **code sketch** indented under them:
   today (cite the evidence), then the shape after. Order them so the build stays green after each.
9. **Caveats** · 10. **Other factors** · 11. **Impact** · 12. **Regression risk** · 13. **QA notes**
   · 14. **Code review notes** · 15. **Conventions to follow** · 16. **Open questions**

**Part 2 · Ticket description**: a concise implementation plan derived from Part 1, for the
ticket body, about 300-700 words. Short, plain and accurate to Part 1, with every important detail
someone needs to build or review it: **Goal**, **Context** (the problem and its cause), **Approach**
(the decision only), **Implementation steps** (numbered, each with its files and tests, grouped by
backend/frontend or prerequisite when that helps), **Contract** (endpoints, payloads or data shapes,
only when the change has one), **Acceptance criteria**, **Risks**, **QA**, **Out of scope** and
**Open questions** (each a question with the recommended answer and why). Use `###` headings; no
tables.

**Part 3 · Summary**: the shorter version of Part 2, under ~200 words: the goal, problem and cause,
approach, the complete list of changes, out of scope, risk, QA focus and branch.

**The parts are isolated.** Each is read on its own: Part 2 is pasted into the ticket, Part 3 is the
intro, and nobody has Part 1 open next to them. So:
- Derive in a chain: Part 1 → Part 2 → Part 3. Part 2 says nothing Part 1 doesn't; Part 3 says
  nothing Part 2 doesn't.
- Parts 2 and 3 never use the plan's ids (R1, T1, E1, Q1, option letters) or point at another part
  ("see Part 1", "as in step 3"). Say what the thing is instead: "keeps the typed values on error",
  not "meets R2".
- Parts 2 and 3 state the decision, not the debate: no rejected options, no evidence lists. That
  stays in Part 1.
- Whenever Part 1 changes, rewrite Part 2 from it, then Part 3 from Part 2. The checker warns when
  Part 2 or 3 refer to ids or other parts, or when Part 3 is not shorter than Part 2.

The rules that matter most:
- **Concise wording, complete detail.** The developer reads the plan, refines it and reads it
  again, so it must be quick to read, without losing anything the build needs.
  - **Wording:** bullets and short sentences, one fact per line, each thing said once, no filler
    ("it is worth noting", "in order to"). Exact names, paths, values and behaviour, never vague.
  - **Part 1 keeps every detail.** Approach, Approach options, Evidence and Todos (with their code
    sketches) are written in full, and DB schema, API contracts, diagrams, state machines and the
    core algorithm get the most room. Concise means cutting repetition and narrative, never
    content. If Part 1 reads like a summary, it's wrong.
  - **The short versions are Parts 2 and 3.** Narrative sections of Part 1 (overview, cause,
    caveats, other factors, impact, regression, review notes) stay tight.
  - **Refine rewrites in place; it never appends a story.** Fold each answer into the section it
    belongs to and replace what is no longer true. Never drop Part 1 detail that is still true while
    refining, and never shorten the Approach to make room. Explain what changed in the chat and in
    one Revision log line.
- **Evidence over assumption.** Every claim about the code cites `path:line` or a function name you
  read, and the ones the plan depends on are in **Evidence** with the actual code. Copy excerpts
  from the files; never retype them from memory. Label anything you could not confirm as
  **(assumed)** or **(unverified)**.
- **Code snippets show the change, not the whole implementation**: the key lines, signatures and
  calls, under ~15 lines each, in the project's language and style.
- **Smallest complete change.** Every todo traces to a requirement or to a fix for the cause. Put
  nice-to-haves under "Out of scope" in the Approach, not in the todos.
- **Specific todos.** Each todo names the files, the functions or classes, and the new names (in
  the project's naming style), and says when it is done. A todo a developer can't start without
  asking a question is too vague.
- **Every change has a test.** Each todo names the tests that prove it: `Tests: \`path\` (new|update):
  what it checks`. Put them where the project keeps its tests, and name them the way it does (the
  scan shows both). Cover the changed behaviour, its error paths, and the callers you listed under
  Impact. Only a todo with nothing testable (docs, a config value, a version bump) says
  `No test: <why>` instead. Every requirement must be covered by a tested todo. `check` warns about
  gaps, and `approve` refuses them.
- **The house rules win.** Name the convention a todo follows ("service object under
  `app/services`, like `RefundService`"). When a requirement conflicts with a house rule, raise it
  under Open questions.
- `None.` is a fine section body when there is truly nothing to say. Don't pad.
- **Never include** secrets, tokens, real customer data, internal hostnames from config, or
  absolute local paths. Refer to people by role.
- **References are evidence, not decoration.** Each external link says what it shows and which
  version it applies to, and supports a specific claim in an option.

### 7. Check and stamp it

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py check <ticket> --stage draft
python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py stamp <ticket> --status draft --no-bump --note "First draft: <one line>"
```

On **FAIL**, fix the file and check again. Fix warnings unless they are deliberate.

### 8. Reply in the chat

Use the **chat summary** format below, then say how to continue:
- `/ticket-plan refine <ticket>` with feedback on the next lines, or add `>> comment` lines anywhere
  in the plan file and run refine with no text. For the approach: `>> choose C`,
  `>> option: <your idea>`, `>> challenge B: <objection>`, or comments on the logic;
- `/ticket-plan report <ticket>` to read and comment on it in the browser;
- `/ticket-plan approve <ticket>` when it's right.

## Mode: report (review the plan in the browser)

1. `plan.py review <ticket>`. It writes `.plans/reports/<ticket>-plan-v<N>.html` for the current
   version and opens it. The plan itself is not changed.
2. Reply with the page path and one line on how it works: comment on any block, list item, table row
   or section (**+** in the gutter), choose an approach option, then **Approve** or **Request
   changes**, and paste the command the page builds. Mention any open questions and `>>` comments
   the script counted.

The page can't write to the plan; the command carries the review back. See
[references/plan-review.md](references/plan-review.md) for what it builds and how refine reads it.

## Mode: refine (narrow the draft down with feedback)

1. `plan.py find <ticket>` and `plan.py feedback <ticket>`. Feedback comes from three places:
   - the text after `refine <ticket>`;
   - `>>` comment lines the developer wrote in the plan;
   - open questions they ticked or answered in the file;
   - suggestions from an implementation report that they approved: ticked `- [x] S1` lines in the
     Implementation log, or listed under "Apply these suggestions" in a pasted refine command. Turn
     each into a todo and mark it `→ T6` (see [references/implement.md](references/implement.md#suggestions-back-into-the-plan-refine)).
   - a pasted command from the **plan review page** ("From the plan review page (vN, status):"). Each
     `>> [Section › quote] kind: text` line is a `>>` comment on the block the quote names;
     `>> choose C` and an `Overall:` line work as usual. Find each quoted block in the plan; if the
     plan has moved on since vN and a quote is gone, say so and apply the comment to the closest
     match. A `question` gets an answer (in the plan, and in the chat), a `note` is applied only if
     it's right. See [references/plan-review.md](references/plan-review.md).
   **Read the whole plan file first:** the developer may have edited it by hand, and their edits
   win. Never revert them.
2. Treat every piece of feedback as a claim to **verify, not a command to paste in**. Go back to the
   code for anything that changes the facts (a different cause, another caller, an existing
   helper). If the feedback is wrong, keep the plan as it is and say why in the chat, with
   evidence. If it changes the scope, update the Requirements and Approach first, then the rest.
3. Narrow the plan down: drop todos that no requirement needs, merge duplicates, make vague todos
   specific, and move confirmed assumptions out of Open questions. Re-check the impact and the
   regression risk against any new todos.
   **Approach feedback** (`>> choose C`, `>> option: ...`, `>> challenge B: ...`, comments on the
   pattern or the logic) follows the table in
   [references/approach-options.md](references/approach-options.md#in-refine-the-developer-shapes-the-approach):
   research a new option with an agent like the others, never drop the developer's option silently,
   and when the decision changes, rewrite the Approach, Todos, Impact, Regression risk, QA notes,
   Code review notes, Evidence and code sketches, then Part 2 and Part 3, to match. `refine <ticket> compare [--deep]` runs the whole
   comparison again, keeping the letters.
4. Update the plan in place with Edit. For every `>>` comment, **apply it or answer it**: remove
   the `>>` line, and where you didn't apply it, leave a one-line reason in the closest section.
   Update Part 1 first (with its Evidence and code sketches), then rewrite **Part 2 (Ticket
   description)** from Part 1 and **Part 3 (Summary)** from Part 2, so all three agree and each
   still stands alone (no ids, no pointers to other parts).
5. If the core goal changed, `plan.py rename <ticket> --title "<new title>"`. The file name follows
   the goal.
6. `plan.py check <ticket> --stage refine`, then
   `plan.py stamp <ticket> --status refined --note "<what changed, in one line>"`.
7. Reply with the chat summary, preceded by **What changed** (3-6 bullets: applied, rejected and
   why, still open; say first if the chosen option changed, and why).
8. **`--approve`** (the review page adds it when the developer approved with comments, or kept an
   approval while commenting): when every comment was applied or answered and the check passes,
   continue straight into **approve** mode. If you rejected a comment, or a question needs the
   developer's answer, stop after refine and ask instead. "Approval withdrawn" in the pasted text
   means the opposite: refine only, never approve.

An approved plan that's refined goes back to `refined`, so `implement` waits until it's approved
again.

## Mode: approve (the final implementation plan)

1. `plan.py find <ticket>`, then read the plan.
2. If there are open `>>` comments, run **refine** on them first, using the comments as the only
   feedback, and say so.
3. If **Open questions** has unticked items, ask the user with AskUserQuestion: answer each
   (record the answer, tick it, and update any section it changes), or approve with them open
   (`--allow-open`; they stay listed as open).
4. `plan.py approve <ticket>`. It refuses a plan without a **Decision** that names one of the
   options. This runs the approval check, sets the status to `approved` with
   the date, bumps the version, logs it and copies Part 3 then Part 2 (the whole ticket body) to
   the clipboard. `--part summary` or `--part ticket` copies just one. It also writes the review
   page for the approved version and opens it, pre-approved: the developer can keep the approval,
   comment to refine and approve again, or withdraw it. `--no-review` skips the page.
   On FAIL, fix the file and run it again.
5. Reply with:
   - the chat summary, headed **Approved plan**;
   - **Part 3 (Summary)** and then **Part 2 (Ticket description)**, each as raw Markdown inside its
     own fence of **four** backticks with the `markdown` language, ready to paste;
   - one line saying it was copied to the clipboard (or not, and why);
   - the review page path, and that it's still open to comments: paste its command to refine (and
     re-approve) or to withdraw the approval, before implementing;
   - the next step: `/ticket-plan implement <ticket>` to have it built and reported. Or do it by
     hand: `git switch -c <branch>` (or `git switch <branch>` if it exists), then work through the
     todos in order.
   An approved plan is still a file: if the developer asks for changes later, refine it (its
   status goes back to `refined` until it is approved again).

## Mode: implement (build the approved plan)

Follow [references/implement.md](references/implement.md) step by step. In short:

1. `plan.py start <ticket>`. It refuses a plan that isn't approved. Exit 4 (wrong branch) and exit 5
   (uncommitted changes) are the developer's call: ask with AskUserQuestion, and never stash or
   discard their work.
2. Read Part 1 of the plan (Parts 2 and 3 are summaries), its Conventions, and every file the open
   todos name. Check that its **Evidence** still matches the code; a mismatch is a halt.
3. For each open todo, in order:
   - make the smallest change that does what it says, in the house style;
   - stay in scope: only the files it names, plus minimal companions, which you log;
   - run its tests;
   - `plan.py tick <ticket> T3 --note "..."`.

   A different but equivalent way of doing it is a deviation, which you log. One commit per todo,
   only with `--commit`.
4. **Halt** when the plan is wrong about the code, a todo needs out-of-scope changes, a requirement
   is ambiguous, or tests fail outside the todo:
   - `plan.py halt <ticket> --todo T3 --reason "..."`;
   - then ask: refine the plan (then approve, then resume), adjust and continue, skip the todo, or
     stop.
5. Verify (tests, linters), review your own diff, and run one independent Explore review for holes
   and pitfalls (skip with `--quick`). Read the history of the changed blocks.
6. Write `.plans/.context/report-<ticket>.json` ([references/report-schema.md](references/report-schema.md)),
   then run `python3 ${CLAUDE_SKILL_DIR}/scripts/report.py <ticket>`. Fix the errors it lists. It
   writes `.plans/reports/<ticket>-run<N>.html`, opens it, and lists the suggestions in the plan.
7. `plan.py finish <ticket>`, or `--partial --note "..."` when todos are left.
8. Reply with the summary report.py printed, the report path, and how to apply suggestions: Apply or
   Skip in the report, then paste its **Copy refine command**; or tick them in the plan and run
   refine. Then approve and implement again.

## Mode: regenerate (the report again, after the code changed)

For when the implemented code moved on after the report: review fixes, manual edits, another
iteration. Follow [references/implement.md](references/implement.md#regenerating-the-report). In short:

1. `python3 ${CLAUDE_SKILL_DIR}/scripts/report.py <ticket> --changes`. It lists the files that are
   new, updated or reverted since the run's latest report, and writes nothing. ERROR (no report
   yet): say so and suggest `implement`. "NONE": say the code is the same and ask whether to
   regenerate anyway (for report text only).
2. Read those files' diffs (`git diff <base> -- <file>`) and the plan's Part 1. Don't change
   application code, and don't tick, halt or finish: this mode only reports.
3. Re-run the verification commands from the last report, plus the tests of the changed files.
4. Update `.plans/.context/report-<ticket>.json` (start from it; if it's gone, from the latest
   `.plans/reports/<ticket>-run<N>*.json`): requirement status and evidence, tests, behaviour,
   verification, comments on the new lines (old anchors that moved are warnings to fix), risks,
   and suggestions (keep ids; new ones take the next free `S<n>`). Write **`changes_since`**: what
   changed in the code since the last report, and why. Code that goes beyond the plan's todos is a
   deviation: add it to `deviations` with `todo: null`.
5. `python3 ${CLAUDE_SKILL_DIR}/scripts/report.py <ticket> --regenerate`. Fix the errors and
   warnings. It writes `.plans/reports/<ticket>-run<N>-r<K>.html` (earlier revisions are kept),
   opens it, and logs it in the plan.
6. Reply with the summary it printed (it starts with what changed since the last report) and the
   report path. If the changes go beyond the plan, suggest `refine` so the plan matches the code.

**Suggestions in refine:** `plan.py feedback` lists approved suggestions that aren't todos yet. Turn
each one into a todo (`From S1 (run N).`) and mark its line `→ T6`. `approve` refuses while any is
left.

## Chat summary (every mode)

Keep it short: the file is the full plan.

```text
**<ticket>: <title>** · <type> · v<version> <status>
Plan: .plans/<file>.md · Branch: <branch>

**Problem:** <one sentence>
**Cause:** <one sentence, with the key path:line>
**Options:** A <name> (rejected) · **B <name> (chosen)** · C <name> (alternative)
**Approach:** <one or two sentences: why B over the others>
**Todos (<n>):** T1 <title> · T2 <title> · ...
**Risks:** <the top caveat or regression risk, or "Low: ...">
**Open:** <n> questions · <n> '>>' comments (list the questions)
```

## Notes

- One plan per ticket. If the ticket really holds two independent changes, say so and suggest
  splitting it, but keep one file unless the user agrees.
- `.plans/.context/` is a scan cache and is ignored through `.git/info/exclude`. The plans
  themselves are the team's to commit or ignore: don't add them to `.gitignore` unless asked.
- Plans are Markdown with YAML-style front matter, so they render on GitLab and GitHub and can
  be reviewed in a merge request like any other file.
