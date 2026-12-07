"""plan.py progress <ticket>: the implementation status: run, base, every todo, and the report's suggestions."""
from ...command import Command


class ProgressCommand(Command):
    def run(self):
        d = self.ctx.doc()
        todos, log = d.todos().items(), d.implementation()
        done = [t for t in todos if t["done"]]
        print("PLAN    %s  v%s %s" % (self.ctx.rel(d.path), d.front.get("version", "?"), d.front.get("status", "?")))
        print("RUNS    %d%s" % (log.runs(), "  base %s" % d.front["base"][:12] if d.front.get("base") else ""))
        print("TODOS   %d of %d done" % (len(done), len(todos)))
        for t in todos:
            print("  [%s] %s · %s" % ("x" if t["done"] else " ", t["id"], t["title"]))
        sug = log.suggestions()
        if sug:
            print("SUGGEST %d from reports: %d approved, %d applied" % (len(sug), sum(1 for s in sug if s["approved"]),
                                                                     sum(1 for s in sug if s["applied"])))
        return 0
