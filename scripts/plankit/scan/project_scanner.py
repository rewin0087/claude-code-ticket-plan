"""ProjectScanner: runs every finder over the repo and saves the result to .plans/.context/project.json."""
import datetime
import os

from ..core.git import Git
from ..core.json_file import JsonFile
from ..plan.naming.ticket_id import TicketId
from ..plan.storage.plan_store import PlanStore
from .conventions.branch_convention import BranchConvention
from .conventions.commit_convention import CommitConvention
from .conventions.platform import Platform
from .project.file_index import FileIndex
from .project.project_layout import ProjectLayout
from .project.stack_detector import StackDetector
from .rules.guide_finder import GuideFinder
from .rules.tooling_finder import ToolingFinder


class ProjectScanner(object):
    def __init__(self, repo):
        start = os.path.abspath(repo)
        self.git = Git(start)
        self.root = self.git.root() or start
        self.git = Git(self.root)

    def run(self):
        index = FileIndex(self.root, self.git)
        branch = self.git.branch()
        store = PlanStore(self.root).create(self.git)
        project = {
            "scanned": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "root": self.root,
            "name": os.path.basename(self.root),
            "git": bool(self.git.root()),
            "branch": branch,
            "ticket_from_branch": TicketId.from_branch(branch),
            "default_branch": self._default_branch(),
            "platform": Platform.from_remote(self.git.remote_url()),
            "stack": StackDetector(index).as_dict(),
            "layout": ProjectLayout(index).as_dict(),
            "guides": GuideFinder(index).as_dict(),
            "tooling": ToolingFinder(index).as_dict(),
            "branches": BranchConvention(self.git.branches()).as_dict(),
            "commits": CommitConvention(self.git.subjects()).as_dict(),
            "plans": [p.summary() for p in store.all()],
        }
        project["context_file"] = JsonFile.write(store.context_file(), project)
        return project

    def _default_branch(self):
        return self.git.origin_head() or next((b for b in ("main", "master", "develop") if self.git.has_branch(b)), "")
