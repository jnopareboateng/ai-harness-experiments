# Project Memory

Last Updated: Friday, 10-04-2026, 4:11 pm

## Durable Facts

- `harness-exp` is a sandbox for validating agent harness behavior, not a production backend.
- The goal is to test long-horizon pair programming with Claude and Codex.
- The active phase is harness validation with emphasis on context retention, hook execution, commit hygiene, and push flow.
- `docs/PHASE_STATUS.md` is the operational test plan for the current phase.
- `docs/HARNESS_WORKSHOP.md` is the minimal teaching doc for the harness workshop loop.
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
