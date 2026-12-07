"""What must never be left in a plan: local paths, secrets and template placeholders."""
import re

LOCAL_PATH = re.compile(r"(/Users/[^/\s]+/|/home/[^/\s]+/|[A-Za-z]:\\Users\\)")
SECRET = re.compile(r"(?i)(-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_-]{20,}"
                    r"|xox[abpr]-[A-Za-z0-9-]{10,}|(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"])")
PLACEHOLDER = re.compile(r"<!--\s*plan:|\{\{[^}]+\}\}|\bLorem ipsum\b")
