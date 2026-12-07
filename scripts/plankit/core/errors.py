"""PlanError: the one error type the CLIs show to the user."""


class PlanError(Exception):
    """A user-facing error: the CLIs print it without a traceback."""
