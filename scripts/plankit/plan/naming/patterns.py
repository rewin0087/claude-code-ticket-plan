"""How ticket ids are written: as typed, in issue URLs and in branch names."""
import re

KEY = re.compile(r"^[A-Za-z][A-Za-z0-9]{0,9}-\d+$")
NUM = re.compile(r"^\d{1,9}$")
URL_ID = re.compile(r"/(?:-/)?(?:issues|work_items|merge_requests|pull|tickets?|browse|_workitems/edit)/([A-Za-z][A-Za-z0-9]*-\d+|\d+)")
IN_BRANCH = re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Z0-9]{1,9}-\d+|\d{2,7})(?![A-Za-z0-9])")
# branches that never carry a ticket
NO_TICKET_BRANCHES = ("main", "master", "develop", "HEAD")
