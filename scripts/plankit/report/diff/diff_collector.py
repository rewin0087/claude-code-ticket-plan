"""DiffCollector: everything that changed since the base commit, exactly as the working tree is now
(commits, staged, unstaged, new and deleted files), leaving .plans/ out, parsed into files with change blocks.

The working tree is snapshotted into a temporary copy of the index, so the developer's real index
(what they have staged) is never touched.
"""
import os
import shutil
import tempfile

from ..catalog.diff_settings import CONTEXT_LINES, EXCLUDE_PATHSPEC, MAX_FILES, MAX_LINES_PER_FILE
from .change_blocks import ChangeBlocks
from .diff_parser import DiffParser


class DiffCollector(object):
    def __init__(self, git):
        self.git = git

    def collect(self, base):
        files = [f for f in DiffParser.parse(self._diff_text(base)) if f.get("path")][:MAX_FILES]
        for f in files:
            self._truncate(f)
        return ChangeBlocks.annotate(files)

    def _diff_text(self, base):
        tmp = tempfile.mkdtemp(prefix="ticket-plan-")
        try:
            index = os.path.join(tmp, "index")
            real = self.git.git_path("index")
            if real and os.path.exists(real):
                shutil.copyfile(real, index)
            env = {"GIT_INDEX_FILE": index}
            self.git.run(["add", "--all", "--", ".", EXCLUDE_PATHSPEC], env=env)
            return self.git.run(["diff", "--cached", "--no-color", "--no-ext-diff", "-M", "-U%d" % CONTEXT_LINES,
                                 base, "--", ".", EXCLUDE_PATHSPEC], env=env)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    @staticmethod
    def _truncate(f):
        total = sum(len(h["lines"]) for h in f["hunks"])
        if total <= MAX_LINES_PER_FILE:
            return
        kept, n = [], 0
        for h in f["hunks"]:
            if n >= MAX_LINES_PER_FILE:
                break
            h["lines"] = h["lines"][:MAX_LINES_PER_FILE - n]
            n += len(h["lines"])
            kept.append(h)
        f["hunks"], f["truncated"], f["total_lines"] = kept, True, total
