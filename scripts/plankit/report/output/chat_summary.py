"""ChatSummary: the short Markdown summary of a report that Claude relays in the conversation."""


class ChatSummary(object):
    @staticmethod
    def text(meta, data, coverage, report_rel, tests=None):
        reqs = data.get("requirements") or []
        todos = data.get("todos") or []
        sug = data.get("suggestions") or []
        gaps = [r for r in reqs if r.get("status") in ("partial", "not_done")]
        out = ["**%s: %s** · run %d · %s · coverage **%d%%**" % (meta["ticket"], meta["title"], meta["run"],
                                                                   data.get("status", "complete"), coverage["percent"]),
               "Report: %s · %d files, +%d −%d" % (report_rel, meta["stats"]["files"], meta["stats"]["additions"],
                                                    meta["stats"]["deletions"]),
               "",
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
