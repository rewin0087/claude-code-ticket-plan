"""Platform: where the repo is hosted (GitLab, GitHub, ...) and whether its CLI is installed to read tickets."""
import shutil

from ..catalog.hosts import HOSTS, HTTP, SSH


class Platform(object):
    @staticmethod
    def from_remote(remote):
        m = SSH.match(remote or "") or HTTP.match(remote or "")
        web = "https://%s/%s" % (m.group(1), m.group(2)) if m else None
        for name, rx, cli, noun in HOSTS:
            if rx.search(remote or ""):
                return {"name": name, "web_url": web, "cli": cli, "cli_installed": bool(cli and shutil.which(cli)),
                        "ticket_noun": noun}
        return {"name": "unknown", "web_url": web, "cli": None, "cli_installed": False, "ticket_noun": "ticket"}
