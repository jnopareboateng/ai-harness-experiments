@AGENTS.md

## Claude Code

This file exists because Claude Code officially reads `CLAUDE.md`.
Project-wide rules live in `AGENTS.md`. Keep this file Claude-specific and short.

- Use `TodoWrite` for any non-trivial task.
- Keep Claude-specific instructions minimal and durable.
- Use `.claude/rules/` only when path-specific instructions clearly reduce noise.
- Use [docs/developer/agent_harness_setup.md](./docs/developer/agent_harness_setup.md)[L100:150] as the harness setup and install reference.
- Use hooks only for high-value control points:
  - destructive command blocking
  - secret detection
  - review gates for high-risk files
- Configure hooks via `.claude/settings.json` or the Claude Code config flow, not ad hoc in prompts.
- Run `scripts/agent_harness/validate_harness.py` on first use or when harness files change.
- Durable memory timestamps must use `Friday, 10-04-2026, 9:01 am` style exactly.
- Do not let auto memory become a second source of truth for project architecture.
- Keep repo instructions repo-local: do not depend on `~/.claude` or `~/.codex` for project-specific `AGENTS.md` or `CLAUDE.md` content.
- Prefer feature branches and single-idea commits; keep mixed-scope changes out of the same commit unless the coupling is explicit.
- Claude may edit `AGENTS.md`, `CLAUDE.md`, and `.claude/*` when improving durable repo-side agent tooling, but only with minimal, justified changes.

## Token and Context Discipline

- Use `/caveman` to switch to fragment-style output when token efficiency matters.
- Use `/compact` at ~60-70% context utilization or at natural task breakpoints. Typical result: 6x compression. Add to CLAUDE.md what must survive compaction (file list, test commands, active phase).
- Use `/clear` between fully unrelated tasks.
- Use `/worktree <branch>` to spin up an isolated parallel session on a named slice.

## MCP Servers

`.mcp.json` configures shared project MCP servers:

- `context7` for current library and framework documentation
- `postgres` for natural-language DB access when `DATABASE_URL` is set
- `github` for issue and PR access when `GITHUB_TOKEN` is set

Claude plugin and marketplace references:

- Claude hooks docs: <https://code.claude.com/docs/en/hooks>
- Claude MCP docs: <https://code.claude.com/docs/en/mcp>
- Claude plugins docs: <https://code.claude.com/docs/en/plugins>
- Official Anthropic plugin marketplace repo: <https://github.com/anthropics/claude-plugins-official>

Commit attribution is disabled in `.claude/settings.json`.
Even so, the durable rule is instruction-level:

- update `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` before commit or push when meaningful repo changes are included
