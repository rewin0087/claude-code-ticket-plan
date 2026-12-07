"""plan.py suggestions <ticket>: the report's suggestions: which the developer approved, and which became todos."""
from ...command import Command


class SuggestionsCommand(Command):
    def run(self):
        d = self.ctx.doc()
        sug = d.implementation().suggestions()
        if not sug:
            print("NONE    no suggestions from an implementation report yet")
            return 0
        for s in sug:
            state = "APPLIED  -> %s" % s["applied"] if s["applied"] else ("APPROVED (apply with refine)" if s["approved"] else "open")
            print("%-4s run %d  %-30s %s" % (s["id"], s["run"], state, s["text"][:90]))
        pending = [s["id"] for s in sug if s["approved"] and not s["applied"]]
        print("PENDING %s" % (", ".join(pending) if pending else "none"))
        return 0
