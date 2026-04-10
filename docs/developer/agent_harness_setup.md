# Agent Harness Setup

Last Updated: Friday, 10-04-2026, 9:59 am

## Purpose

This repo supports both Claude Code and Codex with a shared project contract and harness-specific controls.

Use this file when setting up a new machine or validating that both agents can operate safely in the repo.

## Vanilla Install Claim

This repository is designed to prove it can run from repo-local configuration rather than hidden project instructions in `~/.claude` or `~/.codex`.

That means:

- repo-specific instructions belong in the repo
- home-directory agent settings may exist, but they must not be required to understand this project
- the harness should still make sense if those home directories contain only user-global preferences
- the audience should not have to guess which rules came from the repo and which came from a private home profile

## Harness Map

| Surface | Repo file | What it does | Important limit |
|---|---|---|---|
| Shared instructions | `AGENTS.md` | canonical project rules for all agents | must stay concise and durable |
| Claude settings | `.claude/settings.json` | permissions, hooks, attribution, plugin enables | Claude-only |
| Claude shared MCP | `.mcp.json` | project-shared MCP servers | requires local env vars for secret-backed servers |
| Codex project config | `.codex/config.toml` | project-scoped MCP and feature flags | trusted project required |
| Codex hooks | `.codex/hooks.json` | session and Bash guardrails | Codex docs say hooks are currently disabled on Windows |
| Cross-agent commit hygiene | `AGENTS.md`, `CLAUDE.md`, `.githooks/` | commit messages stay plain and memory freshness is checked before commit and push | local git setup required |
| Commit shape policy | `AGENTS.md`, `CLAUDE.md`, `docs/PHASE_STATUS.md`, `.githooks/` | commits stay grouped by one idea or one file cluster and real work uses feature branches | advisory unless a repo-specific rule is added later |

## Required Baseline

| Capability | Why it is required | Config location |
|---|---|---|
| Harness validation | first-use check for hooks, timestamps, and missing harness files | `scripts/agent_harness/validate_harness.py` |
| Context7 MCP | current library and framework docs during implementation and review | `.mcp.json`, `.codex/config.toml` |
| Commit message policy | stop `Co-Authored-By` and AI trailer drift across agents | `AGENTS.md`, `CLAUDE.md` |
| Memory freshness guard | stop commits and pushes that skip durable memory updates | `.githooks/pre-commit`, `.githooks/pre-push` |
| Claude attribution disabled | stop Claude from adding commit and PR attribution by default | `.claude/settings.json` |
| Phase and memory preload | put current phase and durable project memory into agent context early | Claude hook, Codex hook |

## Recommended Plugins And Skills

These are the highest-value capabilities to have available when the repo is opened.

| Capability | Use it for | Status in this repo |
|---|---|---|
| GitHub plugin / MCP | PRs, issues, review threads, CI context, branch publishing | documented and optional |
| `gh` CLI + `gh auth login` | terminal-based repo and PR work when the plugin is not available | documented and optional |
| Context7 MCP | current framework and library docs | documented baseline |
| Build Web Apps plugin | any future web UI or dashboard surface | documented and optional |
| Hugging Face plugin | model, dataset, and eval workflows | documented and optional |
| `skill-creator` / `plugin-dev` | extending the harness itself | already enabled for Claude |

## Tool Classification

| Tool | Staging | Policy |
|---|---|---|
| GitHub plugin / MCP | Documented only | Install or enable it manually when you need repo, PR, or review context. |
| `gh` CLI | Optional install | Use `gh auth login` manually; do not wire auth into repo hooks. |
| Context7 MCP | Documented baseline | Configure it manually in the client; do not auto-install from the repo. |
| `graphify` | Optional install | Repo-local derived graph helper; keep the default scope on `backend/python + scripts`. |
| GitNexus | Documented only | Advanced optional graph/MCP tool; do not wire it into the default harness yet. |
| Auto-install behavior | Never | Hooks and session scripts must not install tools, plugins, or MCP servers. |

Operational preference:

- use GitHub plugin/MCP before raw `gh` or manual web inspection when the task is repo/PR/issue related
- use Context7 before generic web search for library and framework docs
- use `gh auth login` explicitly when you choose the CLI path
- do not install extra plugins just because they exist; tie each one to an actual workflow

## Claude Code

| Topic | Value |
|---|---|
| Canonical entrypoint | `CLAUDE.md` |
| Shared MCP source | `.mcp.json` |
| Hook source | `.claude/settings.json`, `.claude/hooks/` |
| Official hooks docs | <https://code.claude.com/docs/en/hooks> |
| Official MCP docs | <https://code.claude.com/docs/en/mcp> |
| Official plugins docs | <https://code.claude.com/docs/en/plugins> |
| Official marketplace repo | <https://github.com/anthropics/claude-plugins-official> |

Current repo policy:

- project-shared MCP servers are in `.mcp.json`
- plugin enables stay narrow and justified
- the official Anthropic plugin marketplace is registered in `.claude/settings.json`
- commit attribution is disabled
- hooks are used for narrow guardrails, not generic noise
- GitHub plugin/MCP is the preferred repo and PR surface when available
- git hooks enforce memory freshness before commit and push

## Codex

| Topic | Value |
|---|---|
| Canonical entrypoint | `AGENTS.md` |
| Project config | `.codex/config.toml` |
| Project hooks | `.codex/hooks.json` |
| Official hooks docs | <https://developers.openai.com/codex/hooks> |
| Official MCP docs | <https://developers.openai.com/codex/mcp> |
| Official plugins docs | <https://developers.openai.com/codex/plugins> |
| Plugin install model | user/client install via plugin browser; repo documents what is expected |

Current repo policy:

- Context7 is configured as the project MCP baseline
- Codex hooks are configured as extra guardrails for non-Windows environments
- commit message hygiene is maintained in shared instructions, not repo git hooks
- repo git hooks enforce memory freshness independent of agent harness
- GitHub-oriented Codex workflows should prefer the GitHub plugin capabilities already available in the Codex environment

## Shared MCP Servers

| Server | Purpose | Secret needed |
|---|---|---|
| `context7` | current library and framework documentation | no |
| `postgres` | DB inspection and schema-aware querying | `DATABASE_URL` |
| `github` | issue, PR, and repo operations | `GITHUB_TOKEN` |

Implementation note:

- the repo uses `scripts/agent_harness/run_npx_mcp.py` so `npx`-based MCP servers start correctly on Windows, macOS, and Linux
- only attach `postgres` to non-PHI or read-only databases that are safe for agent access
- keep `GITHUB_TOKEN` least-privileged; never give the harness a broader token than the task requires

## One-Time Local Setup

1. Ensure `uv`, Node.js, and `npx` are installed.
2. In this repo, run `git config core.hooksPath .githooks`.
3. Run `uv run python scripts/agent_harness/validate_harness.py`.
4. For Claude Code, open the repo and confirm `.claude/settings.json` is active.
5. For Codex, trust the repo so `.codex/config.toml` can be read.
6. Set `DATABASE_URL` and `GITHUB_TOKEN` only when you need the corresponding MCP servers.
7. Run `gh auth login` only if you plan to use the `gh` CLI path.

## Validation

| Check | Command |
|---|---|
| Harness readiness | `uv run python scripts/agent_harness/validate_harness.py` |
| Claude MCP list | `claude mcp list` |
| Codex MCP list | `codex mcp --help` then inspect configured servers in the client |
| Context7 launcher | `uv run python scripts/agent_harness/run_npx_mcp.py -y @upstash/context7-mcp --help` |
| Commit policy | inspect `AGENTS.md` and `CLAUDE.md` commit rules |
| Memory guard | `uv run python scripts/agent_harness/check_memory_freshness.py --mode pre-commit` |

## Enforcement Notes

- Claude attribution is disabled in config, but commit hygiene is primarily carried by instructions.
- Codex hooks are useful but not complete. Official docs say they currently intercept Bash only and are disabled on Windows.
- Plugin installation is client-level, not a reliable repo-enforced mechanism. Repo docs specify what should be installed and why.
- Harness scripts may warn about misconfiguration, but they must not install or mutate client tools.
- memory freshness is enforced by repo git hooks, not by relying on agent memory discipline alone
- commit scope and branch naming are currently advisory; the repo documents the preferred shape, but it does not yet hard-block every mixed-scope commit

## Knowledge Graph Options

| Tool | Fit for this repo | Recommendation |
|---|---|---|
| `graphify` | repo-local, low-surprise graph snapshots with readable markdown output | keep as the default optional graph tool |
| GitNexus | richer MCP-first graph tooling with queries, impact analysis, and rename support | document only for now; do not make it a harness dependency |

Reasoning:

- `graphify` is smaller, repo-local, and already validated on this codebase
- the `backend/python + scripts` scope is the useful default; full-repo snapshots are too legacy-heavy
- GitNexus is promising, but it adds another moving control plane and is not worth making mandatory for a regulated backend harness yet

Official sources:

- `graphify`: <https://github.com/safishamsi/graphify>
- `GitNexus`: <https://github.com/abhigyanpatwari/GitNexus>

Suggested optional adoption path for this repo:

| Step | Action |
|---|---|
| 1 | install `graphify` only when the team wants an architecture map refresh |
| 2 | prefer the `backend/python` scoped snapshot first; full-repo snapshots are legacy-heavy and noisier |
| 3 | generate `graphify-out/` as a disposable derived artifact, not a core source-of-truth directory |
| 4 | have agents read `graphify-out/backend-python/GRAPH_REPORT.md` before broad architecture review when that artifact exists |
| 5 | only fall back to the full-repo graph when you are explicitly tracing legacy interactions |
| 6 | keep GitNexus documented but off the default harness path until the team explicitly chooses a graph-MCP workflow and owns the extra surface |

Refresh policy:

- refresh graphs manually and on demand only
- do not run graph refresh on repo setup, checkout, pull, or commit
- regenerate after meaningful architecture or dependency changes, or when the report is known to be stale

Install references if the team chooses `graphify` later:

| Harness | Command |
|---|---|
| Shared repo env | `uv pip install --python .venv\\Scripts\\python.exe graphifyy` for a temporary local install |
| Shared repo env, durable | `uv add --dev graphifyy` if the team decides the dependency belongs in the project metadata |
| Build graph | `uv run python scripts/agent_harness/build_graphify_snapshot.py --scope backend-python` |

Repo-tested path for this repo:

| Task | Command |
|---|---|
| Install with `uv` | `uv pip install --python .venv\\Scripts\\python.exe graphifyy` |
| Build target graph | `uv run python scripts/agent_harness/build_graphify_snapshot.py --scope backend-python` |
| Build full repo graph | `uv run python scripts/agent_harness/build_graphify_snapshot.py --scope repo` |

Observed result on this repo:

- full repo graph worked, but it is dominated by `legacy/` and is too noisy for the rewrite by default
- `backend/python` scoped graph worked well and produced a useful `GRAPH_REPORT.md` for the new target code
- GitNexus is worth revisiting only if the repo later needs a richer MCP-native graph workflow than a markdown report can provide
