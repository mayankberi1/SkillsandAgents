# Skills & Agents Collection

The collection has **16 curated AI agent skills** (excluding the `software-development-*` workflow skills) that follow the [Agent Skills open standard](https://github.com/anthropics/agent-skills). It also has **19 LangChain-compatible Python tools** for integration with major AI coding agents.

## Contents

### Skills (`skills/`)
Each subdirectory follows the Agent Skills open standard: a top-level `SKILL.md` defines the skill's purpose, triggers, and instructions. Optional subdirectories include `scripts/`, `references/`, and `assets/`.

| # | Skill | Description |
|---|---|---|
| 1 | `banking-financial-history` | Import and reconcile statements; query saved history; tag transactions with vendors, categories and user rules |
| 2 | `docx` | Microsoft Word (.docx) document handling |
| 3 | `gmail` | Gmail search and reading, confirmed label and message changes, attachment saving, plain-text drafts, and confirmed one-at-a-time sending |
| 4 | `gmail-mailbox-manager` | Organise and maintain a mailbox with the user's labels: reading and retention labels, topic labels for records, and safe cleanup proposals |
| 5 | `google-auth-provider` | Shared Google sign-in and credential management for Google service skills |
| 6 | `news-collector` | Gather and organize news from RSS feeds |
| 7 | `pdf` | PDF reading, extraction and generation |
| 8 | `pptx` | Microsoft PowerPoint (.pptx) presentation handling |
| 9 | `skill-settings-provider` | Shared non-secret settings for skills |
| 10 | `user-profile` | Save, read, and update user profile details |
| 11 | `xlsx` | Microsoft Excel (.xlsx) spreadsheet handling |
| 12 | `review-surrogate` | Apply the user's review judgment to routine design and trade-off decisions inside approved scope; escalates hard gates |
| 13 | `google-tasks` | Find Google task lists and read open or completed tasks, due dates, and notes |
| 14 | `calendar` | Read Google Calendar events and busy times for a date range |
| 15 | `mcp-client` | Find and call tools on configured MCP servers over Streamable HTTP or stdio, with OAuth sign-in through the installed skill |
| 16 | `memory` | Save selected, sourced facts from user messages as nodes in a local Neo4j database, and find, correct, and delete saved facts |

> **Note:** Most skills in this collection originate from [Anthropic's official skills repository](https://github.com/anthropics/agent-skills). They are licensed under Apache-2.0, which is MIT-compatible for redistribution with attribution.

### Tools (`tools/`)
LangChain Core `@tool`-decorated Python modules compatible with any LangChain-based agent harness.

| # | Tool | Description |
|---|------|-------------|
| 1 | `api.py` | Generic API calling tool |
| 2 | `authentication.py` | Authentication and login helpers |
| 3 | `calendar.py` | Calendar operations (create, list, query) |
| 4 | `data.py` | General data manipulation |
| 5 | `database.py` | Database query interface |
| 6 | `finance.py` | Financial data and calculations |
| 7 | `flights.py` | Flight search and booking queries |
| 8 | `generic.py` | General-purpose utility tool |
| 9 | `hotels.py` | Hotel search and booking |
| 10 | `map.py` | Map and geolocation queries |
| 11 | `maths.py` | Mathematical calculations |
| 12 | `mcp_client.py` | MCP client for tool calling |
| 13 | `mcp_server.py` | MCP server implementation |
| 14 | `media_organiser.py` | Media file organisation |
| 15 | `memory.py` | Agent memory operations |
| 16 | `password.py` | Password management helpers |
| 17 | `payments.py` | Payment processing queries |
| 18 | `tasks.py` | Task management |
| 19 | `weather.py` | Weather data queries |

### Installers (`installers/`)
Platform-specific installer scripts for deploying skills to various agent runtimes. See [docs/PLATFORMS.md](docs/PLATFORMS.md) for details.

- `install.sh` — Universal installer (auto-detects platform)
- `install-opencode.sh` — Installs to OpenCode skill paths
- `install-claude-code.sh` — Installs to Claude Code skill paths
- `install-codex.sh` — Installs to OpenAI Codex paths
- `install-cursor.sh` — Installs to Cursor paths
- `install-openwebui.sh` — Guides for Open WebUI / LibreChat setup

## Backlog-driven development

The main chat uses the skills to run each stage, review its work, and report the result, evidence, open issues and next step. The review surrogate applies your recorded preferences to routine decisions. Add the prompts in `commands/` to your app to use them as commands.

- `/backlog <direction>`: load `software-development-workflow` and `software-development-requirements` to inspect project evidence, research sources and prepare a ranked backlog. Show the draft and exact revision for approval before requirements work.
- `/plan <feature or backlog ID>`: load `software-development-workflow` and `software-development-requirements` to match or save the requested feature, then prepare requirements, applicable designs and an iteration plan in visible stages. Use the shared workflow approval rules.
- `/plan next backlog item` or `/plan next feature`: select work from the approved queue using the saved execution mode.
- `/implement <feature or iteration ID>`: implement the approved work in its own branch and worktree. Run tests and reviews, then commit locally. The main chat gives you the branch for manual merge. The same steps apply to each feature in a batch or epic.
- `/review <iteration ID>`: load `software-development-testing`, `software-development-code-review`, `software-development-code-simplification`, `software-development-security` and `review-surrogate`. Checks start automatically after coding and run in parallel when possible.

The target project's `docs/product-backlog.md` stores feature IDs, rank, scope, evidence, approvals, status, stage and lifecycle links. The main chat maintains the record when its tool access permits. Backlog approval does not replace later approvals. A direct feature request handles only that feature; saved queue state resumes through the approval, next and resume commands. The review report identifies who performed each check.

The shared rules live in `skills/software-development-workflow/SKILL.md`. Each command names the task skills to load. Task skills describe how to do their work; command prompts set the task and order. Tool permissions remain in the harness and are not enforced by skills.

Use `review-surrogate` to answer routine design and trade-off questions with the user's judgment inside approved scope. It records its decisions as AI surrogate decisions with reasons and escalates scope changes, material architecture, new dependencies, security risks, destructive actions and releases.

### Work through several features in one chat

1. Run `/backlog <direction>`. Ask for the number of features you want. Approve the list or the feature IDs you want to pursue.
2. Run `/implement parallel BL-041 BL-042 BL-043`, using your approved IDs. The main chat starts each feature at its saved stage and works through the features in dependency order.
3. Answer questions that need your judgment. The review surrogate applies your preferences to routine decisions, and independent work continues while a feature waits. Use `/status` to see progress.

### Deliver an epic

1. Run `/backlog epic <outcome>` to propose an epic and its features. Approve the epic outcome and the feature scopes you want.
2. Run `/implement epic EP-001` with the approved epic ID. The main chat starts eligible features using the parallel workflow. Each feature keeps its own branch for manual merge.
3. Run `/status EP-001` to see progress, open decisions and which branches are ready to merge. Run the implement command again to resume after a decision or merge. The epic closes after its required changes reach `main` and the combined outcome passes its checks.

## Installation

### Quick Install (Universal)

```bash
./installers/install.sh
```

This script detects your available agent runtime and installs skills to the appropriate global or project-local paths.

### Per-Platform Installation

```bash
# OpenCode
./installers/install-opencode.sh

# Claude Code
./installers/install-claude-code.sh

# OpenAI Codex
./installers/install-codex.sh

# Cursor
./installers/install-cursor.sh

# Open WebUI / LibreChat
./installers/install-openwebui.sh
```

## Platform-Specific Skill Paths

| Platform | Project Local Paths | Global User Paths |
|---|---|---|
| **OpenCode** | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` |
| **Claude Code** | `.claude/skills/`, `.agents/skills/` | `~/.claude/skills/`, `~/.agents/skills/` |
| **OpenAI Codex** | `.agents/skills/` (repo root and above) | `$HOME/.agents/skills/` |
| **Cursor** | `.agents/skills/` or workspace settings | User's `.agents/skills/` |
| **GitHub Copilot CLI** | `.agents/skills/` | `~/.agents/skills/` |
| **Open WebUI / LibreChat** | Project-local via Computer agent config | Depends on Computer deployment |

## Using the Python Tools

Install the package and its dependencies:

```bash
pip install -e ".[tools]"
```

Then import any tool module directly:

```python
from tools.maths import calculator
from tools.weather import weather_query
# Use with your LangChain-based agent harness
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Lint
ruff check .

# Format
ruff format .

# Test
pytest
```

## License

MIT — except where noted (most skills are Apache-2.0, which is MIT-compatible). See individual skill `SKILL.md` files for their specific license terms.
