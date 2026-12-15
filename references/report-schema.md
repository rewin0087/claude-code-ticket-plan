# Implementation report data

Write one JSON object to `.plans/.context/report-<ticket>.json`, then run
`python3 ${CLAUDE_SKILL_DIR}/scripts/report.py <ticket>`. The script adds the diff since the plan's
base commit, the plan's requirement texts and todo titles, and the coverage percent. It also checks
every id, line anchor and commit you cite.

Fields marked *markdown* accept:
- paragraphs, `inline code` and fenced code blocks;
- **bold** and *italic*;
- links, and `-` / `1.` lists.

```jsonc
{
  "headline": "One sentence: what the change does for the user.",            // required
  "overview": "markdown: what was done and how, 1-3 short paragraphs",        // required
  "status": "complete | partial | blocked",                                  // default complete
  "changes_since": "markdown: regenerate only. What changed in the code since the last report, and why",

  // required: EVERY requirement in the plan, exactly once
  "requirements": [
    {
      "id": "R1",
      "status": "done | partial | not_done | not_applicable",
      "percent": 60,                         // required for partial (1-99); done = 100, not_done = 0
      "reason": "markdown",                  // required unless done: what's missing and why
      "evidence": [ { "file": "app/x.rb", "line": 42, "note": "where it's satisfied" } ],
      "tests": ["spec/x_spec.rb:12"],        // required for done and partial: the tests that prove it
      "untested_reason": "markdown"          // only when there truly is no test for it, and why
    }
  ],

  // changed source files that deliberately have no test change (otherwise report.py warns about each)
  "untested": [ { "file": "app/x.rb", "reason": "markdown" } ],
  "tests_note": "markdown: optional, about the tests as a whole (what kind, what they cover)",

  // optional: the plan's todos are filled in from the plan; add notes, files, or a status that isn't done
  "todos": [
    { "id": "T3", "status": "done | partial | skipped | not_done", "note": "markdown (required unless done)", "files": ["app/x.rb"] }
  ],

  // business logic before -> after: what a user or caller sees, scenario by scenario
  "behaviour": [
    { "scenario": "Two lines with quantity 0", "before": "markdown", "after": "markdown", "rule": "optional business rule" }
  ],

  // how the code was, and why: from git log -L / blame at the base. Cite real commits only.
  "history": {
    "context": "markdown: why the old code was written that way, and whether this change keeps that intent",
    "timeline": [ { "sha": "a1b2c3d", "note": "what this commit did that matters here" } ]   // date and subject are filled in
  },

  "design": {
    "pattern": "Validate-then-act (Notification)",
    "fits_house_rules": true,
    "structure": "markdown: the shape of the change (objects, steps)",
    "assessment": "markdown: is it the right shape? what would you watch?",
    "notes": ["markdown"]
  },

  "verification": [ { "command": "bundle exec rspec spec/services/orders", "status": "pass | fail | warn | not_run", "result": "markdown" } ],
  "deviations":   [ { "todo": "T3", "what": "markdown", "why": "markdown" } ],
  "halts":        [ { "todo": "T5", "reason": "markdown", "resolution": "markdown" } ],

  "caveats":  ["markdown: true after merging and easy to miss"],
  "factors":  ["markdown: performance, security, i18n, ops, other teams"],
  "pitfalls": ["markdown: traps for whoever touches this next"],
  "holes":    ["markdown: what the implementation doesn't handle yet"],
  "edge_cases": [ { "case": "markdown", "handled": true, "note": "markdown" } ],

  // things to do next. The developer approves them in the report or the plan; refine turns them into todos.
  "suggestions": [
    {
      "id": "S1",                                    // S1, S2... unique
      "title": "Treat a non-numeric quantity as a line error",
      "priority": "recommended | optional",
      "kind": "fix | improvement | test | refactor | performance | security | docs",
      "effort": "low | medium | high",
      "file": "app/x.rb", "line": 23,                // optional anchor
      "description": "markdown",
      "code": "optional replacement code", "language": "optional highlight.js language",
      "why": "markdown: why it matters (which requirement, risk or hole)"
    }
  ],

  // comments pinned to lines of the diff
  "comments": [
    {
      "id": "c1",                                    // optional; c1, c2... by default
      "file": "app/x.rb",                            // must be a changed file
      "line": 23, "end_line": 25,                    // a line visible in the diff; null = about the whole file
      "side": "new",                                 // "new" (added or unchanged lines) or "old" (removed lines)
      "kind": "risk | recommendation | suggestion | note | praise",
      "title": "Short headline",
      "body": "markdown",
      "code": "optional code", "language": "optional",
      "suggestion": "S1",                            // optional: links the comment to a suggestion
      "requirements": ["R1"], "todo": "T3",          // optional
      "references": [ { "title": "...", "url": "https://...", "note": "what it supports" } ]
    }
  ]
}
```

## Rules the script enforces

**Errors** (nothing is written until they're fixed):
- a missing `headline`, `overview` or `requirements`;
- a plan requirement missing from the report, an unknown id, or the same id twice;
- a `partial` requirement without a `percent` from 1 to 99;
- a requirement that isn't `done` but has no `reason`;
- a `done` or `partial` requirement with no `tests` and no `untested_reason`;
- a todo that isn't `done` but has no `note`, or a todo id that's not in the plan;
- a suggestion id that isn't `S1`, `S2`..., or is used twice;
- a comment on a file that didn't change;
- a comment that links a suggestion that doesn't exist;
- a value outside the allowed list.

**Warnings** (fix them, or say why not):
- a comment on a line that isn't visible in the diff (it's shown at the top of the file instead);
- a todo marked done in the report but not ticked in the plan;
- a history commit that doesn't exist in the repo;
- a changed source file with no test change: no changed test file is named after it, no requirement
  cites a test for it, and `untested` doesn't explain it;
- with `--regenerate`: an empty `changes_since`, or the same one as the last report's.

## Writing it well

- **Coverage is honest.** `partial` with a percent and the reason is better than a generous `done`.
  The percent is how much of the requirement a tester would find working.
- **Behaviour before/after** is in the user's or caller's terms, not the code's. One row per scenario
  that changed, including the error paths.
- **Comments sit on the changed lines** they're about. Use them for the specifics:
  - `risk`: this can break;
  - `recommendation`: should change;
  - `suggestion`: could be better;
  - `note`: context for the reviewer;
  - `praise`: a good call worth keeping.
- **Suggestions are actionable and scoped**: each one could become one todo. Link the comment that
  explains it.
- **Holes and pitfalls** come from the self-review and the independent review agent, after you've
  verified them against the code.
- Never include secrets, real customer data or local absolute paths.
