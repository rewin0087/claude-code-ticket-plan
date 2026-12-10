"""PartWords: how many words of prose each part of the plan has (Part 1, 2 and 3), to keep them short and
in proportion. Fenced code blocks (contracts, schema, diagrams, sketches) don't count: detail there is wanted."""
import re

from ..schema.markdown import FENCE
from ..schema.sections import PART_OF


class PartWords(object):
    @staticmethod
    def of(doc):
        counts = {}
        for s in doc.sections():
            if s["key"] in PART_OF:
                part = PART_OF[s["key"]] + 1
                counts[part] = counts.get(part, 0) + PartWords.prose(s["body"])
        return counts

    @staticmethod
    def prose(body):
        words, fenced = 0, False
        for line in body.split("\n"):
            if FENCE.match(line):
                fenced = not fenced
            elif not fenced:
                words += len(re.findall(r"\S+", line))
        return words
