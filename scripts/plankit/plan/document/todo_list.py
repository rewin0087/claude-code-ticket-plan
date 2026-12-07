"""TodoList: the plan's '- [ ] **T1 · Title**' todos: read them, and tick one off when it's implemented."""
from ...core.errors import PlanError
from ..schema.markdown import FENCE, TODO_ID


class TodoList(object):
    def __init__(self, doc):
        self.doc = doc

    def items(self):
        """[{id, title, done, line (1-based)}] in plan order."""
        s = self.doc.section("todos")
        if not s:
            return []
        out, fenced = [], False
        lines = self.doc.lines()
        end = self._section_end(s, lines)
        for i in range(s["line"], end):
            if FENCE.match(lines[i]):
                fenced = not fenced
            m = None if fenced else TODO_ID.match(lines[i])
            if m:
                out.append({"id": m.group(4).upper(), "title": m.group(5).strip(" ·:"), "done": m.group(2) != " ",
                            "line": i + 1, "body": self._body(lines, i, end)})
        return out

    @staticmethod
    def _body(lines, i, end):
        """The todo's line plus the indented lines under it (sub-bullets, wrapped text)."""
        body = [lines[i]]
        for j in range(i + 1, end):
            if lines[j].strip() and not lines[j].startswith((" ", "\t")):
                break
            if TODO_ID.match(lines[j]):
                break
            body.append(lines[j])
        return "\n".join(body).strip()

    def find(self, todo_id):
        found = [t for t in self.items() if t["id"] == todo_id.upper()]
        if not found:
            raise PlanError("no todo %s in the plan (todos: %s)" % (todo_id, ", ".join(t["id"] for t in self.items()) or "none"))
        return found[0]

    def tick(self, todo_id, done=True):
        """Set the todo's checkbox. -> the todo, as it was before."""
        todo = self.find(todo_id)
        lines = self.doc.lines()
        i = todo["line"] - 1
        box = TODO_ID.match(lines[i]).end(1)   # the character inside '[ ]'
        lines[i] = lines[i][:box] + ("x" if done else " ") + lines[i][box + 1:]
        self.doc.text = "\n".join(lines)
        return todo

    def open_items(self):
        return [t for t in self.items() if not t["done"]]

    def _section_end(self, s, lines):
        later = [x["line"] for x in self.doc.sections() if x["line"] > s["line"]]
        return (later[0] - 1) if later else len(lines)
