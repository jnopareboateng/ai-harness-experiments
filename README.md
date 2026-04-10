# harness-exp

Sandbox repository for testing harness behavior, hook execution, session preload, commit flow, and push flow.

## What this repo is for

- edit a harmless file in `workshop/`
- verify Claude and Codex session setup
- verify git hook execution on commit and push
- keep memory and status notes current
- practice low-friction human-in-the-loop collaboration

## What this repo is not for

- production backend work
- PHI-bearing workflows
- legacy parity work
- long-lived application code

## Quick start

1. Run `uv run python scripts/agent_harness/validate_harness.py`.
2. Edit a file under `workshop/`.
3. Commit the change with a plain message.
4. Push to a disposable or local bare remote.
5. Inspect the hook output and update memory if the workflow changed.

## Notes

- `git config core.hooksPath .githooks` is already set in this repo.
- The sandbox keeps the same harness surface as `crm-service`, but the docs and memory are now oriented around testing.
- The harness is meant to stand on repo-local instructions alone; `~/.claude` and `~/.codex` should not be required to understand the repo contract.
- Preferred commit shape is one idea or one file cluster per commit on a feature branch.
- If you need to add config or workflow files, say so plainly before you do it.
