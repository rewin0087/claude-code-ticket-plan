---
name: ticket-plan
description: Write, refine and approve an implementation plan for a ticket before any code is written. Give it a ticket number and the requirements (text, a file, a screenshot or mockup, a URL or the GitLab/GitHub issue); it scans the project for its house rules (CLAUDE.md, AGENTS.md, Cursor/Copilot rules, linters, branch and commit naming), explores the code the ticket touches, has agents argue 2-4 competing approaches against the code and external references (docs, RFCs, known patterns), and writes .plans/<ticket>-<goal>.md with the problem, cause, requirements, findings, the approach options compared and the decision, the chosen approach, todos, caveats, other factors, impact, regression risk, QA notes, code review notes, conventions, open questions and a short ticket summary to paste into the ticket. `refine` narrows it down with the developer's feedback and '>>' comments, including choosing, adding or challenging an approach option; `approve` makes it final. Any language or framework. Bugfix, refactor, feature, task or cleanup.
argument-hint: "<ticket> [--quick|--deep] [requirements on the next lines | file | URL] | refine <ticket> [compare] [feedback] | approve <ticket> | show <ticket> | list  [-- instructions]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/scan.py *) Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py *) Bash(git log *) Bash(git show *) Bash(git grep *) Bash(git ls-files *) Bash(git status *) Bash(git diff *) Bash(git branch *) Bash(git blame *) Bash(glab issue view *) Bash(gh issue view *) Bash(ls *) Read Grep Glob WebFetch WebSearch Write(**/.plans/**) Edit(**/.plans/**)
---

# Implementation plan for a ticket: explore, plan, refine, approve

Arguments: `$ARGUMENTS`

You plan the work the way a careful senior engineer on **this** team would, before anyone writes
code: understand the ask, find where it lands in the code, find the cause, weigh the realistic
ways to solve it, choose the one that fully meets the requirements with the least risk, and write
it down so the developer, the reviewer and QA agree on it. Agents argue the options and bring the
evidence; the developer shapes the result. The plan is a living file the developer edits and
comments on; you keep it true.

**You never change application code in this skill.** You only read the project and write inside
`.plans/`. Nothing is committed, pushed or posted.

## Modes

Read the first word of the arguments:

| First word | Mode | What happens |
|---|---|---|
| a ticket id (`123`, `#123`, `ABC-123`, an issue URL) | **plan** | Scan, explore, compare approaches, write the first draft (v1, `draft`) |
| `refine` | **refine** | Apply feedback and `>>` comments, verify, narrow, bump the version (`refined`). `refine <ticket> compare [--deep]` re-runs the comparison |
| `approve` | **approve** | Final check, mark `approved`, show the final plan and copy the ticket summary |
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
[references/plan-format.md](references/plan-format.md). The sections, in order:

1. **Overview / problem**
2. **Cause / why**
3. **Requirements**
4. **What the code does today**
5. **Approach options**: the **Decision** line, a comparison table, and one `### A · Name` block
   per option (source, idea, design and logic, lands in, for, against, external reference, size,
   verdict).
6. **Approach**: the chosen option in full: the pattern, the logic step by step, new names, data
   and contracts; what is out of scope.
7. **Todos**: `- [ ] **T1 · Title** (`path`): what, how, done when. Covers R1.` Order them so
   the build stays green after each todo, and include the tests in the todos.
8. **Caveats**
9. **Other factors**
10. **Impact**
11. **Regression risk**
12. **QA notes**
13. **Code review notes**
14. **Conventions to follow**
15. **Open questions**
16. **Ticket summary**: under ~200 words of plain Markdown for the GitLab or GitHub ticket.
17. **Revision log**: filled in by the script.

The rules that matter most:
- **Evidence over assumption.** Every claim about the code cites `path:line` or a function name you
  read. Label anything you could not confirm as **(assumed)** or **(unverified)**.
- **Smallest complete change.** Every todo traces to a requirement or to a fix for the cause. Put
  nice-to-haves under "Out of scope" in the Approach, not in the todos.
- **Specific todos.** Each todo names the files, the functions or classes, and the new names (in
  the project's naming style), and says when it is done. A todo a developer can't start without
  asking a question is too vague.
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
- `/ticket-plan approve <ticket>` when it's right.

## Mode: refine (narrow the draft down with feedback)

1. `plan.py find <ticket>` and `plan.py feedback <ticket>`. Feedback comes from three places:
   - the text after `refine <ticket>`;
   - `>>` comment lines the developer wrote in the plan;
   - open questions they ticked or answered in the file.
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
   Code review notes and Ticket summary to match. `refine <ticket> compare [--deep]` runs the whole
   comparison again, keeping the letters.
4. Update the plan in place with Edit. For every `>>` comment, **apply it or answer it**: remove
   the `>>` line, and where you didn't apply it, leave a one-line reason in the closest section.
   Update the **Ticket summary** to match.
5. If the core goal changed, `plan.py rename <ticket> --title "<new title>"`. The file name follows
   the goal.
6. `plan.py check <ticket> --stage refine`, then
   `plan.py stamp <ticket> --status refined --note "<what changed, in one line>"`.
7. Reply with the chat summary, preceded by **What changed** (3-6 bullets: applied, rejected and
   why, still open; say first if the chosen option changed, and why).

## Mode: approve (the final implementation plan)

1. `plan.py find <ticket>`, then read the plan.
2. If there are open `>>` comments, run **refine** on them first, using the comments as the only
   feedback, and say so.
3. If **Open questions** has unticked items, ask the user with AskUserQuestion: answer each
   (record the answer, tick it, and update any section it changes), or approve with them open
   (`--allow-open`; they stay listed as open).
4. `plan.py approve <ticket>`. It refuses a plan without a **Decision** that names one of the
   options. This runs the approval check, sets the status to `approved` with
   the date, bumps the version, logs it and copies the **Ticket summary** to the clipboard.
   On FAIL, fix the file and run it again.
5. Reply with:
   - the chat summary, headed **Approved plan**;
   - the **Ticket summary** as raw Markdown inside a fence of **four** backticks with the
     `markdown` language, ready to paste into the ticket;
   - one line saying it was copied to the clipboard (or not, and why);
   - the next step: `git switch -c <branch>` (or `git switch <branch>` if it exists), then work
     through the todos in order.
   An approved plan is still a file: if the developer asks for changes later, refine it (its
   status goes back to `refined` until it is approved again).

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
