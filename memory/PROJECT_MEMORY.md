# Project Memory

Last Updated: Tuesday, 04-14-2026, 9:45 pm

## Durable Facts

- `harness-exp` is a sandbox for validating agent harness behavior, not a production backend.
- The goal is to test long-horizon pair programming with Claude and Codex.
- The active phase is harness validation with emphasis on context retention, hook execution, commit hygiene, and push flow.
- `docs/PHASE_STATUS.md` is the operational test plan for the current phase.
- `docs/HARNESS_WORKSHOP.md` is the full 15-section technical reference for the harness (PPTX-ready).
- `plugin/` is a distributable Claude Code plugin that installs the harness into any repo (18 files, tested).
- `install_harness.py` writes: `.claude/settings.json`, `.codex/config.toml`, `.codex/hooks.json`, `.mcp.json`, `.githooks/pre-commit`, `.githooks/pre-push`, `scripts/agent_harness/` (6 scripts), `memory/`, `docs/PHASE_STATUS.md`, `AGENTS.md`, `CLAUDE.md`.
- Codex CLI test confirmed: `gpt-5.4-mini` medium reasoning reads installed `AGENTS.md` and `.codex/config.toml` correctly and reports active phase without guessing.
- Global `~/.codex` MCP servers (stripe, vercel, supabase, huggingface) emit auth errors on startup — this is expected noise from the global config, not a harness issue.
- `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` must stay current when repo behavior or workflow changes.
- The repo should be understandable without repo-specific instruction files in `~/.claude` or `~/.codex`.
- Preferred commit shape is one idea or one file cluster per commit, usually on a feature branch.

## Current Test Focus

| Area | Expected proof |
|---|---|
| Harness readiness | validation script runs and surfaces setup issues early |
| Session preload | current phase and durable memory are in context up front |
| Hook behavior | pre-commit and pre-push checks execute as intended |
| Memory freshness | status and memory are refreshed before release actions |
| Long-horizon continuity | work survives interruption, compaction, and resumed sessions |
| Vanilla install proof | repo-local files carry the project contract without relying on home-directory instruction files |
| Plugin distribution | `plugin/` can be copied to any repo and installed with `install_harness.py` |
