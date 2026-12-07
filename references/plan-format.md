# Plan format

A plan is one Markdown file per ticket: `.plans/<ticket>-<slug>.md`, where the slug is the core
goal of the change in kebab-case (`.plans/482-return-whole-order-with-every-line-error.md`).
`plan.py new` creates it, `plan.py rename` renames it when the goal changes, and `plan.py stamp` /
`approve` keep the front matter and the revision log current.

## Front matter

```yaml
---
ticket: 482                      # 123 or ABC-123, as in the file name
title: Return the whole order with every line error
type: bugfix                     # bugfix | refactor | feature | task | cleanup
status: draft                    # draft -> refined -> approved
version: 1                       # +1 on every refine and on approve
branch: fix/482-return-whole-order-with-every-line-error
created: 2026-12-07
updated: 2026-12-07
approved:                        # the date, once approved
---
```

## Sections

Every section is a `## ` heading, in this order. A section with nothing to say gets `None.`, so
the reader knows it was considered. The checker matches headings by their first words, so
"## Cause" and "## Root cause" both count.

| Section | What goes in it | Length |
|---|---|---|
| Overview / problem | Who is affected, what they see or need, what this ticket changes | 2-4 sentences |
| Cause / why | Bugfix: the root cause with `path:line`. Refactor: what the current shape costs. Feature: the need | 2-5 sentences or bullets |
| Requirements | `R1`, `R2`...: testable acceptance criteria; assumptions marked **(assumed)** | 2-8 bullets |
| What the code does today | Entry point → flow → output, each hop as `path:line`; the tests that cover it; the closest similar code | 3-10 bullets |
| Approach options | `**Decision:** B · Name: why (chosen by agents, v1)`, a comparison table, then `### A · Name` per option with Source, Idea, Design and logic, Lands in, For, Against, External reference, Size, Verdict. See [approach-options.md](approach-options.md) | 2-4 options |
| Approach | The chosen option in full: pattern, logic step by step, new names, data and contracts; **Out of scope** | 4-12 bullets |
| Todos | `- [ ] **T1 · Title** (`path`): what and how. Done when ... Covers R1.` | 3-12 items |
| Caveats | Migrations, backfills, config / env vars / flags, deploy order, breaking contracts, limits | bullets or `None.` |
| Other factors | Performance, security, permissions, i18n, accessibility, observability, dependencies, other teams | bullets or `None.` |
| Impact | Users, APIs, jobs, reports and modules affected, with the callers you found | bullets |
| Regression risk | What could break next to the change, the likelihood, and which tests cover it or don't | bullets with Low / Medium / High |
| QA notes | `- [ ] Scenario: steps → expected`. Happy path, validation, errors, edge cases, permissions, one regression check | 4-10 items |
| Code review notes | Where to look closely; what is mechanical and can be skimmed; the commit order | 2-5 bullets |
| Conventions to follow | The house rules that apply, each with its source (`CLAUDE.md`, `.rubocop.yml`, "like `RefundService`"); branch and commit format | 3-8 bullets |
| Open questions | `- [ ] Q1: question? Default: ...`. Tick `- [x]` and write the answer once settled | bullets or `None.` |
| Ticket summary | Paste-ready Markdown for the ticket (format below) | under ~200 words |
| Revision log | `\| Version \| Date \| Change \|`, one row per stamp, written by the script | table |

### Todos

- One todo is one reviewable step, usually one commit. Number them `T1`, `T2`...
- Order them so the build and tests stay green after each one. For a refactor, add
  characterisation tests first. For a bugfix, write the failing test first.
- Each todo names the files, the functions or classes, any new names (in the house style), and
  "done when". End it with the requirements it covers: `Covers R1, R3.`
- Sub-bullets are fine for detail. Keep code to short signatures or one-line examples: the plan
  is not the implementation.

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

### Ticket summary

Plain Markdown that survives a paste into a GitLab or GitHub issue or MR: bold labels, short
lines, no tables, no code blocks, no relative links. The template:

```markdown
**Problem:** <one or two sentences, in the user's terms>
**Cause:** <one or two sentences>
**Approach:** <one or two sentences>
**Alternatives:** <the other options in a few words each, and why not>

**Changes**
- <todo 1, in plain words>
- <todo 2>
- ...

**Out of scope:** <...or "Nothing excluded">
**Risk:** <Low / Medium / High: the main one, and how it is contained>
**QA focus:** <the 2-3 scenarios that matter most>
**Branch:** `<branch>` · Plan v<n> (<status>)
```

## Example

```markdown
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

## Overview / problem

When a customer submits an order with more than one invalid line, the form comes back showing only
the first error. The other lines lose what was typed, and quantities fall back to 1. They fix one
line, submit again, and hit the next error. This change validates every line before anything is
priced and re-renders the full order with all its errors.

## Cause / why

- `Orders::Create#call` (`app/services/orders/create.rb:18-41`) parses, looks up, prices and
  validates each line inside one loop, and `return`s on the first invalid line (`:33`).
- The order's attributes are assigned *after* the loop (`:44`), so an early return leaves the record
  without the submitted lines, and the form re-renders from the database values.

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
- Similar code: `Returns::Create` (`app/services/returns/create.rb`) already uses assign → validate → return the record, with `errors.any?`.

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

- Option B, following the `Returns::Create` shape: normalise params → assign to the order → validate every line → on errors return the whole order → price → total → save.
- Preload the products once (`Product.where(id: ids).index_by(&:id)`) instead of `find` per line, which also removes the N+1.
- A missing product becomes a line error (`:product_missing`) instead of `RecordNotFound`.
- **Out of scope:** changing the price rules; the order form's layout; a form object (option C).

## Todos

- [ ] **T1 · Failing specs for the bug** (`spec/services/orders/create_spec.rb`): two invalid lines → both errors present, submitted values kept; a deleted product → line error. Done when they fail for the right reason. Covers R1, R2, R4.
- [ ] **T2 · Split normalising from pricing** (`app/services/orders/create.rb`): extract `#normalise(params)` (strip, `Money.parse`) and `#assign_lines`, called before any lookup. Covers R2.
- [ ] **T3 · Preload products, validate all lines** (`create.rb`, `app/models/order_line.rb`): preload once, add `validate :product_present`, run validation over every line, and return `Result.failure(order)` only after all lines are checked. Covers R1, R4.
- [ ] **T4 · Price and total valid orders only** (`create.rb`): move pricing and `assign_totals` after validation. Done when the existing valid-order specs pass unchanged. Covers R3.
- [ ] **T5 · Controller and form** (`orders_controller.rb:12-20`, `app/views/orders/_line.html.erb`): render `:new` with the returned order, and show `line.errors` next to each line. Covers R1, R2.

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

## Ticket summary

**Problem:** An order with several invalid lines shows only the first error, and the other lines lose their input.
**Cause:** `Orders::Create` returns on the first invalid line, before the submitted lines are assigned to the order.
**Approach:** Normalise → assign → validate every line → return the whole order on errors → price → total → save, the same shape as `Returns::Create`.
**Alternatives:** collecting errors in the loop (still loses input); a form object (a new concept for one form; kept as a follow-up)

**Changes**
- Validate every line before pricing, and keep all submitted values on errors
- Load products once instead of once per line
- A deleted product is a line error instead of a 404
- Specs for multi-error orders and deleted products

**Out of scope:** price rules, form layout
**Risk:** Medium (order totals); the existing totals specs must pass unchanged
**QA focus:** two invalid lines; a deleted product; a valid order's total unchanged
**Branch:** `fix/482-return-whole-order-with-every-line-error` · Plan v1 (draft)

## Revision log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-12-07 | First draft: cause at create.rb:33, 3 options weighed, B chosen, 5 todos |
```
