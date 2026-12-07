"""ApproachOptions: the options weighed in 'Approach options', their verdicts, and the decision."""
from ..schema.markdown import DECISION, DECISION_ID, FIELD, LINK, OPTION_HEADING


class ApproachOptions(object):
    def __init__(self, doc):
        self.doc = doc

    def options(self):
        """[{id, name, verdict, source, refs}] for every '### A · Name' option."""
        s = self.doc.section("options")
        if not s:
            return []
        out, current = [], None
        for line in s["body"].split("\n"):
            m = OPTION_HEADING.match(line)
            if m:
                current = {"id": m.group(1).upper(), "name": m.group(2).strip(), "verdict": "", "source": "", "refs": 0}
                out.append(current)
                continue
            if current is None:
                continue
            self._read_field(line, current)
            current["refs"] += len(LINK.findall(line))
        return out

    @staticmethod
    def _read_field(line, option):
        f = FIELD.match(line)
        if f and f.group(1).lower() in ("verdict", "source"):
            option[f.group(1).lower()] = f.group(2).strip()

    def decision(self):
        """{'id', 'text'} from the '**Decision:** B · ...' line, or None."""
        s = self.doc.section("options")
        m = DECISION.search(s["body"]) if s else None
        if not m:
            return None
        text = m.group(1).strip()
        ident = DECISION_ID.match(text)
        return {"id": ident.group(1).upper() if ident else "", "text": text}
