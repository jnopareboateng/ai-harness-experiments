# Update Log

Last Updated: Tuesday, 04-14-2026, 9:45 pm

## Friday, 10-04-2026, 3:08 pm

- Created the first explicit phase status for `harness-exp`.
- Added a concrete test matrix to `docs/PHASE_STATUS.md` covering harness readiness, preload, hooks, memory freshness, commit hygiene, push flow, long-horizon continuity, and failure recovery.
- Seeded durable memory so future sessions can recover the repo purpose and current validation focus quickly.

## Friday, 10-04-2026, 3:17 pm

- Added a vanilla-install proof condition so the harness contract is explicit even when `~/.claude` and `~/.codex` contain no repo-specific instructions.
- Documented preferred commit shape as one idea or one file cluster per commit on a feature branch.
- Added advisory commit hygiene warnings for branch naming and mixed-scope commits through repo hooks.

## Friday, 10-04-2026, 3:20 pm

- Moved the active home-layer instruction files out of `~/.claude` and `~/.codex` into `~/.agent-instruction-backups/2026-04-10-151959/` so the harness can be tested against a stripped home layer.
- Kept the backup names simple so restoration is just a rename or move back into place.

## Friday, 10-04-2026, 3:24 pm

- Added a minimal workshop doc at `docs/HARNESS_WORKSHOP.md` to teach the harness with a short loop, blockquotes, and commit-shape guidance.

## Friday, 10-04-2026, 4:35 pm

- Opened permissions in `.claude/settings.json`: allow `Bash(*)`, empty deny list, removed PreToolUse and PostToolUse hooks. SessionStart hook retained.
- Built Flappy Bird app: FastAPI backend (`flappy-bird/backend`) and HTML5 canvas frontend (`flappy-bird/frontend`) in worktrees.

## Tuesday, 04-14-2026, 9:10 pm

- Rewrote `docs/HARNESS_WORKSHOP.md` with full 15-section technical reference suitable for PPTX slides. Covers config layer, AGENTS.md/CLAUDE.md coexistence model, hook layer, script layer, memory system, session preload flow, commit hygiene, worktrees, and test matrix.
- Validated Codex `config.toml` and `hooks.json` spec against official docs. All harness claims confirmed correct.
- Built `plugin/` — a full Claude Code plugin packaging the harness for distribution to other teams:
  - `plugin/.claude-plugin/plugin.json` — manifest
  - `plugin/hooks/hooks.json` — SessionStart, PreToolUse (bash guard), PostToolUse (lint)
  - `plugin/hooks/session_context.py` — session preload
  - `plugin/hooks/block_dangerous_bash.py` — dangerous command guard
  - `plugin/hooks/lint_on_edit.py` — auto ruff on Python edits
  - `plugin/scripts/validate_harness.py` — validation script
  - `plugin/scripts/check_memory_freshness.py` — pre-commit/pre-push gate
  - `plugin/scripts/run_npx_mcp.py` — cross-platform MCP launcher
  - `plugin/scripts/install_harness.py` — one-shot harness installer for target repos
  - `plugin/skills/harness-install/SKILL.md` — install skill
  - `plugin/commands/harness-validate.md` — `/harness-validate` slash command
  - `plugin/commands/harness-status.md` — `/harness-status` slash command

## Tuesday, 04-14-2026, 9:45 pm

- Added `CLAUDE.md` template to `install_harness.py`. Installer now writes 19 files including CLAUDE.md with `@AGENTS.md` import and harness-specific Claude overrides (hook paths, timestamp format, commit rules).
- Fixed `UPDATE_LOG.md` scaffold: installer now writes `Last Updated:` line so validate_harness.py passes clean on fresh installs.
- Validated full install: `validate_harness.py --strict` passes with all `[ok]` on a fresh repo.
- Tested Codex CLI (`gpt-5.4-mini`, medium reasoning) against installed test repo:
  - Codex correctly read `AGENTS.md` and `.codex/config.toml`
  - Confirmed `codex_hooks = true` is loaded
  - Codex navigated to `docs/PHASE_STATUS.md` and returned active phase: "Harness validation"
  - Global MCP auth errors (stripe, vercel, supabase, huggingface) are from `~/.codex` global config, not from harness install — expected noise.
- Plugin install + Codex test complete. Ready for workshop loop run and team distribution.
