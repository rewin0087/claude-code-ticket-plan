"""SectionNames: a heading -> its section key, and a key -> the heading new plans use."""
from .sections import SECTIONS


class SectionNames(object):
    @staticmethod
    def key_of(heading):
        h = heading.strip().lower().lstrip("0123456789. ")
        for key, _, prefixes in SECTIONS:
            if any(h.startswith(p) for p in prefixes):
                return key
        return None

    @staticmethod
    def heading_of(key):
        return next(h for k, h, _ in SECTIONS if k == key)
