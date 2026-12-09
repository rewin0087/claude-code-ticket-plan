"""Which Command class runs each plan.py subcommand."""
from .commands.implement.finish_command import FinishCommand
from .commands.implement.halt_command import HaltCommand
from .commands.implement.note_command import NoteCommand
from .commands.implement.progress_command import ProgressCommand
from .commands.implement.start_command import StartCommand
from .commands.implement.suggestions_command import SuggestionsCommand
from .commands.implement.tick_command import TickCommand
from .commands.read.check_command import CheckCommand
from .commands.read.feedback_command import FeedbackCommand
from .commands.read.find_command import FindCommand
from .commands.read.list_command import ListCommand
from .commands.read.options_command import OptionsCommand
from .commands.read.review_command import ReviewCommand
from .commands.read.summary_command import SummaryCommand
from .commands.read.ticket_command import TicketCommand
from .commands.write.approve_command import ApproveCommand
from .commands.write.new_command import NewCommand
from .commands.write.rename_command import RenameCommand
from .commands.write.stamp_command import StampCommand

COMMANDS = {
    "new": NewCommand, "stamp": StampCommand, "rename": RenameCommand, "approve": ApproveCommand,
    "find": FindCommand, "feedback": FeedbackCommand, "options": OptionsCommand, "check": CheckCommand,
    "summary": SummaryCommand, "list": ListCommand, "ticket": TicketCommand, "review": ReviewCommand,
    "start": StartCommand, "tick": TickCommand, "halt": HaltCommand, "note": NoteCommand, "finish": FinishCommand,
    "progress": ProgressCommand, "suggestions": SuggestionsCommand,
}
