"""plan.py feedback <ticket>: the developer's '>>' comments and the open questions."""
from ...command import Command


class FeedbackCommand(Command):
    def run(self):
        d = self.ctx.doc()
        comments, questions = d.comments(), d.open_questions()
        pending = [s for s in d.implementation().suggestions() if s["approved"] and not s["applied"]]
        print("PLAN    %s  v%s %s" % (self.ctx.rel(d.path), d.front.get("version", "?"), d.front.get("status", "?")))
        if not comments and not questions and not pending:
            print("NONE    no '>>' comments and no open questions")
        for c in comments:
            print("COMMENT line %d [%s] %s" % (c["line"], c["section"], c["text"]))
        for q in questions:
            print("QUESTION %s" % q)
        for s in pending:
            print("SUGGESTION %s (run %d, approved): %s" % (s["id"], s["run"], s["text"]))
        return 0
