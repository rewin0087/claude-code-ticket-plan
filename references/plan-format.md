# Plan format

A plan is one Markdown file per ticket: `.plans/<ticket>-<slug>.md`, where the slug is the core
goal of the change in kebab-case (`.plans/482-return-whole-order-with-every-line-error.md`).
`plan.py new` creates it, `plan.py rename` renames it when the goal changes, and `plan.py stamp` /
`approve` keep the front matter and the revision log current.

## Three parts

**Concise wording, complete detail.** Bullets and short sentences, one fact per line, each thing
said once, exact names and values. Part 1 is never a summary: the Approach, the options, the
evidence and the todos are written in full, and DB schema, API contracts and diagrams get the most
room. Parts 2 and 3 are the short versions. Refine rewrites in place, so the plan doesn't grow a
story per round, but it never drops Part 1 detail that is still true.

Every plan has three parts, each under a `# Part N · ...` heading, then the logs:

| Part | For | What it is |
|---|---|---|
| **Part 1 · Implementation plan** | Claude, implementing it; the developer and reviewer, checking it | The complete plan, never summarised: an overview, the reasoning, the approach comparison, **code snippets** (the code it relies on, and a sketch of each change), and the **Evidence** behind every claim. Detailed enough to implement without guessing. |
| **Part 2 · Ticket description** | The ticket body | A concise implementation plan derived from Part 1: goal, context, approach, numbered implementation steps with files and tests, contract, acceptance criteria, risks, QA, out of scope, open questions. Short and accurate, with every detail that matters. |
| **Part 3 · Summary** | The intro | The shorter version of Part 2, under ~200 words: the first thing anyone reads. |
| **Logs** | Everyone | The Implementation log and the Revision log, written by the scripts. |

The parts are **isolated**: each is read on its own, so each must make sense without the others.
Derive in a chain, Part 1 → Part 2 → Part 3, and never point across: Parts 2 and 3 use no plan ids
(R1, T1, E1, Q1, option letters) and never say "see Part 1" or "step 3". Name the thing instead.
They state the decision, not the debate: rejected options and evidence stay in Part 1. Whenever
Part 1 changes, rewrite Part 2 from it, then Part 3 from Part 2.
`approve` copies Part 3 then Part 2 (the whole ticket body); `plan.py summary <ticket> --part
summary|ticket|both --copy` copies either.

## Front matter

```yaml
---
ticket: 482                      # 123 or ABC-123, as in the file name
title: Return the whole order with every line error
type: bugfix                     # bugfix | refactor | feature | task | cleanup
status: draft                    # draft -> refined -> approved -> implementing -> implemented
version: 1                       # +1 on every refine and on approve
branch: fix/482-return-whole-order-with-every-line-error
created: 2026-12-07
updated: 2026-12-07
approved:                        # the date, once approved
base:                            # implement: the commit the first run started from (reports diff against it)
implemented:                     # implement: the date every todo was done
---
```

A refine after `implemented` (to apply a report's suggestions) sends the plan back to `refined`; it is
approved again, and the next `implement` run starts from the same base.

## Sections

Every section is a `## ` heading, in this order, under its part's `# ` heading. A section with
nothing to say gets `None.`, so the reader knows it was considered. The checker matches headings by
their first words, so "## Cause" and "## Root cause" both count.

| Section | What goes in it | Length |
|---|---|---|
| **Part 1 · Implementation plan** | | |
| Overview / problem | Who is affected and what they see, how the flow works today, what changes, how the pieces fit | a few bullets or 1-3 short paragraphs |
| Cause / why | Bugfix: the root cause with `path:line`. Refactor: what the current shape costs. Feature: the need | 2-5 sentences or bullets |
| Requirements | `R1`, `R2`...: testable acceptance criteria; assumptions marked **(assumed)** | 2-8 bullets |
| What the code does today | Entry point → flow → output, each hop as `path:line`; the tests that cover it; the closest similar code. Cites the evidence (E1) | 3-10 bullets |
| Evidence | The proof, numbered `E1`, `E2`...: code excerpts at `path:line` (short fenced snippets), the commits that explain them, tests that pin today's behaviour, external references. Other sections cite them | 3-10 items |
| Approach options | `**Decision:** B · Name: why (chosen by agents, v1)`, a comparison table, then `### A · Name` per option with Source, Idea, Design and logic, Lands in, For, Against, External reference, Size, Verdict. See [approach-options.md](approach-options.md) | 2-4 options |
| Approach | The chosen option in full: pattern and fit, how it works step by step (each step's class, method, file) with a code outline, components and their interfaces, data and contracts (schema, API shapes, examples), a diagram when several pieces interact, errors, edge cases and limits; **Out of scope** | as long as it needs: never a summary |
| Todos | `- [ ] **T1 · Title** (`path`): what and how. Done when ... Tests: `path` (new\|update): what it checks. Covers R1.` Non-trivial todos carry a code sketch (today → after), indented under them | 3-12 items |
| Caveats | Migrations, backfills, config / env vars / flags, deploy order, breaking contracts, limits | bullets or `None.` |
| Other factors | Performance, security, permissions, i18n, accessibility, observability, dependencies, other teams | bullets or `None.` |
| Impact | Users, APIs, jobs, reports and modules affected, with the callers you found | bullets |
| Regression risk | What could break next to the change, the likelihood, and which tests cover it or don't | bullets with Low / Medium / High |
| QA notes | `- [ ] Scenario: steps → expected`. Happy path, validation, errors, edge cases, permissions, one regression check | 4-10 items |
| Code review notes | Where to look closely; what is mechanical and can be skimmed; the commit order | 2-5 bullets |
| Conventions to follow | The house rules that apply, each with its source (`CLAUDE.md`, `.rubocop.yml`, "like `RefundService`"); branch and commit format | 3-8 bullets |
| Open questions | `- [ ] Q1: question? Default: ...`. Tick `- [x]` and write the answer once settled | bullets or `None.` |
| **Part 2 · Ticket description** | | |
| Ticket description | A concise implementation plan derived from Part 1, standing alone (format below) | ~300-700 words |
| **Part 3 · Summary** | | |
| Summary | The shorter version of Part 2, standing alone (format below) | under ~200 words |
| **Logs** | | |
| Implementation log | Written by `implement` (not in new plans): one `### Run N` per run with ticked todos, halts, deviations, checks, the report, and its suggestions to tick (`- [ ] S1 · ...`, `→ T6` once applied). See [implement.md](implement.md) | scripts |
| Revision log | `\| Version \| Date \| Change \|`, one row per stamp, written by the script | table |

### Todos

- One todo is one reviewable step, usually one commit. Number them `T1`, `T2`...
- Order them so the build and tests stay green after each one. For a refactor, add
  characterisation tests first. For a bugfix, write the failing test first.
- Each todo names the files, the functions or classes, any new names (in the house style), and
  "done when". End it with the requirements it covers: `Covers R1, R3.`
- **Every todo names its tests**: `Tests: \`spec/orders/create_spec.rb\` (new|update): what it
  checks`. A todo that only writes tests passes by naming the test file. A todo with nothing
  testable (docs, a config value, a version bump) says why instead: `No test: copy change only`.
  The tests sit where the project keeps them and follow its naming (the scan shows both).
- **Every requirement is covered by a tested todo**: some todo with tests says `Covers R1`.
- `check` warns about untested todos and requirements while you draft; `approve` refuses them.
- Sub-bullets are fine for detail. A non-trivial todo carries a **code sketch** indented under it:
  the code today (cite the evidence) and the shape after. A sketch shows the change, not the whole
  implementation: the key lines, signatures and calls, under ~15 lines.

### Evidence

Part 1 is what `implement` works from, so every claim it makes about the code is backed:
- number the proof `E1`, `E2`... and cite it where a claim depends on it ("returns early (E1)");
- a code excerpt is short (the lines that matter) with its `path:line`, copied from the code, not
  retyped from memory;
- history is a real commit from `git log -L` or `git blame`, with what it explains;
- tests that pin today's behaviour, and the gaps in them;
- external references (docs for the version in use, RFCs, patterns), with what each one supports.
`implement` re-checks the evidence before it edits; when it no longer holds, it halts.

### Feedback in the file

The developer can comment anywhere with a line that starts with `>>`:

```markdown
- [ ] **T2 · Validate before pricing** (`app/services/orders/create.rb`): ...
>> there's already Orders::LineValidator in app/validators, reuse it
```

For the approach, the developer can write `>> choose C`, `>> option: <their idea>` or
`>> challenge B: <objection>`; see [approach-options.md](approach-options.md#in-refine-the-developer-shapes-the-approach).

`refine` applies or answers every `>>` line, then removes it. `approve` refuses while any are left.
Open questions are answered by ticking them and writing the answer after them:
`- [x] Q1: Deleted products: error or skip? **Error** (product owner, 7 Dec)`.

### Part 2 · Ticket description

The implementation plan for people who won't read Part 1: plain Markdown that survives a paste into
a GitLab or GitHub issue, with `###` headings, short paragraphs and lists, and no tables or relative
links. Inline code is fine; a code block only for a contract or a short snippet that is the clearest
way to say it. Short sentences, every important detail, nothing Part 1 doesn't say, no plan ids. The
template:

```markdown
### Goal
<what is true after this change, in one or two sentences>
### Context
<the problem in the user's terms, and its cause with the key path:line>
### Approach
<the decision and why, in a few sentences; what it reuses. No rejected options>
### Implementation steps
1. **<Step name>** (`path`): what changes and how. Tests: `spec/path` (what it checks).
2. ...
<group under **Prerequisite**, **Backend**, **Frontend** when the work splits that way>
### Contract
<endpoints, payloads, data shapes: only when the change has one; otherwise drop the heading>
### Acceptance criteria
- <observable behaviour, written out in full>
### Risks
- <Low / Medium / High: what, and how it is contained>
### QA
- <the scenarios that matter: steps -> expected result>
### Out of scope
<...or "Nothing excluded">
### Open questions
- <question?> Recommended: <answer>, because <reason>.   (or "None")
```

### Part 3 · Summary

The shorter version of Part 2: bold labels, short lines, no tables, no code blocks, no relative
links, no plan ids. Everything in it comes from Part 2. The template:

```markdown
**Goal:** <what is true after this change, in one sentence>
**Problem and cause:** <one or two sentences>
**Approach:** <one or two sentences>

**Changes**
- <each implementation step, in plain words>

**Out of scope:** <...or "Nothing excluded">
**Risk:** <Low / Medium / High: the main one, and how it is contained>
**QA focus:** <the 2-3 scenarios that matter most>
**Branch:** `<branch>` · Plan v<n> (<status>)
```

## Example

````markdown
---
ticket: 482
title: Return the whole order with every line error
type: bugfix
status: draft
version: 1
branch: fix/482-return-whole-order-with-every-line-error
created: 2026-12-07
updated: 2026-12-07
approved:
---

# 482: Return the whole order with every line error

# Part 1 · Implementation plan

## Overview / problem

**Who and what.** Customers place orders through the order form (`/orders/new`). When an order has
more than one invalid line (a zero quantity, a bad price, a product that was deleted meanwhile), the
form comes back showing only the first error. The other lines lose what was typed and quantities
fall back to 1. They fix one line, submit again, and hit the next error.

**The flow today.** `OrdersController#create` hands the params to `Orders::Create`, which walks the
lines once: parse the price, look up the product, price it, validate it, and stop at the first
invalid line (E1). Because the submitted lines are only assigned after that loop (E2), an early stop
re-renders the form from what's in the database, not from what was typed.

**What changes.** The service validates every line before anything is priced, and returns the whole
order with every line's error. Valid orders are priced and saved exactly as today. A deleted product
becomes a line error instead of a 404. The controller and form re-render that order as-is.

**How the pieces fit.** The service gets the same shape as `Returns::Create` (E3): normalise →
assign → validate → return on errors → price → total → save. `OrderLine` gains one validation. The
controller and view only need to render the returned order.

## Cause / why

- `Orders::Create#call` (`app/services/orders/create.rb:18-41`) parses, looks up, prices and
  validates each line inside one loop, and `return`s on the first invalid line (`:33`, E1).
- The order's attributes are assigned *after* the loop (`:44`, E2), so an early return leaves the
  record without the submitted lines, and the form re-renders from the database values.
- The early return was deliberate (E4): it stopped invalid lines from being priced. The fix keeps
  that intent, since nothing is priced while any line is invalid.

## Requirements

- R1: Every invalid line shows its own error message on re-render.
- R2: Every submitted value (product, quantity, custom price) is still in the form after an error.
- R3: A valid order is priced and saved exactly as today (same totals, same records).
- R4: A line pointing at a deleted product is an error on that line, not a 404 **(assumed)**.

## What the code does today

- Entry: `OrdersController#create` (`app/controllers/orders_controller.rb:12`) → `Orders::Create.new(order, params).call`.
- `create.rb:18-41`: the loop runs `Money.parse` (`:21`), `Product.find` (`:24`, one query per line), `PriceList#for` (`:27`) and `line.valid?` (`:31`).
- `create.rb:33`: `return Result.failure(order)` on the first invalid line.
- `create.rb:44`: `order.assign_attributes(permitted)`, which never runs after an early return.
- Tests: `spec/services/orders/create_spec.rb` covers the valid paths and a single invalid line, but not two invalid lines or re-rendered input.
- Similar code: `Returns::Create` (`app/services/returns/create.rb`) already uses assign → validate → return the record, with `errors.any?` (E3).

## Evidence

- **E1** · the early return, `app/services/orders/create.rb:29-34`:
  ```ruby
  line = order.lines.build(product: product, quantity: qty, price: price)
  unless line.valid?
    return Result.failure(order)   # :33, the other lines are never built
  end
  ```
- **E2** · assignment after the loop, `app/services/orders/create.rb:44`:
  ```ruby
  order.assign_attributes(permitted)   # never reached after E1
  ```
- **E3** · the house pattern, `app/services/returns/create.rb:10-30`: assign, then
  `return Result.failure(ret) if ret.errors.any?`, then the side effects.
- **E4** · history: `git log -L 29,34:app/services/orders/create.rb` → `a1b2c3d` "Don't price invalid
  lines" (2025-03). The early return was added to avoid pricing errors on bad input.
- **E5** · the gap in the tests: `spec/services/orders/create_spec.rb:40-58` covers one invalid line
  only.
- **E6** · [Replacing Throwing Exceptions with Notification in Validations](https://martinfowler.com/articles/replaceThrowWithNotification.html):
  collect every error, then decide.

## Approach options

**Decision:** B · Assign, validate, then price: the only option that meets R1-R4 in the shape the codebase already uses (`Returns::Create`) (chosen by agents, v1)

| | A · Collect errors in the loop | B · Assign, validate, then price | C · Order form object |
|---|---|---|---|
| Meets R1-R4 | Partly: input still lost (R2) | Yes | Yes |
| Fits the house rules | OK | Good: like `Returns::Create` | Poor: no form objects in the app yet |
| Size | S | M | L |
| Regression risk | Low | Medium: totals | Medium: controller, views, params |
| Testability | OK | Good | Good |
| Backed by | - | `Returns::Create`; Notification pattern | Rails ActiveModel guide |

### A · Collect errors in the loop
- **Source:** codebase (conservative)
- **Idea:** keep the loop, but collect each line's error instead of returning on the first one.
- **Design and logic:** loop → parse → find → price → validate → collect error → continue; fail if any.
- **Lands in:** `app/services/orders/create.rb`
- **For:** the smallest diff: only `create.rb:33` changes.
- **Against:** attributes are still assigned after the loop (`create.rb:44`), so the input is still lost (R2); pricing still runs on invalid lines and raises on a bad price.
- **External reference:** none needed: the problem is local to this loop.
- **Size:** S
- **Verdict:** Rejected: doesn't meet R2.

### B · Assign, validate, then price
- **Source:** codebase (structural), backed by external practice
- **Idea:** separate the steps so every line is assigned and validated before anything is priced.
- **Design and logic:** normalise → assign → validate every line → return the whole order on errors → price → total → save (Notification: collect all errors, then decide).
- **Lands in:** `app/services/orders/create.rb`, `app/models/order_line.rb`, `app/controllers/orders_controller.rb`, `app/views/orders/_line.html.erb`
- **For:** `Returns::Create` (`app/services/returns/create.rb:10-30`) already has this shape; the form already renders `errors` per record.
- **Against:** pricing moves, so totals could shift (covered by the existing totals specs).
- **External reference:** [Replacing Throwing Exceptions with Notification in Validations](https://martinfowler.com/articles/replaceThrowWithNotification.html): collect every validation error before acting, instead of stopping at the first. [Active Record Validations](https://guides.rubyonrails.org/active_record_validations.html): `valid?` and `errors` per record (Rails 7).
- **Challenge:** "moving pricing changes totals" → invalid: pricing inputs don't change, only when it runs; T4 keeps the totals specs green.
- **Size:** M
- **Verdict:** Chosen

### C · Order form object
- **Source:** external practice (structural)
- **Idea:** an `OrderForm` (ActiveModel) owns params, validation and errors; the service only prices and saves valid forms.
- **Design and logic:** controller → `OrderForm.new(params)` → `valid?` → re-render the form, or `Orders::Create.call(form.to_order)`.
- **Lands in:** `app/forms/order_form.rb` *(new)*, the controller, the views, `create.rb`
- **For:** cleanest separation of input from domain; documented Rails practice.
- **Against:** the app has no form objects (`app/forms` doesn't exist), so it adds a new concept for one form; the views bind to `Order` today.
- **External reference:** [Active Model Basics](https://guides.rubyonrails.org/active_model_basics.html): `ActiveModel::Model` for form-backing objects with validations (Rails 7).
- **Size:** L
- **Verdict:** Alternative: reconsider if a second order entry point (admin, API) needs the same validation.

## Approach

- Option B, following the `Returns::Create` shape (E3): normalise params → assign to the order → validate every line → on errors return the whole order → price → total → save.
- The new `#call`, in outline:
  ```ruby
  def call
    lines = normalise(params[:lines])      # strip, Money.parse; no lookups yet
    assign_lines(lines)                    # every line built, typed values kept (R2)
    return Result.failure(order) if order.lines.map(&:valid?).include?(false)   # all errors (R1)
    price_lines                            # only valid orders are priced (R3, keeps E4's intent)
    assign_totals
    order.save ? Result.success(order) : Result.failure(order)
  end
  ```
- Preload the products once (`Product.where(id: ids).index_by(&:id)`) instead of `find` per line, which also removes the N+1.
- A missing product becomes a line error (`:product_missing`) instead of `RecordNotFound`.
- **Out of scope:** changing the price rules; the order form's layout; a form object (option C).

## Todos

- [ ] **T1 · Failing specs for the bug** (`spec/services/orders/create_spec.rb`): two invalid lines → both errors present, submitted values kept; a deleted product → line error. Done when they fail for the right reason. Covers R1, R2, R4.
- [ ] **T2 · Split normalising from pricing** (`app/services/orders/create.rb`): extract `#normalise(params)` (strip, `Money.parse`) and `#assign_lines`, called before any lookup. Tests: `spec/services/orders/create_spec.rb` (update): a custom price "12,50" is kept as typed. Covers R2.
- [ ] **T3 · Preload products, validate all lines** (`create.rb`, `app/models/order_line.rb`): preload once, add `validate :product_present`, run validation over every line, and return `Result.failure(order)` only after all lines are checked (replaces E1). Tests: `spec/models/order_line_spec.rb` (new): `product_present`; T1's specs pass. Covers R1, R4.
  ```ruby
  # today (create.rb:24): one query per line, RecordNotFound on a deleted product
  product = Product.find(raw[:product_id])
  # after: one query, a missing product is a line error
  products = Product.where(id: lines.map { _1[:product_id] }).index_by(&:id)
  line.product = products[raw[:product_id].to_i]   # nil -> OrderLine#product_present fails
  ```
- [ ] **T4 · Price and total valid orders only** (`create.rb`): move pricing and `assign_totals` after validation. Tests: the existing totals specs in `spec/services/orders/create_spec.rb` pass unchanged. Covers R3.
- [ ] **T5 · Controller and form** (`orders_controller.rb:12-20`, `app/views/orders/_line.html.erb`): render `:new` with the returned order, and show `line.errors` next to each line. Tests: `spec/requests/orders_spec.rb` (update): POST with two invalid lines re-renders both errors and the typed values. Covers R1, R2.

## Caveats

- None. No migration, config or contract change.

## Other factors

- Performance: one product query instead of one per line. This improves large orders.
- i18n: one new error key, `activerecord.errors.models.order_line.attributes.product.missing`, in `config/locales/en.yml` and `de.yml`.

## Impact

- The customer order form and `POST /orders`. `Orders::Create` has no other callers (`git grep "Orders::Create"`).
- The admin "duplicate order" action reuses `OrderLine` validations: it now also rejects deleted products.

## Regression risk

- **Medium:** order totals. Pricing moves after validation, so the existing totals specs must pass unchanged (T4).
- **Low:** the admin duplicate action (see Impact). Add a spec for it.

## QA notes

- [ ] Two lines with invalid quantities → both errors shown, every typed value kept.
- [ ] A line with a custom price "12,50" → kept as typed, error "invalid price".
- [ ] Remove a product in another tab, then submit an order with it → line error, no 404.
- [ ] A valid order with 3 lines → same total as before the change, order saved.
- [ ] Regression: duplicate an existing order from the admin → still works.

## Code review notes

- Review T3 closely: the order of assign → validate → return. T2 is a mechanical extraction.
- Check that there is no `return` left inside the pricing loop.

## Conventions to follow

- Service objects return `Result` (`CLAUDE.md` → "Services"); copy the shape of `Returns::Create`.
- RSpec with `let` and factories, with no fixtures (`CLAUDE.md` → "Testing").
- RuboCop (`.rubocop.yml`): methods of 15 lines or fewer, so split `#call` into named steps.
- Branch `fix/482-...` and commits `fix(orders): ...` (Conventional Commits, as in `git log`).

## Open questions

- [ ] Q1: Deleted product: line error or silently drop the line? Default: **line error** (R4).

# Part 2 · Ticket description

## Ticket description

### Goal
Every invalid line on an order shows its own error, and nothing the customer typed is lost.

### Context
When an order has several invalid lines, the form shows only the first error and the other lines
lose their input, so the customer fixes and resubmits one line at a time. `Orders::Create` returns on
the first invalid line (`app/services/orders/create.rb:33`), before the submitted lines are assigned
to the order (`:44`). The early return exists to avoid pricing invalid lines; the fix keeps that.

### Approach
Validate every line before pricing, and return the whole order on errors. This is the order
`Returns::Create` already uses: normalise, assign, validate, price, total, save.

### Implementation steps
1. **Failing specs** (`spec/services/orders/create_spec.rb`): two invalid lines, and a deleted product.
2. **Assign before lookup** (`create.rb`): normalise and assign every submitted line first. Spec: a
   custom price survives an error.
3. **Validate every line** (`create.rb`, `order_line.rb`): load the products once; a missing product
   is an error on its line, not a 404. Tests: new `spec/models/order_line_spec.rb`.
4. **Price valid orders only** (`create.rb`): pricing and totals run after validation. The existing
   totals specs pass unchanged.
5. **Re-render with errors** (controller and form): show each line's error and keep its values.
   Tests: `spec/requests/orders_spec.rb`.

### Acceptance criteria
- Every invalid line shows its own error message on re-render.
- Every submitted value (product, quantity, custom price) is still in the form after an error.
- A valid order is priced and saved exactly as today.
- A line pointing at a deleted product is an error on that line, not a 404.

### Risks
- Medium: order totals, since pricing moves after validation. The existing totals specs guard it.
- Low: the admin "duplicate order" action now also rejects deleted products. A spec covers it.

### QA
- Two lines with invalid quantities -> both errors shown, every typed value kept.
- A deleted product -> error on that line, no 404.
- A valid 3-line order -> same total as before, saved.

### Out of scope
Price rules, the form's layout, a form object.

### Open questions
- Deleted product: error on the line, or drop the line silently? Recommended: an error on the line,
  because dropping it changes the order without telling the customer.

# Part 3 · Summary

## Summary

**Goal:** every invalid line on an order shows its own error, and nothing the customer typed is lost.
**Problem and cause:** an order with several invalid lines shows only the first error, because `Orders::Create` returns on the first invalid line before the lines are assigned.
**Approach:** validate every line before pricing and return the whole order on errors, as `Returns::Create` does.

**Changes**
- Assign every submitted line before any lookup
- Validate every line, loading products once; a deleted product is a line error, not a 404
- Price and total valid orders only
- Re-render the form with each line's error and values, with specs for each

**Out of scope:** price rules, form layout
**Risk:** Medium (order totals); the existing totals specs must pass unchanged
**QA focus:** two invalid lines; a deleted product; a valid order's total unchanged
**Branch:** `fix/482-return-whole-order-with-every-line-error` · Plan v1 (draft)

# Logs

## Revision log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-12-07 | First draft: cause at create.rb:33, 3 options weighed, B chosen, 5 todos |
````
