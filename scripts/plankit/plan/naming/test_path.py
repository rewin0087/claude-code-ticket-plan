"""TestPath: is a path a test file? By the folders and names projects use for tests (scan/catalog/languages)."""
from ...scan.catalog.languages import TEST_PATH


class TestPath(object):
    @staticmethod
    def matches(path):
        """'spec/x_spec.rb:12', 'tests/test_x.py::test_y' and 'src/x.test.ts' are tests; 'app/x.rb' isn't."""
        return bool(TEST_PATH.search(path.split(":", 1)[0]))
