"""PlanCheck: the base of every check. Subclasses read self.doc and report to the CheckResult."""


class PlanCheck(object):
    def __init__(self, doc, stage, ticket=None, allow_open=False):
        self.doc, self.stage, self.ticket, self.allow_open = doc, stage, ticket, allow_open

    @property
    def approving(self):
        return self.stage == "approve"

    def run(self, result):
        raise NotImplementedError
