"""FrontMatterCheck: the front matter is there, filled in, and uses known types and statuses."""
from ..schema.vocabulary import REQUIRED_FRONT_KEYS, STATUSES, TYPES
from .plan_check import PlanCheck


class FrontMatterCheck(PlanCheck):
    def run(self, result):
        f = self.doc.front
        if not f:
            result.fail("front matter missing: start the file with --- ticket/title/type/status/version/branch ---")
            return
        for key in REQUIRED_FRONT_KEYS:
            if not f.get(key):
                result.fail("front matter: '%s' is empty" % key)
        if f.get("type") and f["type"] not in TYPES:
            result.fail("front matter: type '%s' is not one of %s" % (f["type"], ", ".join(TYPES)))
        if f.get("status") and f["status"] not in STATUSES:
            result.fail("front matter: status '%s' is not one of %s" % (f["status"], ", ".join(STATUSES)))
        if f.get("version") and not f["version"].isdigit():
            result.fail("front matter: version '%s' is not a number" % f["version"])
        if self.ticket and f.get("ticket") and f["ticket"].lstrip("#").upper() != self.ticket.upper():
            result.fail("front matter: ticket '%s' does not match %s" % (f["ticket"], self.ticket))
