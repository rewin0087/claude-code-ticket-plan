"""AnchorIndex: which file:line positions are visible in the diff, so comments can be pinned to them."""


class AnchorIndex(object):
    def __init__(self, files):
        self.files = {}
        for f in files:
            new, old = set(), set()
            for h in f.get("hunks", []):
                for line in h["lines"]:
                    if line.get("n") is not None:
                        new.add(line["n"])
                    if line.get("o") is not None and line["t"] == "del":
                        old.add(line["o"])
            self.files[f["path"]] = {"new": new, "old": old}

    def has_file(self, path):
        return path in self.files

    def visible(self, path, line, side="new"):
        return path in self.files and line in self.files[path][side]
