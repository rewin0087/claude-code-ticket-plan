# Weighing approach options

The first idea for a fix is often not the best one. Before writing the Approach and the Todos,
lay out the realistic ways to solve the ticket, have agents argue each one against the code (and
against each other), back them with external references, and record the comparison in the plan.
The developer then shapes it: picks another option, adds their own, or challenges one.

**You are the judge, not a collector.** The agents gather evidence; you read the key lines they
cite, decide, and own the result. An agent's claim is not a fact until you've seen the code.

## Depth

| Depth | When | Agents | Rounds |
|---|---|---|---|
| `--quick` | Default for `task` and small `cleanup` tickets; or asked for | None: you write 1-2 options from your own exploration | No challenge round |
| standard | Default for `bugfix`, `refactor` and `feature` | One Explore agent per option (2-3) + one reference scout | Challenge round only when it's close (see below) |
| `--deep` | Asked for, or a large or risky change (schema, public API, money, auth, many callers) | Up to 4 options + the scout | Always a challenge round |

Keep the agent count down: standard spends at most 4 agents, deep at most 8. Tell the user in one
line when you start a standard or deep comparison ("Comparing 3 approaches with 4 agents...").

## 1. Formulate the options

After exploring the code (plan mode step 4), write 2-4 options that are **genuinely different**:
not the same idea with a different name, and no straw men. Each must be something a good engineer
on this team could defend. Aim for this spread:

- **Conservative:** extend what exists, in the shape the code already has. Smallest diff.
- **Structural:** the clean version: a pattern, a new object, a moved responsibility. Usually
  bigger, often more correct.
- **External practice:** the way the framework's docs, the language community or a known
  pattern catalogue says to solve this kind of problem, when it differs from what the codebase
  does today. Include it only if the scout or your own reading finds one that applies.
- **Developer's:** any approach the developer or the ticket proposes. Always include it, and
  weigh it fairly.

Option axes worth considering, by type:
- bugfix: fix at the line that goes wrong, vs at the boundary (validation, input), vs in the data
  (constraint, migration); guard vs restructure.
- refactor: extract in place vs new object or layer vs a known refactoring (Extract Class, Replace
  Conditional with Polymorphism, Pipeline, Form or Command object, Notification).
- feature: extend the closest existing feature vs a new module; sync vs background job;
  server-side vs client-side; new table vs new columns vs JSON; flag-gated vs direct.
- task: in place vs config-driven; upgrade now vs pin and shim.
- cleanup: remove in one go vs expand-contract over several deploys; delete vs deprecate first.

Label each option with a letter: `A`, `B`, `C`, `D`. Keep letters stable across refines. A new
option gets the next letter; a dropped one stays listed as **Rejected**.

## 2. Send the agents (one message, in parallel)

### Option researcher (one Explore agent per option)

```text
You are testing one way to implement a ticket in this codebase. Find evidence for AND against it.
Do not edit any file.

Ticket: <ticket id and title>
Requirements: <R1..Rn>
What we know about the code: <the flow, with path:line, from exploration>
House rules that apply: <from CLAUDE.md / AGENTS.md / linters, short>

Your option: <letter> · <name>: <2-3 sentences: the idea, the pattern, where it lands>
The other options (for contrast, don't research them): <letters and names>

1. Supporting evidence: existing code, helpers, patterns or tests that make this natural (path:line).
2. Counter-evidence, equally important: conventions it breaks, callers it disturbs, missing
   infrastructure, performance, security or data risks (path:line).
3. Implementation surface: files to change, files to create, migrations or config, rough size
   (S: 1-3 files, M: 4-8, L: more or new concepts).
4. Regression surface: callers and tests that would notice the change.
5. Read at least 2-3 of the files fully; don't judge from grep hits alone.

Return, under 350 words:
- For: bullets with path:line
- Against: bullets with path:line
- Lands in: files (new files marked new)
- Size: S/M/L and why
- Top risks: up to 3
- Verdict: viable / risky / not recommended, in one sentence
```

### Reference scout (one Explore agent, using WebSearch and WebFetch)

```text
Find external references that support or argue against each way of implementing a change.
You only search the public web: you must not send any code, file names, ticket text, company,
customer or repository names in a search query. Use generic terms: the language, framework,
library and version, and the pattern or problem name.

Stack: <language, framework and versions from the manifests>
Problem, in generic terms: <e.g. "Rails service validates nested records and returns on first error">
Options: <letter · name · one line each>

For each option, find 1-2 references, preferring, in order:
1. official docs for the versions above (guides, API docs, upgrade notes, changelogs);
2. language specs, RFCs, security advisories (OWASP, CVE);
3. well-known pattern and refactoring catalogues and books by their authors;
4. maintainer or core-team posts; engineering blogs of known companies.
Avoid SEO listicles, generated content and answers that don't name a version.

Also: if the docs or a known pattern describe a standard way to solve this problem that is NOT
among the options, describe it as a candidate option with its reference.

Open every page you cite. Never cite a URL you did not open. Return, under 350 words:
- per option: [Title](URL): what it shows, in one sentence; the version it applies to; for or against
- candidate option (if any): name, idea, [Title](URL)
- conflicts: any reference that contradicts another, or the framework version in use
```

## 3. Challenge round (when it's close)

Run it in standard depth when two options both come back **viable**, or the verdicts contradict
each other on a fact; always in deep. For each surviving option, give a fresh Explore agent the
strongest counter-evidence the other researchers and the scout found:

```text
Option <letter> · <name> for ticket <id> has been challenged:
<the 2-4 strongest objections, each with its path:line or reference>
Check each objection against the code. Is it true? Can it be worked around reasonably, and how?
Does it change the verdict? Return under 200 words: each objection → valid / invalid / workaround,
then the updated verdict.
```

Skip it when one option is clearly better, or all agents converge.

## 4. Judge

Read the lines the agents cite for the leading options yourself. Then score every option:

| Criterion | What it asks |
|---|---|
| Meets the requirements | All of R1...Rn, including the unhappy paths? |
| Fits the house rules | Matches the AI guides, the layering and the closest similar code? |
| Size | Files touched, new concepts introduced (S / M / L) |
| Regression risk | Callers and contracts disturbed; how well tests cover them |
| Testability | Can each todo be tested in isolation? |
| Performance, security, data | Queries, locks, permissions, migrations, PII |
| Reversibility | Easy to roll back or change later? Needs a flag or an expand-contract? |
| Backed by | Code it copies (path) and external references |

Use words, not numbers: **Good**, **OK**, **Poor** (or S/M/L for size). The decision follows
from the table: the option that meets every requirement and fits the house rules, with the
lowest risk for its size. When the house rules and an external reference disagree, the house
rules win unless they cause the bug; then say so and raise it under Open questions.

Ties: prefer the conservative option, and list the structural one as the follow-up.

## 5. Write it into the plan

The **Approach options** section, before **Approach**:

```markdown
## Approach options

**Decision:** B · Assign, validate, then price: meets R1-R4 with the shape `Returns::Create` already uses (chosen by agents, v1)

| | A · Collect errors in the loop | B · Assign, validate, then price | C · Order form object |
|---|---|---|---|
| Meets R1-R4 | Partly: input still lost (R2) | Yes | Yes |
| Fits the house rules | OK | Good: like `Returns::Create` | Poor: no form objects yet |
| Size | S | M | L |
| Regression risk | Low | Medium: totals | Medium: controller and views |
| Backed by | - | `Returns::Create`; Notification pattern | ActiveModel guide |

### A · Collect errors in the loop
- **Source:** codebase (conservative)
- **Idea:** keep the loop; push errors to a list instead of returning on the first one.
- **Design and logic:** loop → validate line → collect error → continue; return failure if any.
- **Lands in:** `app/services/orders/create.rb`
- **For:** smallest diff (`create.rb:33` only).
- **Against:** attributes are still assigned after the loop (`create.rb:44`), so input is lost (R2); pricing still runs on invalid lines.
- **External reference:** none needed: the problem is local.
- **Size:** S
- **Verdict:** Rejected: doesn't meet R2.

### B · Assign, validate, then price
...
- **Verdict:** Chosen

### C · Order form object
...
- **Verdict:** Alternative: reconsider if a second order form appears (admin, API).
```

The fields for each option, in this order:
- **Source:** codebase / external practice / developer / ticket, plus conservative or structural.
- **Idea:** 1-2 sentences.
- **Design and logic:** the pattern by name and the flow as steps (`a → b → c`), so the developer
  can shape the logic here.
- **Lands in:** files, new ones marked *(new)*.
- **For:** and **Against:** evidence with `path:line`.
- **External reference:** `[Title](URL): what it shows (version)`; or "none needed" and why.
- **Challenge:** (if a challenge round ran) objection → answer.
- **Size:** S / M / L.
- **Verdict:** **Chosen**, **Alternative: reconsider if ...**, or **Rejected: why**.

Then the **Approach** section describes the chosen option in full: the pattern, the logic step by
step, new names in the house style, data and contracts, and Out of scope. It doesn't repeat the
comparison.

The **Decision** line ends with who chose it: `(chosen by agents, v1)` or
`(chosen by developer, v3: <their reason>)`.

## In refine: the developer shapes the approach

| Feedback | What to do |
|---|---|
| `>> choose C` / "go with C" | Verify C still meets the requirements. Make it **Chosen**, the previous one **Alternative** with why. Rewrite the Decision line `(chosen by developer, vN: reason)`, then the Approach, Todos, Impact, Regression risk, QA notes, Code review notes and Evidence, then Parts 2 and 3, to match. If C has a real problem, switch anyway, but list the problem under Caveats and say so in the chat |
| `>> option: <idea>` | Add it as the next letter with **Source:** developer. Research it (one Explore agent, plus the scout if references would help), score it in the table, and judge it like the others. If it wins, make it Chosen; if not, say why with evidence |
| `>> challenge B: <objection>` | Check the objection against the code. Add it under the option's **Challenge:** with the answer. Change the verdict only if the evidence says so |
| `>> pattern: ...` / comments on the Approach's logic | Reshape the chosen option's Design and logic and the Approach, then the todos |
| `refine <ticket> compare [--deep]` | Run the comparison again with the current requirements (after scope changed). Keep the letters; add new options with new letters |

Never drop an option the developer proposed: if it loses, it stays listed as **Rejected** with the
reason.
