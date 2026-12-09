"""plan.py review <ticket> [--no-open]: write the plan's review page and open it. The plan itself is not changed."""
from ...command import Command
from ...review_publisher import ReviewPublisher


class ReviewCommand(Command):
    def run(self):
        d = self.ctx.doc()
        ReviewPublisher(self.ctx).publish(d, open_browser=not self.args.no_open)
        n, q = len(d.comments()), len(d.open_questions())
        print("OPEN    %d '>>' comment(s) · %d open question(s) in the plan" % (n, q))
        return 0
