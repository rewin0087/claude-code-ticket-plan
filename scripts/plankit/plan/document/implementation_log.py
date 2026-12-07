"""ImplementationLog: the plan's '## Implementation log': one '### Run N' per implement run, what was done,
where it halted and why, and the suggestions from the run's report (ticked = approved to apply).

  ### Run 1 · 2026-12-07 · from `a1b2c3d` on `fix/482-...`
  - T1 done: failing specs for two invalid lines
  - Halted at T3: Orders::LineValidator doesn't exist (the plan assumed it did)
  - Report: .plans/reports/482-run1.html · coverage 92%

  **Suggestions** (tick the ones to apply, then run refine)
  - [ ] S1 · Extract LinePricing ... → T6
"""
import datetime

from ...core.errors import PlanError
from ..schema.markdown import APPLIED, IMPLEMENTATION_HEADING, RUN_HEADING, SUGGESTION, SUGGESTIONS_LABEL


class ImplementationLog(object):
    def __init__(self, doc):
        self.doc = doc

    # ---- reading -----------------------------------------------------------------------------------
    def runs(self):
        s = self.doc.section("implementation")
        if not s:
            return 0
        nums = [int(m.group(1)) for m in (RUN_HEADING.match(l) for l in s["body"].split("\n")) if m]
        return max(nums) if nums else 0

    def suggestions(self):
        """[{id, text, approved, applied (todo ids or ''), run, line}] from every run."""
        s = self.doc.section("implementation")
        if not s:
            return []
        out, run = [], 0
        for offset, line in enumerate(s["body"].split("\n")):
            r = RUN_HEADING.match(line)
            if r:
                run = int(r.group(1))
                continue
            m = SUGGESTION.match(line)
            if m:
                applied = APPLIED.search(m.group(5))
                out.append({"id": m.group(4).upper(), "text": APPLIED.sub("", m.group(5)).strip(" ·—-"),
                            "approved": m.group(2) != " ", "applied": applied.group(1) if applied else "", "run": run})
        return out

    # ---- writing ------------------------------------------------------------------------------------
    def start_run(self, base, branch):
        """Open '### Run N'. -> N."""
        n = self.runs() + 1
        self._append(["### Run %d · %s · from `%s` on `%s`" % (n, datetime.date.today().isoformat(), base[:9], branch or "?"), ""],
                     blank_before=True)
        return n

    def add(self, text):
        if not self.runs():
            raise PlanError("no implementation run yet: start one with 'plan.py start'")
        self._append(["- " + " ".join(text.split())])

    def add_suggestions(self, items):
        """items: [(id, line text)]. Skips ids already listed for this run."""
        run = self.runs()
        existing = set(s["id"] for s in self.suggestions() if s["run"] == run)
        new = [(i, t) for i, t in items if i not in existing]
        if not new:
            return 0
        block = [""] if not existing else []
        if not existing:
            block += [SUGGESTIONS_LABEL.replace("<ticket>", self.doc.front.get("ticket", "<ticket>")), ""]
        self._append(block + ["- [ ] %s · %s" % (i, " ".join(t.split())) for i, t in new])
        return len(new)

    # ---- the section ------------------------------------------------------------------------------
    def _append(self, new_lines, blank_before=False):
        """Add lines at the end of the Implementation log, creating it (before the Revision log) if needed."""
        lines = self.doc.lines()
        s = self.doc.section("implementation")
        if not s:
            at = self._insert_point(lines)
            lines[at:at] = [IMPLEMENTATION_HEADING, ""] + new_lines + [""]
            self.doc.text = "\n".join(lines)
            return
        end = len(lines)
        for x in self.doc.sections():
            if x["line"] > s["line"]:
                end = x["line"] - 1
                break
        while end > s["line"] and not lines[end - 1].strip():
            end -= 1
        if blank_before and end > s["line"]:
            new_lines = [""] + new_lines
        lines[end:end] = new_lines
        self.doc.text = "\n".join(lines)

    def _insert_point(self, lines):
        log = self.doc.section("log")
        if not log:
            return len(lines)
        return log["line"] - 1
