"""Git hosts, recognised from the remote URL, and the CLI that reads their tickets."""
import re

# (name, how the remote shows it, CLI, what a ticket is called)
HOSTS = (("gitlab", re.compile(r"gitlab", re.I), "glab", "issue"), ("github", re.compile(r"github", re.I), "gh", "issue"),
         ("bitbucket", re.compile(r"bitbucket", re.I), None, "issue"),
         ("azure", re.compile(r"dev\.azure\.com|visualstudio\.com", re.I), "az", "work item"))
SSH = re.compile(r"^(?:git@|ssh://git@)([^:/]+)(?::\d+)?[:/](.+?)(?:\.git)?/?$")
HTTP = re.compile(r"^https?://(?:[^@/]+@)?([^/]+)/(.+?)(?:\.git)?/?$")
