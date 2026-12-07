"""SectionsCheck: every section is present, not empty, and in the usual order."""
from ..schema.section_names import SectionNames
from ..schema.sections import REQUIRED
from .plan_check import PlanCheck


class SectionsCheck(PlanCheck):
    def run(self, result):
        sections = self.doc.sections()
        found = {}
        for s in sections:
            if s["key"]:
                found.setdefault(s["key"], s)
        for key in REQUIRED:
            if key not in found:
                result.fail("section missing: '## %s'" % SectionNames.heading_of(key))
            elif key != "log" and not found[key]["body"]:
                result.fail("section empty: '## %s' (write 'None.' if there is nothing to say)" % found[key]["heading"])
        order = list(dict.fromkeys(s["key"] for s in sections if s["key"] in REQUIRED))
        if order != [k for k in REQUIRED if k in order]:
            result.warn("sections are not in the usual order: %s" % " > ".join(SectionNames.heading_of(k) for k in REQUIRED))
