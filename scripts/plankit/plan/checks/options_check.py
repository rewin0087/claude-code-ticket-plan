"""OptionsCheck: approach options are lettered, each has a verdict, and the Decision names one of them."""
from ..schema.markdown import NO_REFERENCE
from ..schema.vocabulary import WEIGHED_TYPES
from .plan_check import PlanCheck


class OptionsCheck(PlanCheck):
    def run(self, result):
        s = self.doc.section("options")
        plan_type = self.doc.front.get("type")
        if not s or not s["body"] or s["body"].strip().rstrip(".").lower() == "none":
            if s and plan_type in WEIGHED_TYPES:
                result.warn("Approach options: none weighed; a %s usually has more than one way to do it" % plan_type)
            return
        options, decision = self.doc.options(), self.doc.decision()
        ids = [o["id"] for o in options]
        self._count(result, options, plan_type)
        self._ids(result, ids)
        self._decision(result, options, ids, decision)
        self._verdicts(result, options, ids, decision)
        if options and not any(o["refs"] for o in options) and NO_REFERENCE not in s["body"].lower():
            result.warn("Approach options: no external reference links; add one per option where docs or a known "
                        "pattern back it, or say 'No external reference needed' and why")

    @staticmethod
    def _count(result, options, plan_type):
        if not options:
            result.warn("Approach options: no '### A · Name' options found")
        elif len(options) < 2 and plan_type in WEIGHED_TYPES:
            result.warn("Approach options: only one option; say in the Decision why no other was worth weighing")

    @staticmethod
    def _ids(result, ids):
        dupes = sorted(set(i for i in ids if ids.count(i) > 1))
        if dupes:
            result.fail("Approach options: option id used twice: %s" % ", ".join(dupes))

    def _decision(self, result, options, ids, decision):
        if not decision:
            msg = "Approach options: no '**Decision:** <id> · <name>: why' line"
            (result.fail if self.approving else result.warn)(msg)
        elif options and decision["id"] not in ids:
            result.fail("Approach options: the Decision names '%s', which is not one of the options (%s)" %
                        (decision["id"] or decision["text"][:20], ", ".join(ids)))

    @staticmethod
    def _verdicts(result, options, ids, decision):
        chosen = [o["id"] for o in options if o["verdict"].lower().startswith("chosen")]
        if options and decision and decision["id"] in ids and chosen != [decision["id"]]:
            result.warn("Approach options: mark exactly the decided option '**Verdict:** Chosen' (now: %s)" %
                        (", ".join(chosen) or "none"))
        missing = [o["id"] for o in options if not o["verdict"]]
        if missing:
            result.warn("Approach options: no '**Verdict:**' on %s" % ", ".join(missing))
