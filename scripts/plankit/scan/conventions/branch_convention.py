"""BranchConvention: how this team names branches, learned from the existing branch names.

  fix/112-refactor-invoice-operator   -> <prefix>/<ticket>-<slug>
  feature/ABC-42_add_refunds          -> <prefix>/<ticket>_<slug>
  ab/refund-limits                    -> <initials>/<slug>
"""
import re
from collections import Counter

from ..catalog.git_naming import BRANCH_TICKET, PERMANENT_BRANCH, TYPE_WORDS


class BranchConvention(object):
    def __init__(self, names):
        self.names = [n for n in names if not PERMANENT_BRANCH.match(n)]

    def as_dict(self):
        if not self.names:
            return {"sample": 0, "pattern": None, "prefixes": [], "examples": []}
        slash = sum(1 for n in self.names if "/" in n)
        prefix_sep = "/" if slash * 2 >= len(self.names) else "-"
        prefixes = Counter()
        positions = Counter()
        word_sep = Counter()
        ticket_case = Counter()
        for n in self.names:
            prefix, rest = self._split(n, prefix_sep)
            if prefix:
                prefixes[prefix] += 1
            m = BRANCH_TICKET.search(rest)
            if not m:
                positions["none"] += 1
            elif m.start() == 0:
                positions["start"] += 1
            elif m.end() == len(rest):
                positions["end"] += 1
            else:
                positions["middle"] += 1
            if m:
                ticket_case["key" if re.match(r"#?[A-Z]", m.group(1)) else "number"] += 1
            body = BRANCH_TICKET.sub("", rest)
            word_sep["_" if body.count("_") > body.count("-") else "-"] += 1
        typed = [(p, c) for p, c in prefixes.most_common() if p.lower() in TYPE_WORDS]
        people = [(p, c) for p, c in prefixes.most_common() if p.lower() not in TYPE_WORDS]
        position = positions.most_common(1)[0][0]
        sep = word_sep.most_common(1)[0][0]
        prefix_kind = "type" if sum(c for _, c in typed) >= sum(c for _, c in people) else "owner"
        has_prefix = sum(prefixes.values()) * 2 >= len(self.names)
        pattern = self._pattern(has_prefix, prefix_kind, prefix_sep, position, sep)
        return {
            "sample": len(self.names),
            "pattern": pattern,
            "prefix_separator": prefix_sep if has_prefix else None,
            "prefix_kind": prefix_kind if has_prefix else None,
            "prefixes": [{"prefix": p, "count": c} for p, c in (typed if prefix_kind == "type" else prefixes.most_common())[:10]],
            "ticket_position": position,
            "ticket_style": ticket_case.most_common(1)[0][0] if ticket_case else None,
            "word_separator": sep,
            "examples": self.names[:8],
        }

    @staticmethod
    def _split(name, prefix_sep):
        if prefix_sep == "/" and "/" in name:
            head, rest = name.split("/", 1)
            return head, rest
        head = name.split("-", 1)[0]
        if prefix_sep == "-" and head.lower() in TYPE_WORDS and "-" in name:
            return head, name.split("-", 1)[1]
        return "", name

    @staticmethod
    def _pattern(has_prefix, prefix_kind, prefix_sep, position, sep):
        head = ("<type>" if prefix_kind == "type" else "<owner>") + prefix_sep if has_prefix else ""
        body = {"start": "<ticket>%s<slug>" % sep, "end": "<slug>%s<ticket>" % sep,
                "middle": "<slug>%s<ticket>%s<slug>" % (sep, sep), "none": "<slug>"}[position]
        return head + body
