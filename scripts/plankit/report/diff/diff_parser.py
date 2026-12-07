"""DiffParser: 'git diff' text -> files -> hunks -> lines.

Each line is {"t": "ctx"|"add"|"del"|"meta", "o": old line no, "n": new line no, "c": text}.
"""
from ..catalog.diff_format import DIFF_GIT, HUNK
from ..catalog.languages import GENERATED, HLJS, NAMES


class DiffParser(object):
    @staticmethod
    def parse(text):
        files, cur, hunk = [], None, None
        old_no = new_no = 0
        for raw in text.split("\n"):
            if raw.startswith("diff --git "):
                cur, hunk = DiffParser._new_file(raw), None
                files.append(cur)
                continue
            if cur is None:
                continue
            m = HUNK.match(raw)
            if m:
                old_no, new_no = int(m.group(1)), int(m.group(3))
                hunk = {"header": raw, "section": m.group(5), "old_start": old_no, "new_start": new_no, "lines": []}
                cur["hunks"].append(hunk)
                continue
            if hunk is None:
                DiffParser._header(cur, raw)
                continue
            if raw == "":
                continue
            old_no, new_no = DiffParser._line(cur, hunk, raw, old_no, new_no)
        for f in files:
            f["path"] = f["new_path"] if f["status"] != "deleted" else f["old_path"]
            f["language"] = DiffParser.language(f["path"] or "")
            f["generated"] = bool(GENERATED.search(f["path"] or ""))
        return files

    @staticmethod
    def language(path):
        name = path.rsplit("/", 1)[-1]
        if name in NAMES:
            return NAMES[name]
        return HLJS.get(name.rsplit(".", 1)[-1].lower(), "") if "." in name else ""

    @staticmethod
    def _new_file(raw):
        m = DIFF_GIT.match(raw)
        return {"old_path": m.group(1) if m else None, "new_path": m.group(2) if m else None,
                "status": "modified", "binary": False, "hunks": [], "additions": 0, "deletions": 0}

    @staticmethod
    def _header(cur, raw):
        """The extended header lines between 'diff --git' and the first hunk."""
        if raw.startswith("new file mode"):
            cur["status"] = "added"
        elif raw.startswith("deleted file mode"):
            cur["status"] = "deleted"
        elif raw.startswith("rename from "):
            cur["status"], cur["old_path"] = "renamed", raw[len("rename from "):]
        elif raw.startswith("rename to "):
            cur["new_path"] = raw[len("rename to "):]
        elif raw.startswith("Binary files ") or raw.startswith("GIT binary patch"):
            cur["binary"] = True
        elif raw.startswith("--- ") or raw.startswith("+++ "):
            path = DiffParser._strip(raw[4:])
            key = "old_path" if raw.startswith("---") else "new_path"
            cur[key] = path or cur[key]
            if path is None:
                cur["status"] = "added" if key == "old_path" else "deleted"

    @staticmethod
    def _strip(p):
        p = p.strip().strip('"')
        if p == "/dev/null":
            return None
        return p[2:] if p[:2] in ("a/", "b/") else p

    @staticmethod
    def _line(cur, hunk, raw, old_no, new_no):
        tag, content = raw[0], raw[1:]
        if tag == " ":
            hunk["lines"].append({"t": "ctx", "o": old_no, "n": new_no, "c": content})
            return old_no + 1, new_no + 1
        if tag == "+":
            hunk["lines"].append({"t": "add", "o": None, "n": new_no, "c": content})
            cur["additions"] += 1
            return old_no, new_no + 1
        if tag == "-":
            hunk["lines"].append({"t": "del", "o": old_no, "n": None, "c": content})
            cur["deletions"] += 1
            return old_no + 1, new_no
        if tag == "\\":
            hunk["lines"].append({"t": "meta", "o": None, "n": None, "c": raw})
        return old_no, new_no
