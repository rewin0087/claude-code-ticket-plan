"""The help text plan.py prints."""

USAGE = """Manage /ticket-plan plan files in .plans/.

  plan.py new <ticket> --title T --type bugfix|refactor|feature|task|cleanup   create .plans/<ticket>-<slug>.md
  plan.py find <ticket>                       where the plan is, its status, comments and open questions
  plan.py feedback <ticket>                   the developer's '>>' comments and the open questions
  plan.py options <ticket>                    the approach options, their verdicts and the decision
  plan.py check <ticket> --stage draft|refine|approve [--allow-open]
  plan.py stamp <ticket> --status draft|refined [--note N] [--no-bump]   version, date and revision log
  plan.py rename <ticket> --title T           new title -> new file name (and front matter title)
  plan.py review <ticket> [--no-open]         write and open the review page: the whole plan, to comment on and approve
  plan.py approve <ticket> [--allow-open] [--no-copy] [--part both|summary|ticket] [--no-review] [--no-open]
                                              final check, mark approved, copy Part 3 + Part 2, open the page pre-approved
  plan.py summary <ticket> [--part summary|ticket|both] [--copy]   print (and copy) Part 3 / Part 2
  plan.py list                                every plan, newest first

implementing an approved plan:
  plan.py start <ticket> [--any-branch] [--allow-dirty]   start or resume; records the base commit
  plan.py tick <ticket> T3 [--note N]         tick a todo off and log it
  plan.py halt <ticket> --reason R [--todo T3]   record why implementation stopped
  plan.py note <ticket> --kind deviation|verify|decision|note --text T [--todo T3]
  plan.py finish <ticket> [--partial] [--note N]   end the run (implemented when every todo is done)
  plan.py progress <ticket>                   run, base, todos and suggestions
  plan.py suggestions <ticket>                the report's suggestions: approved, applied, pending
  plan.py ticket                              the ticket id in the current branch name, if any

<ticket> is 123, #123, ABC-123 or an issue URL. Every command takes --repo DIR (default: current).
"""
