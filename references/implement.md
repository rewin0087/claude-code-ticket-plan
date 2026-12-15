# Implementing an approved plan

`/ticket-plan implement <ticket>` turns an approved plan into code. The plan is the contract: you
change what the todos say, in the order they say, and nothing else. When reality disagrees with the
plan, you **stop and ask**; you don't improvise.

## The run

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/plan.py start <ticket>
```

- **Exit 0:** the run started or resumed. It prints the base commit and the todos still open.
- **Exit 4 (wrong branch):** ask the developer with AskUserQuestion.
  - Switch to the plan's branch: run the `git switch` in the HINT. **(Recommended)**
  - Implement on the current branch: pass `--any-branch`.
  - Stop.
- **Exit 5 (uncommitted changes before the first run):** ask the developer.
  - Commit or stash them yourself first, then re-run.
  - Include them: pass `--allow-dirty`. They'll appear in the report's diff.
  - Stop.

  Never stash, commit or discard their changes for them.
- **ERROR, the plan is not approved:** say so and stop. Implement only runs on approved plans.

The base commit is recorded once, on the first run. Every report diffs against it, so a report after
run 2 still shows the whole change.

## Before the first edit

1. Read the whole plan, the house rules it lists under **Conventions to follow**, and the files
   every open todo names.
2. Check that the plan's **Evidence** (E1, E2...) still holds: open each `path:line`, and compare
   the excerpt with the code. Check the function names and callers the todos rely on too. Line
   numbers drift, and that's fine. A missing function, a different flow or changed logic in an
   excerpt is a **halt**.
3. Implement from **Part 1** (the overview, approach, code sketches and todos). Parts 2 and 3 are
   summaries for people; don't work from them.
4. Find how to run the tests and linters here: the AI guides, `CONTRIBUTING`, the CI config,
   `package.json` scripts, the `Makefile`. Prefer the narrowest command that covers a todo (one test
   file) while you work, and the wider one at the end.

## Each todo, in order

1. **Re-read the code you're about to change.** Don't work from memory of the plan.
2. **Make the smallest change that does what the todo says**, in the house style:
   - Name things as the todo and the Conventions section say.
   - Follow the closest existing code the plan points to ("like `Returns::Create`").
   - No drive-by refactors, renames or reformatting of lines the todo doesn't need.
   - No new dependencies, migrations or config unless the todo names them.
3. **Scope guard.** Every file you touch must be named by the todo, or be a minimal companion it
   can't work without: an import, a locale string, a factory or fixture, a route, a type
   declaration. Log each companion as a note:
   `plan.py note <ticket> --kind decision --todo T3 --text "added the locale key in config/locales/de.yml"`.
   Anything bigger is out of scope: **halt**.
4. **Test it.** Write or update the tests the todo names, in the same step as the code: never tick
   a todo whose tests aren't written. Then run them, plus the existing tests of the files you
   changed. Fix failures that are inside the todo's scope. A failure outside the scope, or one you
   can't explain, is a **halt**. If you find the plan named the wrong test, or a changed caller has
   no test, write the test and log it as a deviation.
5. **Tick it:** `plan.py tick <ticket> T3 --note "<what you did, in one line>"`.
6. **Commits:** only if the developer passed `--commit`. Then make one commit per todo, in the team's
   commit style from the scan (for example `fix(orders): validate every line before pricing`).
   Otherwise leave the changes uncommitted.

If you did a todo differently from how the plan described it but it still meets the goal (the
helper already existed; a simpler shape was enough), log it as a deviation:
`plan.py note <ticket> --kind deviation --todo T3 --text "<what and why>"`.
Deviations go in the report.

## When to halt

Stop and ask; don't guess. Halt when:
- the plan is **wrong about the code**: a file, function or caller isn't there, or the flow is
  different;
- a todo **needs a change outside its scope**: another module, a schema or API change, a new
  dependency, something destructive (dropping data, deleting files the plan doesn't name);
- a requirement is **ambiguous** in a way that changes the code, and the plan's Open questions
  don't settle it;
- **tests fail** for a reason outside the todo, or you can't make them pass within it;
- the change would **break a house rule** or a contract (API, events, a public interface) the plan
  didn't mention;
- you'd have to **contradict an earlier todo** or the chosen approach.

To halt:

1. `plan.py halt <ticket> --todo T3 --reason "<the blocker, with path:line>"`.
2. Ask the developer with AskUserQuestion. State the blocker and the evidence in the question.
   - **Refine the plan** (recommended when the plan is wrong). Run refine mode with the blocker as
     the feedback. The plan goes back to `refined`. Ask whether to approve it now. Once it's
     approved, run `plan.py start` again; the run resumes with the updated todos.
   - **Adjust and continue.** The developer says how. Log it as a deviation and carry on.
   - **Skip this todo.** Leave it unticked; the report shows it as not done, with the reason.
   - **Stop here.** `plan.py finish <ticket> --partial --note "<why>"`. They can resume later with
     `/ticket-plan implement <ticket>`.

## After the last todo

1. **Verify:** run the wider test command and the linters on the changed files. Log each one:
   `plan.py note <ticket> --kind verify --text "<command>: <result>"`. Fix what's in scope; halt on
   the rest.
2. **Review your own diff:** `git diff <base>`, plus new files.
   - Every hunk traces to a todo. Remove debug output, commented-out code and stray edits.
   - **Every changed source file has a test change**: one named after it, or one a requirement
     cites. If it doesn't, write one, or record why not in the report's `untested`. report.py warns
     about the rest.
   - Walk the plan's **QA notes** and **Regression risk** against the code.
   - Look for the edge cases the change creates: empty, null, huge, concurrent, permission-denied,
     wrong type.
3. **Independent review** (skip with `--quick`): start one Explore agent. Give it the plan file
   path, the base commit and the changed files, and **not your conclusions**. Ask it for:
   - holes and missed edge cases;
   - pitfalls;
   - where the design departs from the house rules or the closest existing code;
   - anything that doesn't trace to a todo.

   Verify each point it raises before you use it.
4. **History:** for each changed block of existing code, check `git log -L <start>,<end>:<file>`
   or `git blame` at the base. You want why the code was the way it was, so the report can say how
   it was, why, and how it is now. Cite real commits only.
5. **Write the report data** to `.plans/.context/report-<ticket>.json`, following
   [report-schema.md](report-schema.md). Then build it:

   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/report.py <ticket>
   ```

   - **Exit 1:** it lists the errors. Fix the data and run it again.
   - **Warnings:** fix them, or say why not.
   - It writes `.plans/reports/<ticket>-run<N>.html`, opens it in the browser, logs it in the plan,
     and lists the suggestions under the run for the developer to tick.
6. **Finish:** `plan.py finish <ticket>`. With todos still open, use
   `plan.py finish <ticket> --partial --note "<why>"`.
7. **Reply** with the summary report.py printed, then:
   - the report path;
   - how to apply suggestions: choose Apply or Skip in the report and paste its **Copy refine
     command**, or tick them under the Implementation log in the plan and run
     `/ticket-plan refine <ticket>`. Then approve, then implement again.

## Regenerating the report

`/ticket-plan regenerate <ticket>` is for when the code changed after the report was written: review
fixes, manual edits, another iteration on the branch. It reports; it never changes application
code, and it doesn't tick, halt or finish.

1. **What changed:** `report.py <ticket> --changes` compares the working tree with the run's latest
   report (still against the plan's base commit) and lists each file as `NEW`, `UPDATED` or
   `REVERTED`, with how many of its changed lines are new. It writes nothing.
2. **Read the changes:** `git diff <base> -- <file>` for each listed file. Check them against the
   plan's todos and requirements, and the house rules.
3. **Verify again:** re-run the checks from the last report's `verification`, and the tests of the
   changed files. A check that used to pass and now fails is the headline of `changes_since`.
4. **Update the data** in `.plans/.context/report-<ticket>.json` (if it's gone, start from the
   latest `.plans/reports/<ticket>-run<N>*.json`). Change only what the new code changes:
   - `changes_since` (required here): what changed since the last report, and why;
   - requirements: status, percent, evidence and tests;
   - behaviour, design, edge cases, holes, pitfalls;
   - `comments`: move the ones whose lines moved (report.py warns), add ones for the new lines, drop
     the ones about code that's gone;
   - `suggestions`: keep the ids of the ones that still stand, drop the done ones, and give new ones
     the next free `S<n>`, so the decisions made in the browser still match;
   - code beyond the plan's todos: a `deviations` entry with `todo: null`.
5. **Build it:** `report.py <ticket> --regenerate`. It writes the next revision,
   `.plans/reports/<ticket>-run<N>-r<K>.html`, next to the earlier ones, and adds a
   **Since the last report** panel: what you wrote in `changes_since`, the files that are new,
   updated or reverted, coverage, todos, +/- and comments before → after, the requirements and
   checks that moved, and the suggestions added or dropped. In the diff, the lines that are new
   since the last report are marked, and **Updates only** (`u`) hides the unchanged files.
   The plan's Implementation log gets a `Report regenerated` line, and any new suggestions.
6. **Reply** with the summary it printed and the path. If the code now does more or less than the
   plan says, suggest `/ticket-plan refine <ticket>` so the plan matches it.

## Suggestions back into the plan (refine)

`plan.py feedback` lists approved suggestions (ticked `- [x] S1` lines, or the ones named in a pasted
refine command) that aren't todos yet. For each one:
- add a todo with the next free number, in the right place in the order, ending with
  `From S1 (run N).`;
- add or update a requirement if it changes behaviour;
- update Impact, Regression risk, QA notes and Evidence, then Part 2 and Part 3;
- mark the suggestion line applied: append `→ T6` (tick it too, if the developer approved it in
  the report).

Skipped suggestions stay listed, unticked; if the developer gave a reason, add it after the line.
`approve` refuses while an approved suggestion has no todo.
