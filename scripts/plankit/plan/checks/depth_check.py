"""DepthCheck: Part 1 is detailed enough to implement from: code snippets, and evidence that backs the claims."""
from ..document.part_words import PartWords
from ..schema.limits import NARRATIVE, SECTION_WORDS
from ..schema.markdown import EVIDENCE_ID, FENCE, PATH_LINE
from ..schema.vocabulary import WEIGHED_TYPES
from .plan_check import PlanCheck


class DepthCheck(PlanCheck):
    def run(self, result):
        self._length(result)
        self._approach(result)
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
        """Narrative sections stay tight; Approach, options, evidence and todos have no cap."""
        for s in self.doc.sections():
            if s["key"] in NARRATIVE:
                n = PartWords.prose(s["body"])
                if n > SECTION_WORDS:
                    result.warn("%s has %d words of prose; tighten it under %d (say each thing once)" % (s["heading"], n, SECTION_WORDS))

    def _approach(self, result):
        """Part 1's Approach is the chosen option in full, not a summary."""
        s = self.doc.section("approach")
        if not s or self.doc.front.get("type") not in WEIGHED_TYPES:
            return
        if PartWords.prose(s["body"]) < 120 and not self._has_code("approach"):
            result.warn("Approach reads like a summary: write the chosen option in full (how it works step by step, "
                        "components, data and contracts, a code outline, errors and edge cases)")

    def _has_code(self, key):
        s = self.doc.section(key)
        return bool(s) and any(FENCE.match(l) for l in s["body"].split("\n"))
