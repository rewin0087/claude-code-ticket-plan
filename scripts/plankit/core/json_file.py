"""JsonFile: reading and writing JSON files in .plans/.context/."""
import json
import os

from .errors import PlanError


class JsonFile(object):
    @staticmethod
    def load(path):
        if not os.path.exists(path):
            raise PlanError("%s not found" % path)
        try:
            with open(path) as fh:
                return json.load(fh)
        except ValueError as e:
            raise PlanError("%s is not valid JSON: %s" % (path, e))

    @staticmethod
    def write(path, data):
        with open(path, "w") as fh:
            json.dump(data, fh, indent=1, default=str)
        return path
