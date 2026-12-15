"""ChatSummary: the short Markdown summary of a report that Claude relays in the conversation."""


class ChatSummary(object):
    @staticmethod
    def text(meta, data, coverage, report_rel, tests=None, delta=None):
        reqs = data.get("requirements") or []
        todos = data.get("todos") or []
        sug = data.get("suggestions") or []
        gaps = [r for r in reqs if r.get("status") in ("partial", "not_done")]
        rev = " · revision %d" % meta["revision"] if meta.get("revision", 1) > 1 else ""
        out = ["**%s: %s** · run %d%s · %s · coverage **%d%%**" % (meta["ticket"], meta["title"], meta["run"], rev,
                                                                     data.get("status", "complete"), coverage["percent"]),
               "Report: %s · %d files, +%d −%d" % (report_rel, meta["stats"]["files"], meta["stats"]["additions"],
                                                    meta["stats"]["deletions"]),
               ""] + ChatSummary._delta(delta) + [
               "**Done:** %s" % (data.get("headline") or ""),
               "**Todos:** %s" % " · ".join("%s %s" % (t["id"], "✓" if t["status"] == "done" else t["status"]) for t in todos),
               "**Requirements:** %s" % " · ".join("%s %s" % (r["id"], "✓" if r["status"] == "done" else
                                                              "%s %d%%" % (r["status"], r.get("percent", 0))) for r in reqs)]
        for r in gaps:
            out.append("- %s %s: %s" % (r["id"], r["status"].replace("_", " "), " ".join(str(r.get("reason", "")).split())))
        if tests is not None:
            out.append("**Tests:** %d test file(s) changed%s" % (len(tests["tests"]), "; no test change for: " + ", ".join(tests["untested"])
                                                                 if tests["untested"] else "; every changed source file has a test"))
        checks = data.get("verification") or []
        if checks:
            out.append("**Verified:** %s" % " · ".join("`%s` %s" % (c.get("command", "?"), c.get("status")) for c in checks))
        if sug:
            out.append("**Suggestions (%d):** %s" % (len(sug), " · ".join("%s %s (%s)" % (s["id"], s.get("title", ""), s.get("priority"))
                                                                         for s in sug)))
        return "\n".join(out)

    @staticmethod
    def _delta(delta):
        if not delta:
            return []
        n, files = delta["numbers"], delta["files"]
        moved = lambda k, fmt="%d": (fmt + " → " + fmt) % tuple(n[k]) if n[k][0] != n[k][1] else None
        nums = [x for x in (("coverage " + moved("coverage", "%d%%")) if moved("coverage") else None,
                            ("todos " + moved("todos_done")) if moved("todos_done") else None,
                            ("comments " + moved("comments")) if moved("comments") else None) if x]
        out = ["**Since %s:** %s" % (delta["previous"]["file"], "; ".join(
            ["%d file(s) %s" % (len([f for f in files if f["change"] == c]), c) for c in ("new", "updated", "reverted")
             if any(f["change"] == c for f in files)] or ["no code changes"]) + (" · " + " · ".join(nums) if nums else ""))]
        if delta.get("note"):
            out.append("**What changed:** %s" % " ".join(str(delta["note"]).split()))
        for r in delta["requirements"]:
            out.append("- %s: %s → %s" % (r["id"], ChatSummary._req(r["before"], r["before_percent"]), ChatSummary._req(r["after"], r["after_percent"])))
        if delta["suggestions"]["added"] or delta["suggestions"]["dropped"]:
            out.append("**Suggestions:** new %s · dropped %s" % (", ".join(delta["suggestions"]["added"]) or "none",
                                                                ", ".join(delta["suggestions"]["dropped"]) or "none"))
        return out + [""]

    @staticmethod
    def _req(status, percent):
        if not status:
            return "new"
        return "✓" if status == "done" else "%s %d%%" % (status.replace("_", " "), percent or 0)
