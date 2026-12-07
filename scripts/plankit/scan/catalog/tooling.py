"""Linters and formatters, CI systems, and issue / MR templates, by the files that configure them."""

LINTERS = (
    (".rubocop.yml", "RuboCop"), (".standard.yml", "Standard Ruby"), (".erb-lint.yml", "erb_lint"),
    (".reek.yml", "Reek"), (".eslintrc", "ESLint"), (".eslintrc.js", "ESLint"), (".eslintrc.cjs", "ESLint"),
    (".eslintrc.json", "ESLint"), (".eslintrc.yml", "ESLint"), ("eslint.config.js", "ESLint"),
    ("eslint.config.mjs", "ESLint"), ("eslint.config.ts", "ESLint"), (".prettierrc", "Prettier"),
    (".prettierrc.json", "Prettier"), (".prettierrc.js", "Prettier"), ("prettier.config.js", "Prettier"),
    ("biome.json", "Biome"), (".stylelintrc", "Stylelint"), (".stylelintrc.json", "Stylelint"),
    ("ruff.toml", "Ruff"), (".ruff.toml", "Ruff"), (".flake8", "Flake8"), ("mypy.ini", "mypy"),
    (".pylintrc", "Pylint"), (".golangci.yml", "golangci-lint"), (".golangci.yaml", "golangci-lint"),
    ("rustfmt.toml", "rustfmt"), (".rustfmt.toml", "rustfmt"), ("clippy.toml", "Clippy"),
    ("phpcs.xml", "PHP_CodeSniffer"), (".php-cs-fixer.php", "PHP CS Fixer"), ("phpstan.neon", "PHPStan"),
    (".swiftlint.yml", "SwiftLint"), ("detekt.yml", "detekt"), (".credo.exs", "Credo"),
    (".formatter.exs", "mix format"), ("analysis_options.yaml", "Dart analyzer"), (".editorconfig", "EditorConfig"),
    (".pre-commit-config.yaml", "pre-commit"), ("lefthook.yml", "Lefthook"), (".husky/pre-commit", "Husky"),
    (".overcommit.yml", "Overcommit"), ("commitlint.config.js", "commitlint"), (".commitlintrc.json", "commitlint"),
)
CI = ((".gitlab-ci.yml", "GitLab CI"), (".github/workflows/", "GitHub Actions"), (".circleci/config.yml", "CircleCI"),
      ("Jenkinsfile", "Jenkins"), ("bitbucket-pipelines.yml", "Bitbucket Pipelines"),
      ("azure-pipelines.yml", "Azure Pipelines"), (".buildkite/", "Buildkite"), (".travis.yml", "Travis CI"))
TEMPLATES = (".gitlab/merge_request_templates/", ".gitlab/issue_templates/", ".github/ISSUE_TEMPLATE/",
             ".github/PULL_REQUEST_TEMPLATE/", ".github/pull_request_template.md", ".github/PULL_REQUEST_TEMPLATE.md",
             "pull_request_template.md", "docs/pull_request_template.md")


# Python tools configured inside pyproject.toml
PYPROJECT_TOOLS = r"\[tool\.(ruff|black|isort|mypy|pylint)"
