"""ContentCheck: no local paths, secrets or template placeholders anywhere in the plan."""
from ..schema.safety import LOCAL_PATH, PLACEHOLDER, SECRET
from .plan_check import PlanCheck


class ContentCheck(PlanCheck):
    def run(self, result):
        text = self.doc.text
        for rx, label in ((LOCAL_PATH, "local absolute path"), (SECRET, "secret-looking value")):
            m = rx.search(text)
            if m:
                result.fail("%s in the plan (line %d): remove it" % (label, self._line(text, m)))
        m = PLACEHOLDER.search(text)
        if m:
            result.fail("template placeholder left in (line %d)" % self._line(text, m))

    @staticmethod
    def _line(text, match):
        return text[:match.start()].count("\n") + 1
