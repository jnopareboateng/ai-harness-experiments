# Harness Workshop

This document is the technical reference for the `harness-exp` agent harness.
It covers every layer of the harness in enough depth to present or hand off without re-deriving state.

---

## 1. What the Harness Is

The harness is a **project-local control surface** that governs two agents -- Claude Code and Codex -- simultaneously.
It enforces session preload, hook execution, memory freshness, and commit hygiene from repo-local files alone.

**Proof condition**: the repo must be fully operable without project-specific instructions in `~/.claude` or `~/.codex`.
Everything required to understand and operate the harness lives inside this repository.

**Non-goals**: not a CI/CD pipeline; not a production backend; not a shared-branch workflow; not a PHI-bearing system.

---

## 2. Repo Shape

| Area | Purpose |
|---|---|
| `.claude/` | Claude Code config, hooks, commands |
| `.codex/` | Codex config: `config.toml`, `hooks.json`, `AGENTS.md` |
| `.githooks/` | Git-level commit and push guardrails |
| `scripts/agent_harness/` | Validation, memory freshness, MCP launcher |
| `docs/` | Sandbox setup, phase status, this file |
| `memory/` | Durable experiment notes |
| `workshop/` | Safe fixture files for drill edits |
| `worktrees/` | Isolated parallel development branches |

---

## 3. The Config Layer

Three files configure the harness. All are repo-local.

### `.claude/settings.json` (Claude Code)

```json
{
  "attribution": { "commit": "", "pr": "" },
  "permissions": { "allow": ["Bash(*)"], "deny": [] },
  "hooks": { "SessionStart": [{ "hooks": [{ "type": "command", "command": "uv run python .claude/hooks/session_context.py" }] }] }
}
```

Key behaviors:
- `attribution` is empty -- no `Co-Authored-By` trailers on commits or PRs
- `Bash(*)` allow-list gives full shell access (hooks enforce the guardrails)
- `SessionStart` hook fires `session_context.py` on every session open
- Plugins enabled: skill-creator, plugin-dev, github, context7, security-guidance, code-simplifier, feature-dev

### `.codex/config.toml` (Codex)

```toml
[features]
codex_hooks = true

[mcp_servers.context7]
command = "uv"
args = ["run", "python", "scripts/agent_harness/run_npx_mcp.py", "-y", "@upstash/context7-mcp"]
startup_timeout_sec = 20
tool_timeout_sec = 90
enabled = true
```

Key behaviors:
- `codex_hooks = true` activates `.codex/hooks.json`
- Context7 MCP is the Codex baseline -- no token required
- All MCP servers launched via `run_npx_mcp.py` for cross-platform compatibility

### `.mcp.json` (Shared -- both agents)

| Server | Auth required | Use |
|---|---|---|
| `context7` | None | Current library/framework docs at task time |
| `postgres` | `DATABASE_URL` env var | Natural-language DB access (optional) |
| `github` | `GITHUB_TOKEN` env var | PR, issue, repo access (optional) |

All three use `run_npx_mcp.py` -- a 22-line cross-platform launcher: `cmd /c npx` on Windows, `npx` on Unix.
This is load-bearing for Windows support.

---

## 4. AGENTS.md vs CLAUDE.md -- The Coexistence Model

```
AGENTS.md          <- shared project contract, read by both agents
CLAUDE.md          <- @AGENTS.md + Claude-specific overrides only
.codex/AGENTS.md   <- shared contract + Codex-specific operating model
```

**Rule**: project-wide operating rules live in `AGENTS.md`. Tool-specific config lives in `CLAUDE.md` or `.codex/AGENTS.md`.

**Why this split exists**: portability. A future agent or human reading `AGENTS.md` gets the full contract without tool lock-in.
Claude and Codex each extend it -- they do not replace it.

`CLAUDE.md` imports `AGENTS.md` via `@AGENTS.md` at the top. It then adds:
- hook configuration paths
- plugin manifest
- token and context discipline (`/caveman`, `/compact`, `/worktree`)
- MCP server list and reference links

`.codex/AGENTS.md` (~387 lines) is the Codex-side equivalent. It adds:
- full operating model (think independently, reason from first principles)
- subagent policy: default `gpt-5.4-mini` with medium reasoning
- worktree safety rules (verify directory and branch before starting work)
- git identity per-repo rules (never assume global config is correct)
- decision order: correctness, safety, clarity, maintainability, leverage, speed, cleverness

---

## 5. The Hook Layer

Three separate enforcement layers fire at different points in the workflow.

### Claude Code hooks (`.claude/hooks/`)

| File | Hook event | What it enforces |
|---|---|---|
| `session_context.py` | `SessionStart` | Runs harness validation; prints first 60 lines of `PHASE_STATUS.md` and `PROJECT_MEMORY.md` into context |
| `block_dangerous_bash.py` | `PreToolUse` | Blocks: `rm -rf`, `git reset --hard`, `git checkout --`, `git clean -fd`, `git push --force`, Windows equivalents, `Co-Authored-By:` trailers |
| `lint_on_edit.py` | `PostToolUse` | Auto-runs `uv run ruff check --fix` on any Python file written; non-blocking (exit 0 always) |

### Codex hooks (`.codex/hooks.json`)

```json
{
  "SessionStart": [{ "matcher": "startup|resume", "command": "...codex_session_context.py" }],
  "PreToolUse":   [{ "matcher": "Bash", "command": "...codex_pre_tool_use_policy.py" }]
}
```

Mirrors Claude's SessionStart and PreToolUse. Known gap: Codex Bash hook execution is incomplete on Windows.

### Git hooks (`.githooks/`)

```sh
# pre-commit
uv run python scripts/agent_harness/check_memory_freshness.py --mode pre-commit
# pre-push
uv run python scripts/agent_harness/check_memory_freshness.py --mode pre-push
```

Activated via `git config core.hooksPath .githooks` (already set in this repo).
Hard enforcement boundary: no commit or push succeeds if memory is stale.

---

## 6. The Script Layer

| Script | Lines | Role |
|---|---|---|
| `validate_harness.py` | ~148 | Checks `git core.hooksPath`, required file existence, timestamp format, optional graph report. Returns exit 1 with `--strict`. |
| `check_memory_freshness.py` | ~103 | Pre-commit/pre-push gate: blocks if non-memory files staged without updating memory files. Allowlist: `.githooks/`, `scripts/agent_harness/`. |
| `check_commit_hygiene.py` | ~95 | Advisory: warns on non-standard branch names and mixed-scope commits. Currently commented out. |
| `run_npx_mcp.py` | ~22 | Cross-platform MCP launcher: `cmd /c npx` on Windows, `npx` on Unix. |

---

## 7. The Memory System

Two files. Both enforced by git hooks. Both preloaded at SessionStart.

| File | Purpose | Format |
|---|---|---|
| `memory/PROJECT_MEMORY.md` | Durable facts about the project | Prose + table |
| `memory/UPDATE_LOG.md` | Timestamped event log of meaningful changes | Dated headings |

**Required timestamp format**: `Friday, 10-04-2026, 4:35 pm`
Validated by `validate_harness.py`. ISO timestamps will fail validation.

**Enforcement chain**:
1. Non-memory files are staged
2. `pre-commit` fires `check_memory_freshness.py`
3. Script checks whether `PROJECT_MEMORY.md` or `UPDATE_LOG.md` is also staged
4. If not -- commit is blocked with a clear error message

**Purpose**: survive context compaction, session interruption, and agent handoff without re-deriving state.
The SessionStart hook preloads both files so the agent has full context before the first message.

---

## 8. Session Preload -- Information Flow on Open

```
Session opens
  -> SessionStart hook fires
    -> validate_harness.py runs  (warns on issues, flags missing files)
    -> docs/PHASE_STATUS.md lines 1-60 printed to agent context
    -> memory/PROJECT_MEMORY.md lines 1-60 printed to agent context
  -> Agent has: active phase, test matrix, durable facts, known risks
  -> No re-deriving needed
```

This is the mechanism that makes long-horizon continuity work.
Without it, every session reconstructs state from scratch.

---

## 9. Commit Hygiene

| Rule | Enforcement | Mechanism |
|---|---|---|
| Memory updated before commit/push | Hard block | `check_memory_freshness.py` via `.githooks/pre-commit` and `pre-push` |
| No `Co-Authored-By` trailers | Hard block | `block_dangerous_bash.py` PreToolUse hook |
| One idea per commit | Advisory | `check_commit_hygiene.py` -- currently commented out |
| Standard branch naming | Advisory | Same script |
| Commit message plain and short | Convention only | `AGENTS.md` operating rules |

**Good commit shape**: one idea, one file cluster, one deliberate slice.

**Bad commit shape**: docs + hooks + feature code in one commit; unrelated fixes mixed; shared-branch drift.

Rule: if the commit is hard to describe in one plain sentence, it is too large.

---

## 10. Worktrees -- Parallel Isolation Model

Two worktrees under `worktrees/`: `flappy-backend` and `flappy-frontend`.

Each is a full git worktree on its own branch with a **complete copy of the harness config** (`.claude/`, `.codex/`, `.githooks/`, `.mcp.json`).

```sh
git worktree add worktrees/<branch-name> -b <branch-name>
# Or via slash command: /worktree <branch-name>
```

Each worktree has independent working state, independent branch, shared git history.
Changes in one worktree cannot bleed into another.

Practical limit: 3-5 parallel worktrees before context-switching overhead exceeds benefit.

---

## 11. The Test Matrix

All 9 tests are currently in **Planned** status. A full validation run has not yet been completed.

| Test | What it validates | Pass criteria |
|---|---|---|
| Harness readiness | repo setup is sane before work starts | `validate_harness.py` exits 0 without blocking errors |
| Session preload | phase and memory arrive in agent context early | agent states active phase and repo purpose without guessing |
| Small edit loop | harness supports ordinary pair-programming changes | a file in `workshop/` is edited cleanly and reviewably |
| Hook execution | git hooks actually run | pre-commit and pre-push fire and output is visible |
| Memory freshness | durable memory is kept current | memory files updated before commit/push when repo behavior changes |
| Commit hygiene | commit metadata is clean | no `Co-Authored-By` or AI attribution trailers |
| Push flow | repo can be published safely | push completes after hooks and memory checks pass |
| Long-horizon continuity | context survives interruption | multi-step task resumes after compaction without re-deriving the plan |
| Failure recovery | harness behaves predictably on bad input | failures surfaced clearly with an obvious next step |

---

## 12. The Workshop Loop

```
1. Read the current phase       ->  docs/PHASE_STATUS.md
2. Make one small edit          ->  workshop/ or any in-scope file
3. Run harness validation       ->  uv run python scripts/agent_harness/validate_harness.py
4. git add + git commit         ->  pre-commit hook fires, memory freshness checked
5. git push  (feature branch)   ->  pre-push hook fires
6. Record what changed          ->  update memory/UPDATE_LOG.md and memory/PROJECT_MEMORY.md
```

---

## 13. One-Time Local Setup

1. Install `uv` and Node 20+
2. Set local git identity:
   ```sh
   git config user.name minojosh
   git config user.email joshua@minohealth.org
   ```
3. Run `uv run python scripts/agent_harness/validate_harness.py`
4. Open repo in Claude Code or Codex
5. Trust the Codex `hooks.json` when prompted on first open
6. Set env vars if needed: `DATABASE_URL` (postgres MCP), `GITHUB_TOKEN` (github MCP)
7. Authenticate GitHub CLI if using the GitHub plugin: `gh auth login`

---

## 14. Known Enforcement Gaps

| Gap | Impact | Status |
|---|---|---|
| `check_commit_hygiene.py` is commented out in both git hooks | Branch naming and mixed-scope warnings do not fire | Known, advisory only |
| Codex `PreToolUse` Bash hook incomplete on Windows | Codex Bash policy not enforced on Windows | Known, partial mitigation via Claude hook |
| Plugins are client-level installs | Plugin availability cannot be guaranteed from repo config | By design (Claude Code limitation) |
| `validate_harness.py` does not block without `--strict` | Default run is non-blocking | By design; use `--strict` for hard gates |
| `graphify-out/backend-python/GRAPH_REPORT.md` is missing | Architecture review from knowledge graph unavailable | Optional; run graphify to generate |

---

## 15. Validation Commands

```sh
# Full harness check
uv run python scripts/agent_harness/validate_harness.py

# Strict mode (exit 1 on any warning)
uv run python scripts/agent_harness/validate_harness.py --strict

# Verify git hooks path
git config core.hooksPath

# Verify local git identity
git config user.name
git config user.email
```

