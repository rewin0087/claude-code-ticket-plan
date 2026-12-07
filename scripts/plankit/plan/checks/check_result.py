"""CheckResult: the FAIL and WARN lines the checks collect."""


class CheckResult(object):
    def __init__(self):
        self.fails, self.warns = [], []

    def fail(self, message):
        self.fails.append(message)

    def warn(self, message):
        self.warns.append(message)

    @property
    def ok(self):
        return not self.fails

    def report(self):
        out = ["FAIL  %s" % f for f in self.fails] + ["WARN  %s" % w for w in self.warns]
        return "\n".join(out) if out else "OK    every section present, todos well formed, nothing to fix"
