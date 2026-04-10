# Phase Status

Last Updated: Friday, 10-04-2026, 3:08 pm

## Active Phase

Harness validation for long-horizon pair programming.

## Objective

Prove that Claude and Codex can work together in this repo over time without losing context, skipping guardrails, or breaking commit and push hygiene.

## Proof Conditions

- The repo must remain understandable from repo-local files alone.
- No project-specific instructions should be required in `~/.claude` or `~/.codex` for the harness to make sense.
- Commit shape should stay legible: one idea, one file cluster, or one small slice per commit.
- Real feature work should happen on feature branches, not on a drifting shared branch.

## In Scope

- session preload and context retention
- hook execution on commit and push
- memory freshness before handoff
- low-risk file edits under `workshop/`
- durable status and memory updates when the workflow changes
- long-horizon collaboration across compaction, interruption, and resumption

## Test Matrix

| Test | What it validates | Pass criteria | Status |
|---|---|---|---|
| Harness readiness | repo setup is sane before work starts | `uv run python scripts/agent_harness/validate_harness.py` completes without blocking errors | Planned |
| Session preload | the current phase and durable memory arrive in agent context early | both agents can state the active phase and repo purpose without guessing | Planned |
| Small edit loop | the harness can support ordinary pair-programming changes | a harmless file in `workshop/` is edited cleanly and reviewably | Planned |
| Hook execution | local git hooks actually run | pre-commit and pre-push hooks fire and their output is visible | Planned |
| Memory freshness | durable memory is kept current | `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` are updated before commit/push when repo behavior changes | Planned |
| Commit hygiene | commit metadata stays clean | commit message is plain and contains no `Co-Authored-By` or AI attribution trailers | Planned |
| Push flow | the repo can be published safely | push completes after hooks and memory checks pass | Planned |
| Long-horizon continuity | context survives interruption | a multi-step task can resume after compaction or a later session without re-deriving the plan | Planned |
| Failure recovery | the harness behaves predictably on bad input | hook or validation failures are surfaced clearly and the next corrective step is obvious | Planned |

## Validation Sequence

1. Validate the harness.
2. Confirm the active phase and test matrix are visible in the session.
3. Make a harmless edit under `workshop/` or another intentionally scoped area.
4. Commit with a plain message that matches the size of the change.
5. Push from an appropriate feature branch or disposable branch.
6. Record what the hooks reported.
7. Update memory if the workflow changed.

## Current Risk

The harness goals are clear, but the repo still needs a full run to prove that the docs match actual hook behavior end to end.
