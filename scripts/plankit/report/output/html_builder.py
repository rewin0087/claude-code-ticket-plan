"""HtmlBuilder: put a payload into a page template (the implementation report or the plan review): one self-contained page."""
import json
import os

from ...core.errors import PlanError
from ..catalog.template import DATA, TEMPLATE, TITLE


class HtmlBuilder(object):
    def __init__(self, template=TEMPLATE):
        self.template = os.path.normpath(template)

    def build(self, payload, title):
        if not os.path.exists(self.template):
            raise PlanError("report template not found: %s" % self.template)
        with open(self.template) as fh:
            html = fh.read()
        if DATA not in html:
            raise PlanError("the report template has no %s placeholder" % DATA)
        html = html.replace(DATA, self.embed(payload), 1)
        return html.replace(TITLE, title.replace("&", "&amp;").replace("<", "&lt;"), 1)

    @staticmethod
    def embed(obj):
        """JSON that is safe inside a <script> element."""
        return json.dumps(obj).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
