"""The files that tell an AI assistant, or a new developer, how this project is built."""

# read first: written for exactly this
AI_GUIDES = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", "AGENTS.md", "AGENT.md", "GEMINI.md",
             ".cursorrules", ".windsurfrules", ".clinerules", ".github/copilot-instructions.md",
             ".junie/guidelines.md", ".aider.conf.yml", "CONVENTIONS.md")
AI_GUIDE_DIRS = (".cursor/rules/", ".claude/rules/", ".github/instructions/", ".windsurf/rules/", ".clinerules/")
NESTED_AI_GUIDES = {"CLAUDE.md", "AGENTS.md"}
DEV_DOCS = ("CONTRIBUTING.md", "ARCHITECTURE.md", "STYLEGUIDE.md", "STYLE_GUIDE.md", "DEVELOPMENT.md",
            "docs/CONTRIBUTING.md", "docs/architecture.md", "docs/ARCHITECTURE.md", "docs/development.md",
            ".github/CONTRIBUTING.md", "README.md", "CODEOWNERS", ".github/CODEOWNERS", ".gitlab/CODEOWNERS")
ADR_DIRS = ("docs/adr/", "docs/adrs/", "docs/decisions/", "adr/", "doc/adr/", "docs/architecture/decisions/")
CLAUDE_EXTRAS = ((".claude/skills/", "SKILL.md"), (".claude/commands/", ".md"), (".claude/agents/", ".md"))


# a guide or rule file inside those folders
GUIDE_FILE = r"\.(md|mdc|txt)$"
# headings in a guide, for the digest
HEADING = r"(?m)^#{1,3} .+$"
