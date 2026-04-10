# Harness Experiment Boilerplate Standard

This repo is a sandbox for testing harness behavior, not the production CRM backend.

Use it to exercise:

- Claude hooks and session preload
- Codex project config and hook behavior
- git hook execution
- commit and push drills
- memory freshness checks
- safe workshop-style edits

## Non-Goals

- production backend implementation
- PHI-bearing workflows
- legacy parity work
- broad architecture changes
- long-lived application code

## Repo Shape

| Area | Purpose |
|---|---|
| `.claude/` | Claude-specific config and hooks |
| `.codex/` | Codex-specific config and hook policy |
| `.githooks/` | commit and push guardrails |
| `scripts/agent_harness/` | validation and session helpers |
| `docs/` | sandbox setup and status notes |
| `memory/` | durable experiment notes |
| `workshop/` | files to edit during drills |

## Operating Rules

1. Keep changes small and reversible.
2. Prefer fixture edits in `workshop/` when testing hooks.
3. Run `uv run python scripts/agent_harness/validate_harness.py` before commit or push drills.
4. Do not add secrets, tokens, or PHI.
5. Do not add new automation unless it proves value in this sandbox.
6. If you edit config or workflow files, say so plainly.
7. Keep the repo self-contained: do not rely on repo-specific instructions living in `~/.claude` or `~/.codex`.

## Test Loop

| Step | Action | What it proves |
|---|---|---|
| 1 | Edit a file under `workshop/` | write/edit hooks and session context |
| 2 | Run harness validation | baseline harness readiness |
| 3 | `git add` and `git commit` | commit path and pre-commit hook behavior |
| 4 | Push to a disposable or local bare remote | pre-push hook behavior |
| 5 | Review logs and memory updates | whether the workflow stayed explainable |

## Commit Hygiene

- keep commit messages short and plain
- group commits by one idea, file cluster, or deliberately small slice
- prefer feature branches for real work
- do not mix unrelated changes into one commit unless the coupling is structural and obvious
- update `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` before commit or push when meaningful repo changes are included

## Reminder

This repo exists to test how high-level agent-human harness collaboration behaves under real git actions, with minimal human in the loop.
