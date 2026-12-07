"""Slug: a plan title -> 'keep-whole-order-on-validation-errors' for file and branch names."""
import re
import unicodedata

from .words import FILLER


class Slug(object):
    @staticmethod
    def of(title, max_len=60, ticket=None):
        text = unicodedata.normalize("NFKD", title or "").encode("ascii", "ignore").decode("ascii").lower()
        if ticket:
            text = re.sub(r"^\s*#?%s\b[\s:._-]*" % re.escape(ticket.lower()), "", text)
        words = [w for w in re.split(r"[^a-z0-9]+", text) if w]
        if len("-".join(words)) > max_len:
            words = [w for w in words if w not in FILLER] or words
        out = ""
        for w in words:
            if len(out) + len(w) + (1 if out else 0) > max_len:
                break
            out = (out + "-" + w) if out else w
        return out or "plan"
