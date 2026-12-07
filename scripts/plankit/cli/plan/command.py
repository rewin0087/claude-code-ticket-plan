"""Command: the base of every plan.py subcommand. run() prints the result and returns the exit code."""


class Command(object):
    def __init__(self, ctx):
        self.ctx = ctx
        self.args = ctx.args

    def run(self):
        raise NotImplementedError
