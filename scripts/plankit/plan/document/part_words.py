"""PartWords: how many words each part of the plan has (Part 1, 2 and 3), to keep them in proportion."""
import re

from ..schema.sections import PART_OF


class PartWords(object):
    @staticmethod
    def of(doc):
        counts = {}
        for s in doc.sections():
            if s["key"] in PART_OF:
                part = PART_OF[s["key"]] + 1
                counts[part] = counts.get(part, 0) + len(re.findall(r"\S+", s["body"]))
        return counts
