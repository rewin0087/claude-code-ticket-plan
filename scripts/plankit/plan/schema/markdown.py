"""How the parts of a plan are written in Markdown."""
import re

FENCE = re.compile(r"^\s*(```|~~~)")
FRONT_LINE = re.compile(r"^([A-Za-z_]+):\s*(.*)$")
# a front matter value that needs quotes
NEEDS_QUOTES = re.compile(r"[:#]\s|^[\[{>|*&!%@`]")

# '>> text': the developer's feedback, anywhere in the plan
COMMENT = re.compile(r"^\s*>>\s?(.*)$")
OPEN_QUESTION = "- [ ]"

# todos: '- [ ] **T1 · Title** (`path`): ...'
TODO_ITEM = re.compile(r"^\s*- \[( |x|X)\] ")
TODO_TITLE = re.compile(r"^\s*- \[( |x|X)\] \*\*[^*]+\*\*")

# approach options: '### A · Name', '- **Verdict:** ...', '**Decision:** B · ...'
OPTION_HEADING = re.compile(r"^###\s+([A-Za-z])\s*[·:.\-–—)]\s*(.+)$")
FIELD = re.compile(r"^\s*-\s*\*\*([A-Za-z ]+?):?\*\*:?\s*(.*)$")
DECISION = re.compile(r"^\s*\*\*Decision:?\*\*:?\s*(.+)$", re.M)
DECISION_ID = re.compile(r"^\**\s*([A-Za-z])\b")
LINK = re.compile(r"\]\((https?://[^)\s]+)\)|<(https?://[^>\s]+)>")
NO_REFERENCE = "no external reference"
