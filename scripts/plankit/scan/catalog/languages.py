"""Languages by file extension, how tests are recognised and named, and where migrations live."""
import re

LANGS = {
    "rb": "Ruby", "erb": "Ruby (ERB)", "rake": "Ruby", "py": "Python", "js": "JavaScript", "jsx": "JavaScript",
    "mjs": "JavaScript", "cjs": "JavaScript", "ts": "TypeScript", "tsx": "TypeScript", "vue": "Vue", "svelte": "Svelte",
    "go": "Go", "rs": "Rust", "java": "Java", "kt": "Kotlin", "kts": "Kotlin", "scala": "Scala", "cs": "C#",
    "fs": "F#", "php": "PHP", "ex": "Elixir", "exs": "Elixir", "erl": "Erlang", "swift": "Swift", "m": "Objective-C",
    "dart": "Dart", "c": "C", "h": "C/C++", "cc": "C++", "cpp": "C++", "hpp": "C++", "clj": "Clojure",
    "hs": "Haskell", "lua": "Lua", "pl": "Perl", "r": "R", "jl": "Julia", "sql": "SQL", "sh": "Shell",
    "tf": "Terraform", "groovy": "Groovy", "zig": "Zig", "ml": "OCaml", "elm": "Elm", "cr": "Crystal",
}

# a path that is a test file, or lives in a test folder
TEST_PATH = re.compile(r"(^|/)(tests?|spec|specs|__tests__|e2e|cypress|playwright|features|testing)(/|$)"
                       r"|[._-](test|spec)\.[a-z]+$|_test\.(go|py|exs?|rb)$|^test_[^/]*\.py$|/test_[^/]*\.py$|Tests?\.(cs|java|kt|swift)$")
# a folder that is the root of a test tree
TEST_ROOT_DIR = re.compile(r"^(tests?|spec|specs|__tests__|e2e|cypress|playwright|features)$")
# (file name pattern, how the naming convention is shown)
TEST_NAMING = ((r"_spec\.rb$", "*_spec.rb"), (r"_test\.rb$", "*_test.rb"), (r"^test_.*\.py$", "test_*.py"),
               (r"_test\.py$", "*_test.py"), (r"\.test\.[jt]sx?$", "*.test.{js,ts}"),
               (r"\.spec\.[jt]sx?$", "*.spec.{js,ts}"), (r"_test\.go$", "*_test.go"),
               (r"_test\.exs$", "*_test.exs"), (r"Tests?\.(cs|java|kt|swift)$", "*Test(s).<ext>"),
               (r"_test\.dart$", "*_test.dart"), (r"\.feature$", "*.feature"))

MIGRATION_DIRS = ("db/migrate", "migrations", "alembic/versions", "prisma/migrations", "priv/repo/migrations",
                  "database/migrations", "src/main/resources/db/migration", "Migrations")
