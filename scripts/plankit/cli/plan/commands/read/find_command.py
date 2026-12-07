"""plan.py find <ticket>: where the plan is, its status, options, comments and open questions."""
from ...command import Command


class FindCommand(Command):
    def run(self):
        d = self.ctx.store.find(self.ctx.ticket())
        if not d:
            print("NONE    no plan for %s yet" % self.ctx.ticket())
            return 1
        s = d.summary()
        print("PLAN    %s  v%s %s (%s)  updated %s" % (self.ctx.rel(d.path), s["version"], s["status"], s["type"], s["updated"]))
        print("TITLE   %s" % s["title"])
        print("BRANCH  %s" % s["branch"])
        print("OPTIONS %d weighed, decision: %s" % (s["options"], s["decision"] or "none yet"))
        print("OPEN    %d '>>' comment(s), %d open question(s)" % (s["comments"], len(d.open_questions())))
        return 0
