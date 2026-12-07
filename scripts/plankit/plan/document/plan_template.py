"""PlanTemplate: the skeleton of a new plan: front matter filled in, every section with a one-line guide."""
import datetime

from ..schema.guides import GUIDES
from ..schema.markdown import LOG_HEADER
from ..schema.sections import OPTIONAL, PART_OF, PARTS, SECTIONS


class PlanTemplate(object):
    @staticmethod
    def render(ticket, title, plan_type, branch):
        today = datetime.date.today().isoformat()
        out = ["---", "ticket: %s" % ticket, "title: %s" % title.replace(":", " -"), "type: %s" % plan_type,
               "status: draft", "version: 1", "branch: %s" % branch, "created: %s" % today, "updated: %s" % today,
               "approved:", "---", "", "# %s: %s" % (ticket, title), ""]
        part = None
        for key, heading, _ in SECTIONS:
            if key in OPTIONAL:
                continue
            if PART_OF[key] != part:
                part = PART_OF[key]
                out += ["# %s" % PARTS[part][0], ""]
            out.append("## %s" % heading)
            out.append("")
            if key == "log":
                out += LOG_HEADER
            else:
                out.append("<!-- plan: %s -->" % GUIDES[key])
            out.append("")
        return "\n".join(out)
