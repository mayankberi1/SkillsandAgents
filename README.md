# Skills & Agents Collection

The collection has **14 curated AI agent skills** (excluding the `software-development-*` workflow skills) that follow the [Agent Skills open standard](https://github.com/anthropics/agent-skills). It also has **19 LangChain-compatible Python tools** for integration with major AI coding agents.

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
| 12 | `software-development-coordinator` | Manage development stages, routine decisions, reviews, and local branch handoff |
| 13 | `google-tasks` | Find Google task lists and read open or completed tasks, due dates, and notes |
| 14 | `calendar` | Read Google Calendar events and busy times for a date range |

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

Use [software-development-coordinator](skills/software-development-coordinator/SKILL.md) in the main development chat. The coordinator owns the stages, routine decisions, and completion summary. Stage skills return their work and evidence for a separate coordinator review before the next stage. When you and the environment allow it, a separate reviewer can provide independent findings. Existing skill installers do not register command prompts. Add them to your app if you want to use them as commands.

- `/backlog <direction>`: use the coordinator and requirements skill to inspect evidence and prepare a ranked backlog. Approve the exact scope and rank before requirements work.
- `/plan <feature or backlog ID>`: use the coordinator and requirements skill to match or save the feature, then prepare requirements, applicable designs, and an iteration plan.
- `/plan next backlog item` or `/plan next feature`: select work from the approved queue using the saved execution mode.
- `/implement <feature or iteration ID>`: implement the approved work in its own branch and worktree. Run tests and reviews, then commit locally and report the branch for you to merge into local `main`. You handle any push. The same steps apply to each feature in a batch or epic.
- `/review <iteration ID>`: the coordinator runs the testing, code review, simplification, and security skills. Checks start automatically after coding and run in parallel when possible.

The target project's `docs/product-backlog.md` stores feature IDs, rank, scope, evidence, approvals, status, stage and lifecycle links. The main chat maintains the record when its tool access permits. Backlog approval does not replace later approvals. A direct feature request handles only that feature; saved queue state resumes through the approval, next and resume commands. The review report identifies who performed each check.

The coordinator applies your recorded preferences to routine choices. It asks you to approve material choices and records those approvals separately. The old `review-surrogate` and `software-development-workflow` names direct existing prompts to the coordinator. Tool permissions remain with your app.

In Codex, select `$software-development-coordinator` in the main chat. In OpenCode, you can use [the coordinator primary agent](agents/coordinator.md). After installing the skills, copy that file to `.opencode/agents/coordinator.md` in the project and select the coordinator as the primary agent. See the [OpenCode agent guide](https://opencode.ai/docs/agents/).

To start several features together:

1. Run `/backlog <direction>`. Ask for the number of features you want. Approve the list or the feature IDs you want to pursue.
2. Run `/implement parallel BL-041 BL-042 BL-043`, using your approved IDs. This starts each feature at its saved stage and follows the shared implementation steps. A separate agent handles each eligible feature when agent slots are available.
3. Answer questions that need your judgment. The coordinator applies your preferences to routine decisions and continues independent work while a feature waits. Use `/status` to see progress.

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
