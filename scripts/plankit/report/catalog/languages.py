"""File extension -> highlight.js language, and files that are generated rather than written."""
import re

HLJS = {
    "rb": "ruby", "rake": "ruby", "erb": "erb", "py": "python", "js": "javascript", "mjs": "javascript", "cjs": "javascript",
    "jsx": "javascript", "ts": "typescript", "tsx": "typescript", "vue": "xml", "svelte": "xml", "html": "xml", "htm": "xml",
    "xml": "xml", "svg": "xml", "css": "css", "scss": "scss", "sass": "scss", "less": "less", "json": "json", "yml": "yaml",
    "yaml": "yaml", "toml": "ini", "ini": "ini", "md": "markdown", "go": "go", "rs": "rust", "java": "java", "kt": "kotlin",
    "kts": "kotlin", "scala": "scala", "cs": "csharp", "fs": "fsharp", "php": "php", "ex": "elixir", "exs": "elixir",
    "erl": "erlang", "swift": "swift", "m": "objectivec", "dart": "dart", "c": "c", "h": "c", "cc": "cpp", "cpp": "cpp",
    "hpp": "cpp", "clj": "clojure", "hs": "haskell", "lua": "lua", "pl": "perl", "r": "r", "sql": "sql", "sh": "bash",
    "bash": "bash", "zsh": "bash", "tf": "hcl", "groovy": "groovy", "gradle": "groovy", "graphql": "graphql", "gql": "graphql",
}
NAMES = {"Dockerfile": "dockerfile", "Makefile": "makefile", "Gemfile": "ruby", "Rakefile": "ruby"}
GENERATED = re.compile(r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|Gemfile\.lock|poetry\.lock|Cargo\.lock|composer\.lock"
                       r"|go\.sum|mix\.lock|pubspec\.lock|Pipfile\.lock|db/schema\.rb|db/structure\.sql)$|\.min\.(js|css)$|\.map$")
# languages whose files don't need a test of their own (data, config, docs, styles)
NOT_CODE = ("", "markdown", "json", "yaml", "ini", "css", "scss", "less")
