# Planning by ticket type

The sections are the same for every type. What changes is where the effort goes.

Every type weighs its approach options before choosing one; the usual axes for each type, and how
the agents compare them, are in [approach-options.md](approach-options.md).

## bugfix: wrong behaviour

- **Reproduce first, on paper:** the exact input, the steps, what happens and what should happen.
  Put them in the Overview and turn them into the first QA note.
- **Find the cause, not the symptom.** Follow the flow to the first line where the state goes
  wrong, and cite it. Check `git log -L <start>,<end>:<file>` or `git blame` to see whether it was
  deliberate. If you can't pin the cause down, say so and plan a todo that confirms it (a failing
  test or a log line) before the fix.
- **Look for siblings:** the same mistake elsewhere (`git grep` the pattern). Fix them in scope only
  if the ticket covers them; otherwise list them under Out of scope or Open questions.
- **T1 is a failing test** that reproduces the bug. The fix makes it pass.
- Regression risk: who depends on the current (wrong) behaviour? Reports, exports and API clients
  often do.

## refactor: same behaviour, better shape

- State the **cost of the current shape** in the Cause: what it makes hard, slow or risky (mixed
  concerns, duplication, N+1, hidden side effects, early returns). "It's messy" is not a cause.
- Classify the code before you move it: input sanitising, queries, calculation, validation,
  assignment or persistence, side effects (mail, jobs, events), presentation. Each kind gets one
  home that follows the project's existing layering.
- Make the **target flow** explicit in the Approach (for example: normalise → assign → validate →
  return on errors → calculate → total → save).
- **T1 is characterisation tests** that pin today's behaviour, including the odd cases. Every later
  todo keeps them green. Plan small, mechanical, reviewable steps: extract, then move, then rename,
  then delete.
- Requirement R-last is always "behaviour unchanged", and the QA notes check it.
- Out of scope: any behaviour change the refactor tempts you into. Each one becomes a follow-up.

## feature: new capability

- Turn the ask into **acceptance criteria** (R1...) a tester could verify, including the
  unhappy paths: validation, permissions, empty states, limits.
- Find the **closest existing feature** and reuse its structure, helpers, naming and tests. The
  Approach says "like X" wherever it can.
- Walk the layers the feature crosses and give each one a todo only if it is needed:
  - data: schema, migration, backfill;
  - domain: model, service, policy;
  - interface: API, GraphQL or controller, UI component, copy and i18n;
  - async: jobs and events;
  - config: feature flag, env vars, permissions;
  - docs.
- Rollout: does it need a feature flag, a migration before the deploy, or a backfill? Put that in
  Caveats with the order to do it in.
- Keep the first version small: list the extras the ticket hints at under Out of scope.
- Tests: one for each acceptance criterion, including the unhappy paths, at the level the project
  tests that layer (unit for the domain, request or integration for the API, component or E2E for the UI).

## task: a small, defined change

Config, a dependency bump, copy, a new field passed through, a small endpoint tweak.
- Keep the plan short: 1-4 todos, and `None.` wherever it is honest.
- A dependency bump: read the changelog between the two versions for breaking changes and
  deprecations, then find the call sites they affect.
- Config or env vars: every environment that needs the value, and the default when it's missing.
- Tests: even small changes get one: the new field round-trips, the endpoint returns it, the
  bumped dependency's affected call sites still pass. `No test:` only for copy, docs or pure config.

## cleanup: removing code, flags or duplication

- **Prove it is dead:** `git grep` the names, including string, dynamic and reflective uses
  (`send`, `getattr`, `[name]`), routes, templates, jobs, config, and the database (enum values,
  serialized class names). List the evidence in What the code does today.
- Feature flags: confirm the flag's state in every environment before removing a branch of it.
- Order the removal: stop the writes, then the reads, then drop the data (migrations last, and
  possibly in a later deploy).
- Regression risk: anything external (API clients, reports, scheduled jobs) that might still call it.
- Tests: remove the tests of the dead code with it, and keep or add tests that prove the live paths
  around it still work (the callers that used to branch into it).

## Any type: exploring code you don't know

| Looking for | Try |
|---|---|
| The entry point | Routes or URL config, controllers or handlers, CLI or command registries, job and consumer classes, UI component names. Search for the user-visible text from the ticket |
| Where a value is computed | `git grep` the field, column or JSON key, and its writers (`=`, `update`, `set`, `save`) |
| Who calls a function | `git grep -n "name("`, plus dynamic dispatch and string references |
| Why code is the way it is | `git log -L`, `git blame`, the MR or PR of that commit, the ADRs |
| How the team does X | The closest similar feature; the AI guides; the tests of that feature |
| What could break | Callers, tests that cover the code, serializers or API schemas, background jobs, reports |
