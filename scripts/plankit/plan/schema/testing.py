"""How a todo says how it is tested."""
import re

# 'Tests: `spec/x_spec.rb` (new) ...' or 'Test: ...'
TESTS_LABEL = re.compile(r"(?i)\*{0,2}tests?\*{0,2}\s*:")
# 'No test: <reason>' : allowed for todos with nothing testable (docs, config, a version bump)
NO_TEST = re.compile(r"(?i)\*{0,2}no tests?\*{0,2}\s*:\s*\S")
# 'Covers R1, R3.'
COVERS = re.compile(r"\bR\d+\b")
# a backticked path in the todo
PATH = re.compile(r"`([^`\s]+/[^`\s]*|[^`\s]+\.[A-Za-z0-9]+)(?::\d+)?`")

