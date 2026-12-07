"""The help text plan.py prints."""

USAGE = """Manage /ticket-plan plan files in .plans/.

  plan.py new <ticket> --title T --type bugfix|refactor|feature|task|cleanup   create .plans/<ticket>-<slug>.md
  plan.py find <ticket>                       where the plan is, its status, comments and open questions
  plan.py feedback <ticket>                   the developer's '>>' comments and the open questions
  plan.py options <ticket>                    the approach options, their verdicts and the decision
  plan.py check <ticket> --stage draft|refine|approve [--allow-open]
  plan.py stamp <ticket> --status draft|refined [--note N] [--no-bump]   version, date and revision log
  plan.py rename <ticket> --title T           new title -> new file name (and front matter title)
  plan.py approve <ticket> [--allow-open] [--no-copy]   final check, mark approved, copy the ticket summary
  plan.py summary <ticket> [--copy]           print (and copy) the Ticket summary section
  plan.py list                                every plan, newest first
  plan.py ticket                              the ticket id in the current branch name, if any

<ticket> is 123, #123, ABC-123 or an issue URL. Every command takes --repo DIR (default: current).
"""
