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
# '- [ ] **T3 · Title** ...' -> box, id, title
TODO_ID = re.compile(r"^(\s*- \[)( |x|X)(\] \*\*)(T\d+)\s*[·:.\-–—]?\s*([^*]*)\*\*")

# requirements: '- R1: ...' or '- **R1**: ...'
REQUIREMENT = re.compile(r"^\s*[-*]\s*\**(R\d+)\**\s*[:.·\-–—)]\s*(.+)$")

# the implementation log
RUN_HEADING = re.compile(r"^###\s+Run\s+(\d+)\b")
# '- [ ] S1 · Title ...' ; '→ T6' once it was turned into a todo
SUGGESTION = re.compile(r"^(\s*- \[)( |x|X)(\]\s+)\**(S\d+)\**\s*[·:.\-–—]?\s*(.*)$")
APPLIED = re.compile(r"(?:→|->)\s*(?:applied as\s*)?(T\d+(?:\s*,\s*T\d+)*)")

# approach options: '### A · Name', '- **Verdict:** ...', '**Decision:** B · ...'
OPTION_HEADING = re.compile(r"^###\s+([A-Za-z])\s*[·:.\-–—)]\s*(.+)$")
FIELD = re.compile(r"^\s*-\s*\*\*([A-Za-z ]+?):?\*\*:?\s*(.*)$")
DECISION = re.compile(r"^\s*\*\*Decision:?\*\*:?\s*(.+)$", re.M)
DECISION_ID = re.compile(r"^\**\s*([A-Za-z])\b")
LINK = re.compile(r"\]\((https?://[^)\s]+)\)|<(https?://[^>\s]+)>")
NO_REFERENCE = "no external reference"

# evidence: 'E1', and the 'path/to/file.rb:42' it points at
EVIDENCE_ID = re.compile(r"\bE\d+\b")
PATH_LINE = re.compile(r"`?[\w./-]+\.\w+:\d+")

# the implementation log
IMPLEMENTATION_HEADING = "## Implementation log"
SUGGESTIONS_LABEL = "**Suggestions from the report** (tick the ones to apply, then run `/ticket-plan refine <ticket>`)"

# the revision log table
LOG_HEADER = ["| Version | Date | Change |", "|---|---|---|"]
