# Update Log

Last Updated: Friday, 10-04-2026, 4:35 pm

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
