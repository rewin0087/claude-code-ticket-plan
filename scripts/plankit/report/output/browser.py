"""Browser: open a file in the default browser, best effort. TICKET_PLAN_NO_OPEN=1 turns it off (tests, CI)."""
import os
import subprocess
import sys


class Browser(object):
    @staticmethod
    def open(path):
        """-> True if a browser was started, False if that failed, None when TICKET_PLAN_NO_OPEN is set."""
        if os.environ.get("TICKET_PLAN_NO_OPEN"):
            return None
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", path])
            elif sys.platform.startswith("win"):
                os.startfile(path)  # noqa
            else:
                subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    @staticmethod
    def url(path):
        return "file://" + os.path.abspath(path).replace(os.sep, "/").replace(" ", "%20")
