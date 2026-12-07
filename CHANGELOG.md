# Changelog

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
