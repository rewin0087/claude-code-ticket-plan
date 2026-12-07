"""ValidationResult: the errors (block the report) and warnings (fix if you can) found in the report data."""


class ValidationResult(object):
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)

    @property
    def ok(self):
        return not self.errors
