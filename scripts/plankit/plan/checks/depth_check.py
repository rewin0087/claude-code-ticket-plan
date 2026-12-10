"""DepthCheck: Part 1 is detailed enough to implement from: code snippets, and evidence that backs the claims."""
from ..document.part_words import PartWords
from ..schema.limits import PLAN_WORDS, SECTION_WORDS
from ..schema.markdown import EVIDENCE_ID, FENCE, PATH_LINE
from ..schema.sections import PART_OF
from ..schema.vocabulary import WEIGHED_TYPES
from .plan_check import PlanCheck


class DepthCheck(PlanCheck):
    def run(self, result):
        self._length(result)
        if self.doc.front.get("type") not in WEIGHED_TYPES:
            return
        code = [k for k in ("evidence", "approach", "todos") if self._has_code(k)]
        if not code:
            result.warn("Part 1 has no code snippets: show the code it relies on (Evidence) and sketch the change "
                        "(Approach or under the todos), so it can be implemented without guessing")
        ev = self.doc.section("evidence")
        if ev and ev["body"].strip().rstrip(".").lower() != "none":
            if not PATH_LINE.search(ev["body"]):
                result.warn("Evidence cites no path:line: point each item at the code it proves")
            cited = set()
            for k in ("cause", "findings", "options", "approach", "todos"):
                s = self.doc.section(k)
                cited |= set(EVIDENCE_ID.findall(s["body"])) if s else set()
            if not cited:
                result.warn("No section cites the evidence (E1, E2...): reference it where a claim depends on it")

    def _length(self, result):
        total = PartWords.of(self.doc).get(1, 0)
        if total > PLAN_WORDS:
            result.warn("Implementation plan (Part 1) has %d words of prose; keep it under %d: bullets, one fact per line, "
                        "say each thing once (code, schema and contracts don't count)" % (total, PLAN_WORDS))
        for s in self.doc.sections():
            if PART_OF.get(s["key"]) == 0 and s["key"] != "evidence":
                n = PartWords.prose(s["body"])
                if n > SECTION_WORDS:
                    result.warn("%s has %d words of prose; tighten it under %d" % (s["heading"], n, SECTION_WORDS))

    def _has_code(self, key):
        s = self.doc.section(key)
        return bool(s) and any(FENCE.match(l) for l in s["body"].split("\n"))
