"""Which Command class runs each plan.py subcommand."""
from .commands.read.check_command import CheckCommand
from .commands.read.feedback_command import FeedbackCommand
from .commands.read.find_command import FindCommand
from .commands.read.list_command import ListCommand
from .commands.read.options_command import OptionsCommand
from .commands.read.summary_command import SummaryCommand
from .commands.read.ticket_command import TicketCommand
from .commands.write.approve_command import ApproveCommand
from .commands.write.new_command import NewCommand
from .commands.write.rename_command import RenameCommand
from .commands.write.stamp_command import StampCommand

COMMANDS = {
    "new": NewCommand, "stamp": StampCommand, "rename": RenameCommand, "approve": ApproveCommand,
    "find": FindCommand, "feedback": FeedbackCommand, "options": OptionsCommand, "check": CheckCommand,
    "summary": SummaryCommand, "list": ListCommand, "ticket": TicketCommand,
}
