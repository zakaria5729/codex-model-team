
# Codex Model Team

A reusable, project-local multi-agent setup for OpenAI Codex.

Codex Model Team provides specialized AI agents for software implementation,
architecture advice, codebase exploration, independent code review,
UI review, and documentation research.

Install it into any project with a single command and let Codex
automatically follow the Model Team workflow for non-trivial engineering tasks.

---

## Features

- Project-local Codex configuration
- Specialized custom agents
- Terminal command to change the model and reasoning effort for any role
- Reusable Model Team workflow skill
- Automatic project-level workflow instructions through AGENTS.md
- GitHub-based plugin marketplace
- One-command installation
- Bash installer and model command with no Python, Node.js, or Git dependency
- Existing AGENTS.md content is preserved outside the managed section
- Existing project configuration is preserved where supported
- Custom GitHub repository owner support
- No global Codex configuration modification

## Model Team

| Role | Default model | Default reasoning | Project settings file |
|---|---|---|---|
| Main implementation | GPT-6.2 Sol | Medium | `.codex/config.toml` |
| Complex implementation | GPT-6.2 Sol | High | `.codex/agents/complex-implementer.toml` |
| Architecture advisor | GPT-6.2 Astra | Medium | `.codex/agents/advisor.toml` |
| Local project explorer | GPT-6 Luna | Low | `.codex/agents/explorer.toml` |
| Independent code reviewer | GPT-6.2 Sol | Medium | `.codex/agents/reviewer.toml` |
| UI / screenshot reviewer | GPT-6.1 Terra | Low | `.codex/agents/ui-reviewer.toml` |
| Documentation researcher | GPT-6 Luna | Medium | `.codex/agents/docs-researcher.toml` |

### Change a role's model or reasoning effort

Run `./.codex/model-team set-model ROLE MODEL [--reasoning LEVEL]` from
the root of a project with Model Team installed. Use `main` for the main
Codex session or the agent's name for a specialist.

```bash
./.codex/model-team set-model main gpt-6.2-astra
./.codex/model-team set-model reviewer gpt-6.2-astra --reasoning high
```

The command saves the settings in your project. Omit `--reasoning` to keep
the role's current effort. Start a new Codex session to apply the change. Run
`./.codex/model-team set-model --help` to list the role names.
If the command is missing, follow [Updating Model Team](#updating-model-team).

### Edit the settings files directly

In your project, edit the top-level `model` and `model_reasoning_effort`
in the file listed for that role. To raise the reviewer's reasoning effort
to High, use these values in `.codex/agents/reviewer.toml`.

```toml
model = "gpt-6.2-sol"
model_reasoning_effort = "high"
```

Open a new Codex session from the trusted project to use your changes.
Reinstalling preserves customized agent files and main-session choices. Choose a model and reasoning
level available in your Codex client and workspace.

## Agent Responsibilities

### 1. Implementation

The main Codex session implements requested features and fixes bugs. It can
delegate difficult, bounded work to `complex-implementer` and integrates
and validates the resulting changes.

Responsibilities:

- Follow existing architecture and coding conventions.
- Keep changes focused.
- Avoid unnecessary refactoring.
- Handle edge cases.
- Add or update relevant tests.
- Run appropriate validation.

### 2. Advisor

Acts as a senior software architect and independent technical advisor.

Responsibilities:

- Analyze requirements and architecture.
- Evaluate implementation strategies.
- Identify technical risks and trade-offs.
- Recommend scalable and maintainable solutions.
- Challenge assumptions before implementation.

The advisor does not implement changes.

### 3. Explorer

Responsible for understanding the existing codebase.

Responsibilities:

- Search relevant files and symbols.
- Trace execution paths and dependencies.
- Understand data flows and architectural relationships.
- Identify potential impact areas.
- Return exact file and code references.

The explorer does not implement changes.

### 4. Reviewer

Performs independent code reviews after implementation.

Review priorities:

1. Functional bugs
2. Runtime crashes
3. Regression risks
4. Concurrency and lifecycle issues
5. Memory and performance issues
6. Security vulnerabilities
7. Missing test coverage

Findings should include the affected file, relevant line,
impact, and suggested fix.

The reviewer does not implement changes.

### 5. UI Reviewer

Focuses on UI implementation and visual quality.

Responsibilities:

- Inspect screenshots and UI behavior.
- Identify layout and visual inconsistencies.
- Review accessibility and usability.
- Suggest practical UI improvements.

### 6. Documentation Researcher

Researches external technical documentation.

Responsibilities:

- Find relevant official documentation.
- Verify API usage and compatibility.
- Research framework and library behavior.
- Provide source references.
- Distinguish verified information from assumptions.

---

## Architecture

```text
codex-model-team/
│
├── .codex/
│   ├── config.toml
│   ├── model-team
│   └── agents/
│       ├── advisor.toml
│       ├── complex-implementer.toml
│       ├── explorer.toml
│       ├── reviewer.toml
│       ├── ui-reviewer.toml
│       └── docs-researcher.toml
│
├── .agents/
│   └── plugins/
│       └── marketplace.json
│
├── plugins/
│   └── codex-model-team/
│       ├── plugin.json
│       ├── .codex-plugin/
│       └── skills/
│           └── model-team/
│               ├── SKILL.md
│               └── references/
│
├── scripts/
├── tests/
├── install.sh
└── README.md
```

### Plugin vs. custom agents

The plugin packages the reusable Model Team workflow skill.

Custom agents are maintained separately as project-local TOML files
under `.codex/agents/`.

The installer copies these agent definitions into the target project.

---

## Installation

### Requirements

- OpenAI Codex CLI
- Bash
- curl
- tar
- Standard Unix utilities
- `jq` when the project already has `.agents/plugins/marketplace.json`, including on reinstall

The Bash installer and `model-team` command run without Python, Node.js, or Git.
The maintainer validation and test commands use Python 3.11 or newer.

### One-command installation

The official repository is:

https://github.com/zakaria5729/codex-model-team

Open your terminal inside the project where you want to install Model Team.

Run:

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh | bash
```

That's it!

The installer automatically uses:

| Setting | Default |
|---|---|
| GitHub owner | `zakaria5729` |
| Repository | `codex-model-team` |
| Branch | `main` |

No username prompt is required.

### Install into a specific directory

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh \
  | bash -s -- --target /path/to/your/project
```

### Installation from a local repository clone

```bash
git clone https://github.com/zakaria5729/codex-model-team.git

cd codex-model-team

CODEX_MODEL_TEAM_SOURCE_DIR="$PWD" ./install.sh --target /path/to/your/project
```

This copies the agent templates and `model-team` command from your checkout.
The target project's marketplace entry points to the selected GitHub
repository and branch.

---

## Automatic Model Team Workflow

One of the main goals of Codex Model Team is to avoid requiring
users to manually request the Model Team skill for every task.

The installer automatically creates or updates a managed section
inside the target project's root `AGENTS.md`.

Codex reads project-level instructions automatically when working
inside the trusted project.

The instructions tell Codex to:

1. Understand the task and inspect the project.
2. Use `explorer` for non-trivial codebase investigation.
3. Use `advisor` for architecture and technical decisions.
4. Implement through the main Codex session and use `complex-implementer` for difficult, bounded implementation tasks when useful.
5. Use `reviewer` for independent review after meaningful changes.
6. Use `ui-reviewer` when visual inspection is relevant.
7. Use `docs-researcher` when external documentation is needed.
8. Report actual tests, findings, and remaining risks.

### Task-based delegation

Not every task needs every agent.

| Task | Recommended workflow |
|---|---|
| Simple typo or small change | Main Codex session |
| Multi-file feature | Explorer → Implementation → Reviewer |
| Complex implementation | Explorer → Advisor if needed → Complex Implementer → Main session integrates → Reviewer |
| Architecture change | Explorer → Advisor → Implementation → Reviewer |
| Production bug investigation | Explorer → Advisor → Implementation → Reviewer |
| UI redesign | Explorer → Implementation → UI Reviewer |
| Version-specific API integration | Explorer → Docs Researcher → Implementation → Reviewer |

These are workflow instructions, not a guarantee that Codex will
spawn every agent on every request.

### AGENTS.md protection

The installer uses these markers:

```markdown
<!-- BEGIN CODEX MODEL TEAM -->

Model Team instructions are managed here.

<!-- END CODEX MODEL TEAM -->
```

When the installer runs again:

- It updates only the managed Model Team section.
- Existing user instructions remain untouched.
- It does not duplicate the managed section.
- It stops if the markers are malformed or duplicated.

You can continue adding your own instructions outside these markers.

---

## Start Using Model Team

After installation:

```bash
cd /path/to/your/project

codex
```

Trust the project if Codex asks.

Start giving Codex normal engineering tasks.

You do not need to write:

```text
Use the Model Team skill for this task.
```

The project-level `AGENTS.md` provides persistent workflow guidance.

To inspect registered marketplaces:

```bash
codex plugin marketplace list
```

To inspect marketplace commands:

```bash
codex plugin marketplace --help
```

---

## Use a Different GitHub Owner

The default repository owner is `zakaria5729`.

If you fork this repository or maintain your own copy,
you can override the owner.

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh \
  | bash -s -- --username YOUR_GITHUB_USERNAME
```

You can also specify another repository or branch:

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh \
  | bash -s -- \
      --username YOUR_GITHUB_USERNAME \
      --repo codex-model-team \
      --ref main
```

### Change the owner later

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh \
  | bash -s -- --username NEW_OWNER
```

The installer saves the selected repository coordinates in:

```text
.codex/model-team.env
```

Example:

```text
owner=zakaria5729
repo=codex-model-team
ref=main
```

The saved configuration is project-local.

---

## What Gets Installed?

After installation:

```text
your-project/
│
├── AGENTS.md
│
├── .codex/
│   ├── config.toml
│   ├── model-team
│   ├── model-team.env
│   └── agents/
│       ├── advisor.toml
│       ├── complex-implementer.toml
│       ├── explorer.toml
│       ├── reviewer.toml
│       ├── ui-reviewer.toml
│       └── docs-researcher.toml
│
└── .agents/
    └── plugins/
        └── marketplace.json
```

The installer also configures the Model Team plugin
in the project-local Codex configuration.

### Existing project protection

The installer is designed to preserve existing project configuration.

- Existing root `AGENTS.md` content outside the managed section is preserved.
- Agent files that match a previous Model Team default are upgraded. Customized agent files are preserved.
- Existing main model settings are preserved.
- Existing project-level Codex settings are preserved.
- Existing marketplace plugins are retained when safe JSON merging is available.
- If an existing marketplace needs merging but `jq` is unavailable,
  the installer stops rather than overwriting it.

The installer does not modify global Codex configuration:

```text
~/.codex/config.toml
~/.codex/agents/
```

All custom agent configurations are project-local.

---

## Using Model Team on Another PC

You can share the target project's configuration through Git.

Commit these project-local files:

```text
AGENTS.md
.codex/config.toml
.codex/agents/
.codex/model-team
.codex/model-team.env
.agents/plugins/marketplace.json
```

On another PC:

1. Install Codex CLI.
2. Sign in to Codex.
3. Clone the target project.
4. Trust the project if prompted.
5. Start Codex from the project directory.

Codex authentication and account credentials are not included
in the project repository.

---

## Updating Model Team

To retrieve the latest agent templates and workflow instructions,
make sure `jq` is available and rerun the installer from your project root.

```bash
curl -fsSL https://raw.githubusercontent.com/zakaria5729/codex-model-team/main/install.sh | bash
```

The installer adds missing roles, refreshes the managed `AGENTS.md` section,
and updates agent files that match a previous default. It records installed
agent templates in `.codex/model-team-defaults/agents/` for future updates.
For a customized role, use the [Model Team table](#model-team) and the
[`set-model` command](#change-a-roles-model-or-reasoning-effort) to change its model.

---

## Uninstall

To remove Model Team from a project:

1. Remove the Model Team plugin configuration from `.codex/config.toml`.
2. Remove the Model Team entry from `.agents/plugins/marketplace.json`.
3. Remove the Model Team agent TOML files from `.codex/agents/`.
4. Remove `.codex/model-team`, `.codex/model-team.env`, and `.codex/model-team-defaults/`.
5. Remove only the section between the Model Team markers from root `AGENTS.md`.

Do not delete a marketplace file if it contains other plugins.

Do not delete other project instructions from `AGENTS.md`.

Codex manages its local plugin cache separately.

---

## Repository Validation

Maintainers can run repository validation scripts:

```bash
python3 scripts/validate_repository.py

python3 -m unittest discover -s tests -v
```

The Bash installer and the `model-team` command use Bash and standard
Unix tools. The maintainer test suite uses Python 3.11 or newer.

---

## Contributing

Contributions, bug reports, and feature suggestions are welcome.

If you fork this repository, use your own GitHub owner
with the `--username` option.

---

## License

MIT License.

See [LICENSE](LICENSE).
