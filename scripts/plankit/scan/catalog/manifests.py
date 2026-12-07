"""Manifest files, the ecosystem each one means, and the frameworks and tools they can declare."""

MANIFESTS = {
    "Gemfile": "Ruby (Bundler)", "package.json": "Node.js (npm/yarn/pnpm)", "pyproject.toml": "Python",
    "requirements.txt": "Python (pip)", "Pipfile": "Python (pipenv)", "setup.py": "Python", "go.mod": "Go modules",
    "Cargo.toml": "Rust (Cargo)", "composer.json": "PHP (Composer)", "pom.xml": "Java/Kotlin (Maven)",
    "build.gradle": "JVM (Gradle)", "build.gradle.kts": "JVM (Gradle, Kotlin DSL)", "mix.exs": "Elixir (Mix)",
    "pubspec.yaml": "Dart/Flutter", "Package.swift": "Swift (SwiftPM)", "Podfile": "iOS (CocoaPods)",
    "deno.json": "Deno", "build.sbt": "Scala (sbt)", "project.clj": "Clojure (Leiningen)", "deps.edn": "Clojure",
    "stack.yaml": "Haskell (Stack)", "CMakeLists.txt": "C/C++ (CMake)", "Makefile": "Make",
    "Dockerfile": "Docker", "docker-compose.yml": "Docker Compose", "compose.yaml": "Docker Compose",
}
SUFFIX_MANIFESTS = ((".csproj", ".NET (MSBuild)"), (".sln", ".NET solution"), (".cabal", "Haskell (Cabal)"))
# (label, kind, manifest names it can appear in, pattern)
SIGNALS = (
    ("Ruby on Rails", "framework", ("Gemfile",), r"""^\s*gem\s+['"]rails['"]"""),
    ("Sinatra", "framework", ("Gemfile",), r"""gem\s+['"]sinatra['"]"""),
    ("Hanami", "framework", ("Gemfile",), r"""gem\s+['"]hanami['"]"""),
    ("RSpec", "test", ("Gemfile",), r"""gem\s+['"]rspec(-rails)?['"]"""),
    ("Minitest", "test", ("Gemfile",), r"""gem\s+['"]minitest"""),
    ("Sidekiq", "jobs", ("Gemfile",), r"""gem\s+['"]sidekiq['"]"""),
    ("GraphQL Ruby", "api", ("Gemfile",), r"""gem\s+['"]graphql['"]"""),
    ("RuboCop", "lint", ("Gemfile",), r"""gem\s+['"]rubocop"""),
    ("Next.js", "framework", ("package.json",), r'"next"\s*:'),
    ("React", "framework", ("package.json",), r'"react"\s*:'),
    ("Vue", "framework", ("package.json",), r'"vue"\s*:'),
    ("Nuxt", "framework", ("package.json",), r'"nuxt"\s*:'),
    ("Angular", "framework", ("package.json",), r'"@angular/core"\s*:'),
    ("Svelte", "framework", ("package.json",), r'"svelte"\s*:'),
    ("Express", "framework", ("package.json",), r'"express"\s*:'),
    ("NestJS", "framework", ("package.json",), r'"@nestjs/core"\s*:'),
    ("Fastify", "framework", ("package.json",), r'"fastify"\s*:'),
    ("TypeScript", "language", ("package.json",), r'"typescript"\s*:'),
    ("Jest", "test", ("package.json",), r'"jest"\s*:'),
    ("Vitest", "test", ("package.json",), r'"vitest"\s*:'),
    ("Mocha", "test", ("package.json",), r'"mocha"\s*:'),
    ("Playwright", "test", ("package.json",), r'"@playwright/test"\s*:'),
    ("Cypress", "test", ("package.json",), r'"cypress"\s*:'),
    ("ESLint", "lint", ("package.json",), r'"eslint"\s*:'),
    ("Prisma", "orm", ("package.json",), r'"prisma"\s*:'),
    ("Django", "framework", ("pyproject.toml", "requirements.txt", "Pipfile", "setup.py"), r"(?i)\bdjango\b"),
    ("Flask", "framework", ("pyproject.toml", "requirements.txt", "Pipfile", "setup.py"), r"(?i)\bflask\b"),
    ("FastAPI", "framework", ("pyproject.toml", "requirements.txt", "Pipfile", "setup.py"), r"(?i)\bfastapi\b"),
    ("SQLAlchemy", "orm", ("pyproject.toml", "requirements.txt", "Pipfile", "setup.py"), r"(?i)\bsqlalchemy\b"),
    ("pytest", "test", ("pyproject.toml", "requirements.txt", "Pipfile", "setup.py"), r"(?i)\bpytest\b"),
    ("Ruff", "lint", ("pyproject.toml",), r"(?i)\[tool\.ruff"),
    ("Gin", "framework", ("go.mod",), r"gin-gonic/gin"),
    ("Echo", "framework", ("go.mod",), r"labstack/echo"),
    ("Fiber", "framework", ("go.mod",), r"gofiber/fiber"),
    ("Actix Web", "framework", ("Cargo.toml",), r"actix-web"),
    ("Axum", "framework", ("Cargo.toml",), r"\baxum\b"),
    ("Rocket", "framework", ("Cargo.toml",), r"\brocket\b"),
    ("Laravel", "framework", ("composer.json",), r'"laravel/framework"'),
    ("Symfony", "framework", ("composer.json",), r'"symfony/framework-bundle"'),
    ("PHPUnit", "test", ("composer.json",), r'"phpunit/phpunit"'),
    ("Spring Boot", "framework", ("pom.xml", "build.gradle", "build.gradle.kts"), r"spring-boot"),
    ("JUnit", "test", ("pom.xml", "build.gradle", "build.gradle.kts"), r"(?i)junit"),
    ("Phoenix", "framework", ("mix.exs",), r":phoenix\b"),
    ("Ecto", "orm", ("mix.exs",), r":ecto"),
    ("Flutter", "framework", ("pubspec.yaml",), r"(?m)^\s*flutter:"),
)
CSPROJ_SIGNALS = (("ASP.NET Core", "framework", r"Microsoft\.AspNetCore"), ("xUnit", "test", r"xunit"),
                  ("NUnit", "test", r"NUnit"), ("Entity Framework", "orm", r"EntityFrameworkCore"))


# how detected tools are ordered in the output
KIND_ORDER = {"framework": 0, "language": 1, "orm": 2, "api": 3, "jobs": 4, "test": 5, "lint": 6}
