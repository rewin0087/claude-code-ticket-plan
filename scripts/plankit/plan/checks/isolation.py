"""Isolation: Part 2 and Part 3 stand alone. Each is read without Part 1 (pasted into a ticket or
an intro), so they never point at the plan's ids (R1, T1, E1, Q1) or at another part."""
import re

REFERENCE = re.compile(r"\b(?:[RTEQ]\d+(?:-[RTEQ]?\d+)?|Part [123])\b")


def references(body):
    """The plan ids and part names a self-contained part must not use, in the order found."""
    seen = []
    for m in REFERENCE.finditer(body):
        if m.group(0) not in seen:
            seen.append(m.group(0))
    return seen


def warn_references(result, body, label):
    found = references(body)
    if found:
        result.warn("%s refers to %s; it must stand alone: say what each one is instead" % (label, ", ".join(found[:6])))
