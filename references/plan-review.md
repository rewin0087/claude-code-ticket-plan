# The plan review page

`/ticket-plan report <ticket>` and `/ticket-plan approve <ticket>` write the same page for the plan's
current version:

```text
.plans/reports/<ticket>-plan-v<N>.html
```

It is the whole plan, rendered: every part, every section, the options table, the todos with their
code sketches, the logs. Nothing is summarised away. One page per version, so the page you comment
on always matches the plan you approve.

| Built by | Status | The page starts at |
|---|---|---|
| `report` (`plan.py review`) | draft or refined | No decision yet: **Approve** or **Request changes** |
| `approve` (`plan.py approve`) | approved | **Keep approved** is pre-selected; **Withdraw approval** is one click away |

A run that's implementing or implemented shows as approved too.

## What the developer can do on it

- **Comment on any block.** Hover a paragraph, list item, todo, table row or code block and click
  **+** in the gutter, or **Comment** on a section's header. Each comment is a **Change**, a
  **Question** or a **Note**. In Open questions, comments start as Questions.
- **Choose an approach option.** Every `### C · Name` option in Approach options has a **Choose C**
  button, unless it's already the chosen one.
- **Write an overall comment** about the plan as a whole.
- **Decide**, then **Copy command** (or press `c`) and paste it into Claude Code.

Comments are saved in the browser for that version only. They're never written to the plan by the
page itself.

## The command it builds

| Status | Decision | Comments? | Command |
|---|---|---|---|
| not approved | Approve | no | `/ticket-plan approve <ticket>` |
| not approved | Approve | yes | `/ticket-plan refine <ticket> --approve` + the feedback |
| not approved | Request changes, or none | yes | `/ticket-plan refine <ticket>` + the feedback |
| approved | Keep approved | no | `/ticket-plan implement <ticket>` |
| approved | Keep approved | yes | `/ticket-plan refine <ticket> --approve` + the feedback |
| approved | Withdraw approval | yes (required) | `/ticket-plan refine <ticket>` + `Approval withdrawn: ...` + the feedback |

The feedback, under the command:

```text
/ticket-plan refine 482 --approve
From the plan review page (v2, approved):
>> choose C
>> [Approach options › Meets R1-R4 · Partly: input still lost (R2)] change: A keeps R2 too if we reassign first
>> [Todos › T1 · Failing specs for the bug (spec/services/orders/create_spec.rb):…] question: one spec file or two?
>> [Caveats] note: mention the row lock on orders
Overall: looks right; keep the diff small
```

- `>> [<Section> › <quote>] <kind>: <text>` is one comment. The quote is the start of the block it's
  on, as plain text. `[<Section>]` alone is a comment on the whole section. Line breaks in a comment
  become ` / `.
- `>> choose C` is the developer choosing option C.
- `Overall:` is the overall comment.
- `Approval withdrawn: refine the plan; don't approve it yet.` appears when the developer withdrew it.

## How refine handles it

1. Check the version. If the plan is newer than `vN` (it was refined since), find each quoted block
   anyway. If a quote is gone, apply the comment to the closest match and say so.
2. Treat each line as a `>>` comment at the quoted block. Every rule for `>>` comments applies: verify
   it against the code, apply it or answer it, never paste it in blindly.
   - **change:** apply it, or keep the plan and explain why, with evidence.
   - **question:** answer it in the plan, where it belongs (often Open questions or the section it's
     on), and in the chat.
   - **note:** apply it if it's right; otherwise leave it.
   - **choose C:** follow [approach-options.md](approach-options.md#in-refine-the-developer-shapes-the-approach).
3. Update Part 1, then Parts 2 and 3. Check, then stamp `refined`.
4. With `--approve`: if every comment was applied or answered without needing the developer, go on
   to approve mode. That writes a new page, pre-approved, for the new version. Otherwise stop and ask.
   Never approve when the text says the approval was withdrawn.

A refined plan is not approved, so `implement` refuses it until it's approved again.
