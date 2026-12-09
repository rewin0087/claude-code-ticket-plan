"""PlanOutline: a plan's body as its parts and their sections, in file order, for the review page.

The first '# ' line is the plan's title. Every later '# ' heading outside a code fence opens a part
('# Part 1 · Implementation plan', '# Logs'); every '## ' heading opens a section in the current part.
Text between the title and the first heading is the intro.
"""
from ..plan.schema.markdown import FENCE
from ..plan.schema.section_names import SectionNames
from ..plan.naming.slug import Slug


class PlanOutline(object):
    @staticmethod
    def of(doc):
        """-> {intro, parts: [{title, sections: [{id, key, heading, line (1-based), body}]}]}"""
        intro, parts, part, section, fenced, titled, ids = [], [], None, None, False, False, set()
        lines = doc.lines()
        for i in range(doc.body_start or 0, len(lines)):
            line = lines[i]
            if FENCE.match(line):
                fenced = not fenced
            elif not fenced and line.startswith("# "):
                if titled:
                    part, section = {"title": line[2:].strip(), "sections": []}, None
                    parts.append(part)
                titled = True
                continue
            elif not fenced and line.startswith("## "):
                if part is None:
                    part = {"title": "Plan", "sections": []}
                    parts.append(part)
                heading = line[3:].strip()
                key = SectionNames.key_of(heading)
                section = {"id": PlanOutline._unique(key or Slug.of(heading) or "section", ids), "key": key,
                           "heading": heading, "line": i + 1, "body": []}
                part["sections"].append(section)
                continue
            if section is not None:
                section["body"].append(line)
            elif part is None:
                intro.append(line)
        for p in parts:
            for s in p["sections"]:
                s["body"] = "\n".join(s["body"]).strip("\n")
        return {"intro": "\n".join(intro).strip(), "parts": parts}

    @staticmethod
    def _unique(base, ids):
        name, n = base, 2
        while name in ids:
            name, n = "%s-%d" % (base, n), n + 1
        ids.add(name)
        return name
