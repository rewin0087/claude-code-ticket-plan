"""RequirementList: the plan's R1, R2... requirements, by id."""
from ..schema.markdown import REQUIREMENT


class RequirementList(object):
    def __init__(self, doc):
        self.doc = doc

    def items(self):
        """[{id, text}] in plan order; the first definition of an id wins."""
        s = self.doc.section("requirements")
        if not s:
            return []
        out, seen = [], set()
        for line in s["body"].split("\n"):
            m = REQUIREMENT.match(line)
            if m and m.group(1).upper() not in seen:
                seen.add(m.group(1).upper())
                out.append({"id": m.group(1).upper(), "text": m.group(2).strip()})
        return out
