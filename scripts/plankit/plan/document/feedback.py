"""Feedback: what the developer left in the plan: '>>' comments and unanswered open questions."""
from ..schema.markdown import COMMENT, FENCE, OPEN_QUESTION


class Feedback(object):
    def __init__(self, doc):
        self.doc = doc

    def comments(self):
        """'>> text' lines outside code fences: [{line, section, text}]."""
        out, fenced, section = [], False, None
        for i, line in enumerate(self.doc.lines()):
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            if line.startswith("## "):
                section = line[3:].strip()
            m = COMMENT.match(line)
            if m and m.group(1).strip():
                out.append({"line": i + 1, "section": section or "(top)", "text": m.group(1).strip()})
        return out

    def open_questions(self):
        q = self.doc.section("questions")
        if not q:
            return []
        return [l.strip()[6:].strip() for l in q["body"].split("\n") if l.strip().startswith(OPEN_QUESTION)]
