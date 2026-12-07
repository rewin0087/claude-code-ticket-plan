"""ChangeBlocks: group each run of changed lines into a block the report highlights as one unit.

  only added lines    -> "add"      (new code)
  only removed lines  -> "del"      (code taken out)
  both                -> "mod"      (code changed in place)

Each changed line gets "b" (the block's index in its file); each file gets "blocks":
[{id, kind, added, removed, new_start, new_end, old_start, old_end}].
"""


class ChangeBlocks(object):
    @staticmethod
    def annotate(files):
        for f in files:
            f["blocks"] = []
            for h in f.get("hunks", []):
                ChangeBlocks._hunk(f, h)
        return files

    @staticmethod
    def _hunk(f, hunk):
        current = None
        for line in hunk["lines"]:
            if line["t"] in ("add", "del"):
                if current is None:
                    current = {"id": len(f["blocks"]), "added": 0, "removed": 0, "new": [], "old": []}
                    f["blocks"].append(current)
                line["b"] = current["id"]
                if line["t"] == "add":
                    current["added"] += 1
                    current["new"].append(line["n"])
                else:
                    current["removed"] += 1
                    current["old"].append(line["o"])
            elif line["t"] == "ctx":
                current = None
        for b in f["blocks"]:
            if "new" in b:
                ChangeBlocks._finish(b)

    @staticmethod
    def _finish(b):
        b["kind"] = "mod" if b["added"] and b["removed"] else ("add" if b["added"] else "del")
        new, old = b.pop("new"), b.pop("old")
        b["new_start"], b["new_end"] = (min(new), max(new)) if new else (None, None)
        b["old_start"], b["old_end"] = (min(old), max(old)) if old else (None, None)
