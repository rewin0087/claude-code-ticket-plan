"""PlanDocument: one plan file: its front matter, its sections and the developer's '>>' comments.

The parts live in their own classes (FrontMatter, SectionReader, Feedback, ApproachOptions, TodoList,
RequirementList, ImplementationLog, RevisionLog);
this class holds the text and gives the rest of plankit one place to ask.
"""
import os

from ...core.errors import PlanError
from .approach_options import ApproachOptions
from .feedback import Feedback
from .front_matter import FrontMatter
from .implementation_log import ImplementationLog
from .requirement_list import RequirementList
from .revision_log import RevisionLog
from .section_reader import SectionReader
from .todo_list import TodoList


class PlanDocument(object):
    def __init__(self, path):
        self.path = path
        if not os.path.exists(path):
            raise PlanError("no plan at %s" % path)
        with open(path) as fh:
            self._text = fh.read()
        self.front, self.body_start = FrontMatter.parse(self._text)

    # ---- text ------------------------------------------------------------------------------------
    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        self._text = value
        self.front, self.body_start = FrontMatter.parse(value)

    def lines(self):
        return self._text.split("\n")

    def save(self):
        with open(self.path, "w") as fh:
            fh.write(self._text if self._text.endswith("\n") else self._text + "\n")

    # ---- front matter and title ------------------------------------------------------------------
    def set_front(self, **updates):
        front = dict(self.front)
        front.update({k: ("" if v is None else str(v)) for k, v in updates.items()})
        body = self.lines()[self.body_start:] if self.body_start else self.lines()
        self.text = "\n".join(FrontMatter.render(front) + body)

    def title_line(self):
        return next((l[2:].strip() for l in self.lines()[self.body_start:] if l.startswith("# ")), "")

    def set_title_line(self, heading):
        lines = self.lines()
        for i, l in enumerate(lines[self.body_start:], self.body_start):
            if l.startswith("# "):
                lines[i] = "# " + heading
                break
        self.text = "\n".join(lines)

    # ---- sections and their parts ----------------------------------------------------------------
    def sections(self):
        return SectionReader.read(self.lines(), self.body_start)

    def section(self, key):
        return next((s for s in self.sections() if s["key"] == key), None)

    def comments(self):
        return Feedback(self).comments()

    def open_questions(self):
        return Feedback(self).open_questions()

    def options(self):
        return ApproachOptions(self).options()

    def decision(self):
        return ApproachOptions(self).decision()

    def todos(self):
        return TodoList(self)

    def requirements(self):
        return RequirementList(self).items()

    def implementation(self):
        return ImplementationLog(self)

    def append_log(self, version, note):
        RevisionLog(self).append(version, note)

    # ---- overview ------------------------------------------------------------------------------------
    def summary(self):
        return {"file": os.path.relpath(self.path, os.path.dirname(os.path.dirname(self.path))),
                "ticket": self.front.get("ticket", "?"), "title": self.front.get("title") or self.title_line(),
                "type": self.front.get("type", "?"), "status": self.front.get("status", "?"),
                "version": self.front.get("version", "?"), "updated": self.front.get("updated", ""),
                "branch": self.front.get("branch", ""), "comments": len(self.comments()),
                "options": len(self.options()), "decision": (self.decision() or {}).get("id", "")}
