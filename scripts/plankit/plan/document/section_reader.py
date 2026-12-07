"""SectionReader: split a plan's body into its '## ' sections, ignoring headings inside code fences."""
from ..schema.markdown import FENCE
from ..schema.section_names import SectionNames


class SectionReader(object):
    @staticmethod
    def read(lines, body_start):
        """[{key, heading, line (1-based), body}] for every '## ' heading outside code fences."""
        out, fenced, current = [], False, None
        for i, line in enumerate(lines):
            if i < body_start:
                continue
            if FENCE.match(line):
                fenced = not fenced
            if not fenced and line.startswith("## "):
                current = {"key": SectionNames.key_of(line[3:]), "heading": line[3:].strip(), "line": i + 1, "body": []}
                out.append(current)
            elif current is not None:
                current["body"].append(line)
        for s in out:
            s["body"] = "\n".join(s["body"]).strip()
        return out
