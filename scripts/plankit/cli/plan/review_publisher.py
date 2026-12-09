"""ReviewPublisher: build a plan's review page, print where it is, and open it in the browser."""
from ...report.output.browser import Browser
from ...review.plan_review import PlanReview


class ReviewPublisher(object):
    def __init__(self, ctx):
        self.ctx = ctx

    def publish(self, doc, open_browser=True):
        out = PlanReview(self.ctx.root, self.ctx.git, doc).build()
        print("REVIEW  %s  (v%d %s)" % (out["rel"], out["version"], out["status"]))
        print("URL     %s" % Browser.url(out["path"]))
        if open_browser and Browser.open(out["path"]) is False:
            print("OPEN    could not open a browser: open the URL above")
        return out
