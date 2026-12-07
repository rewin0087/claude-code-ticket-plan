"""plan.py options <ticket>: the approach options, their verdicts and the decision."""
from ...command import Command


class OptionsCommand(Command):
    def run(self):
        d = self.ctx.doc()
        opts, decision = d.options(), d.decision()
        print("PLAN    %s  v%s %s" % (self.ctx.rel(d.path), d.front.get("version", "?"), d.front.get("status", "?")))
        if not opts:
            print("NONE    no '### A · Name' options in Approach options")
        for o in opts:
            print("OPTION  %s  %-44s %s%s%s" % (o["id"], o["name"][:44], o["verdict"][:60] or "(no verdict)",
                                              "  [%s]" % o["source"] if o["source"] else "",
                                              "  %d ref(s)" % o["refs"] if o["refs"] else ""))
        print("DECISION %s" % (decision["text"] if decision else "none yet"))
        return 0 if decision else 1
