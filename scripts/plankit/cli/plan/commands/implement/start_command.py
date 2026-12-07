"""plan.py start <ticket> [--any-branch] [--allow-dirty]: start (or resume) implementing an approved plan.

Exit 4: not on the plan's branch. Exit 5: uncommitted changes before the first run. Both are for the
developer to decide; nothing is changed until they pass the matching flag (or fix it).
"""
from .....plan.lifecycle.implementation_run import ImplementationRun
from ...command import Command


class StartCommand(Command):
    def run(self):
        d = self.ctx.doc()
        impl = ImplementationRun(self.ctx.git)
        pre = impl.preflight(d)
        print("PLAN    %s  v%s %s" % (self.ctx.rel(d.path), d.front.get("version", "?"), pre["status"]))
        if not pre["branch_ok"] and not self.args.any_branch:
            print("BRANCH  on '%s', the plan's branch is '%s'" % (pre["current"] or "(detached)", pre["branch"]))
            print("HINT    git switch %s%s   (or pass --any-branch to implement here)" % ("" if pre["branch_exists"] else "-c ", pre["branch"]))
            return 4
        if pre["dirty"] and not self.args.allow_dirty:
            print("DIRTY   %d uncommitted file(s) outside .plans/ before the first run:" % len(pre["dirty"]))
            for p in pre["dirty"][:20]:
                print("        %s" % p)
            print("HINT    commit or stash them first, or pass --allow-dirty to include them in the report's diff")
            return 5
        run, resumed = impl.start(d)
        print("RUN     %d %s" % (run, "resumed" if resumed else "started"))
        print("BASE    %s  (the report diffs the code against this)" % d.front.get("base", "")[:12])
        print("BRANCH  %s" % (self.ctx.git.branch() or "(detached)"))
        todos = d.todos()
        open_items = todos.open_items()
        print("TODOS   %d of %d done" % (len(todos.items()) - len(open_items), len(todos.items())))
        for i, t in enumerate(open_items):
            print("%s %s · %s" % ("NEXT   " if i == 0 else "THEN   ", t["id"], t["title"]))
        if not open_items:
            print("DONE    every todo is ticked: verify, write the report, then finish")
        return 0
