"""FeedbackCheck: '>>' comments and open questions: warnings while drafting, blockers on approval."""
from .plan_check import PlanCheck


class FeedbackCheck(PlanCheck):
    def run(self, result):
        comments = self.doc.comments()
        questions = self.doc.open_questions()
        if not self.approving:
            if comments:
                result.warn("%d '>>' comment(s) still in the plan: answer each, then remove it" % len(comments))
            return
        if comments:
            result.fail("%d open '>>' comment(s): resolve them with refine first (line %s)" %
                        (len(comments), ", ".join(str(c["line"]) for c in comments[:6])))
        if questions and self.allow_open:
            result.warn("%d open question(s) left open on purpose (--allow-open)" % len(questions))
        elif questions:
            result.fail("%d unanswered open question(s): answer them, or pass --allow-open" % len(questions))
