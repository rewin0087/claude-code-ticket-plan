"""RevisionLog: append a '| vN | date | change |' row to the plan's Revision log table."""
import datetime

LOG_HEADER = ["| Version | Date | Change |", "|---|---|---|"]


class RevisionLog(object):
    def __init__(self, doc):
        self.doc = doc

    def append(self, version, note):
        row = "| v%s | %s | %s |" % (version, datetime.date.today().isoformat(), note.replace("|", "/").strip())
        log = self.doc.section("log")
        if not log:
            self.doc.text = self.doc.text.rstrip("\n") + "\n\n## Revision log\n\n" + "\n".join(LOG_HEADER) + "\n" + row + "\n"
            return
        lines = self.doc.lines()
        insert = self._end_of(log, lines)
        if not log["body"].strip():
            lines[insert:insert] = [""] + LOG_HEADER + [row]
        else:
            lines[insert:insert] = [row]
        self.doc.text = "\n".join(lines)

    def _end_of(self, log, lines):
        """The index after the log's last non-blank line."""
        end = len(lines)
        for s in self.doc.sections():
            if s["line"] > log["line"]:
                end = s["line"] - 1
                break
        while end > log["line"] and not lines[end - 1].strip():
            end -= 1
        return end
