"""GuideFinder: the files that tell an AI assistant (or a new developer) how this project is built.

Claude reads these before planning: they hold the house rules for structure, naming, tests and workflow.
"""
import re

from ..catalog.guides import (ADR_DIRS, AI_GUIDE_DIRS, AI_GUIDES, CLAUDE_EXTRAS, DEV_DOCS, GUIDE_FILE, HEADING,
                              NESTED_AI_GUIDES)


class GuideFinder(object):
    def __init__(self, index):
        self.index = index

    def as_dict(self):
        ai = [p for p in AI_GUIDES if self.index.exists(p)]
        for d in AI_GUIDE_DIRS:
            ai += [p for p in self.index.under(d) if re.search(GUIDE_FILE, p)][:20]
        nested = [p for p in self.index.paths if "/" in p and p.rsplit("/", 1)[-1] in NESTED_AI_GUIDES and p not in ai]
        ai += nested[:25]
        extras = []
        for d, suffix in CLAUDE_EXTRAS:
            extras += [p for p in self.index.under(d) if p.endswith(suffix)][:20]
        adrs = []
        for d in ADR_DIRS:
            adrs += [p for p in self.index.under(d) if p.endswith(".md")]
        return {
            "ai": [self._entry(p) for p in ai],
            "claude_extras": extras,
            "dev_docs": [self._entry(p) for p in DEV_DOCS if self.index.exists(p)],
            "adrs": {"count": len(adrs), "latest": sorted(adrs)[-5:]},
        }

    def _entry(self, path):
        text = self.index.read(path, 400000)
        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        heads = [h.strip("# ").strip() for h in re.findall(HEADING, text)][:12]
        return {"path": path, "lines": lines, "headings": heads}
