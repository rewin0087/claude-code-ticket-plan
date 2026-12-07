"""FrontMatter: the '---' block at the top of a plan: parse it, and write it back in a stable key order."""
from ..schema.markdown import FRONT_LINE, NEEDS_QUOTES
from ..schema.vocabulary import FRONT_KEYS


class FrontMatter(object):
    @staticmethod
    def parse(text):
        """-> (dict of values, index of the first body line); ({}, 0) when there is no front matter."""
        lines = text.split("\n")
        if not lines or lines[0].strip() != "---":
            return {}, 0
        front = {}
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                return front, i + 1
            m = FRONT_LINE.match(line)
            if m:
                front[m.group(1)] = m.group(2).strip().strip('"').strip("'")
        return {}, 0

    @staticmethod
    def render(front):
        """-> the block's lines, known keys first in their usual order."""
        keys = [k for k in FRONT_KEYS if k in front] + [k for k in front if k not in FRONT_KEYS]
        return ["---"] + ["%s: %s" % (k, FrontMatter.quote(front[k])) for k in keys] + ["---"]

    @staticmethod
    def quote(value):
        return '"%s"' % value.replace('"', "'") if NEEDS_QUOTES.search(value) else value
