"""ScanDigest: the scan as a short text block for Claude to read (the JSON has everything)."""


class ScanDigest(object):
    def __init__(self, p):
        self.p = p

    def format(self):
        p, out = self.p, []
        plat = p["platform"]
        out.append("PROJECT  %s  (%s files)%s" % (p["name"], p["layout"]["files"], "" if p["git"] else "  [not a git repo]"))
        if p["git"]:
            out.append("BRANCH   %s  (default: %s)%s" % (p["branch"] or "(detached)", p["default_branch"] or "?",
                                                          "  ticket in branch: %s" % p["ticket_from_branch"] if p["ticket_from_branch"] else ""))
            out.append("HOST     %s%s%s" % (plat["name"], "  " + plat["web_url"] if plat["web_url"] else "",
                                            "  (%s installed: can read tickets)" % plat["cli"] if plat["cli_installed"] else ""))
        langs = ", ".join("%s %d" % (l["name"], l["files"]) for l in p["layout"]["languages"][:6])
        out.append("LANGS    %s" % (langs or "none detected"))
        det = p["stack"]["detected"]
        for kind, label in (("framework", "STACK"), ("orm", "DATA"), ("test", "TESTS"), ("lint", "LINT")):
            names = [d["name"] for d in det if d["kind"] == kind or (kind == "framework" and d["kind"] in ("language", "api", "jobs"))]
            if names:
                out.append("%-8s %s" % (label, ", ".join(names)))
        t = p["layout"]["tests"]
        if t["files"]:
            out.append("         %d test files in %s; named %s" % (t["files"], ", ".join(t["roots"][:4]), ", ".join(t["naming"]) or "?"))
        if p["layout"]["migration_dirs"]:
            out.append("MIGRATE  %s" % ", ".join(p["layout"]["migration_dirs"]))
        out.append("MANIFEST %s" % (", ".join(m["path"] for m in p["stack"]["manifests"][:8]) or "none"))
        out.append("TOP      %s" % "  ".join(t["path"] for t in p["layout"]["top_level"][:16]))
        out.append("")
        g = p["guides"]
        out.append("READ FIRST (house rules for structure, naming, tests and workflow)")
        if not g["ai"] and not g["dev_docs"]:
            out.append("  none found: learn the conventions from similar existing code")
        for e in g["ai"]:
            out.append("  [ai]   %s (%d lines)%s" % (e["path"], e["lines"], ": " + " | ".join(e["headings"][:6]) if e["headings"] else ""))
        for e in g["dev_docs"]:
            out.append("  [doc]  %s (%d lines)" % (e["path"], e["lines"]))
        if g["adrs"]["count"]:
            out.append("  [adr]  %d decision records, latest: %s" % (g["adrs"]["count"], ", ".join(g["adrs"]["latest"][-3:])))
        if g["claude_extras"]:
            out.append("  [claude] %s" % ", ".join(g["claude_extras"][:8]))
        tl = p["tooling"]
        if tl["linters"]:
            out.append("  [lint] %s" % ", ".join("%s (%s)" % (l["name"], l["path"]) for l in tl["linters"][:8]))
        if tl["ci"]:
            out.append("  [ci]   %s" % ", ".join(c["name"] for c in tl["ci"]))
        if tl["templates"]:
            out.append("  [tmpl] %s" % ", ".join(tl["templates"][:6]))
        out.append("")
        b = p["branches"]
        if b.get("pattern"):
            pre = ", ".join("%s (%d)" % (x["prefix"], x["count"]) for x in b["prefixes"][:6])
            out.append("BRANCHES %s   from %d branches%s" % (b["pattern"], b["sample"], "; prefixes: " + pre if pre else ""))
            out.append("         e.g. %s" % ", ".join(b["examples"][:4]))
        else:
            out.append("BRANCHES no feature branches to learn from: default <type>/<ticket>-<slug>")
        c = p["commits"]
        if c.get("sample"):
            refs = ", ".join("%s %d%%" % (r["style"], r["share"] * 100) for r in c["ticket_refs"][:3])
            out.append("COMMITS  Conventional Commits %d%%%s%s; median %d chars" % (
                c["conventional_share"] * 100, "; types " + ", ".join(c["types"][:6]) if c["types"] else "",
                "; refs " + refs if refs else "", c["median_length"]))
            out.append("         e.g. %s" % " | ".join(c["examples"][:3]))
        out.append("")
        if p["plans"]:
            out.append("PLANS    %d in .plans/" % len(p["plans"]))
            for s in p["plans"][:10]:
                out.append("  %-10s v%-2s %-9s %s" % (s["ticket"], s["version"], s["status"], s["file"]))
        else:
            out.append("PLANS    none yet in .plans/")
        out.append("CONTEXT  %s" % p["context_file"])
        return "\n".join(out)
