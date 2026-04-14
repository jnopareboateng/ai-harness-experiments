---
name: harness-status
description: Show current phase status and project memory. Reads docs/PHASE_STATUS.md and memory/PROJECT_MEMORY.md.
---

Print the current harness phase and durable project memory.

Read and display:

1. `docs/PHASE_STATUS.md` — active phase, test matrix, proof conditions
2. `memory/PROJECT_MEMORY.md` — durable facts and current test focus
3. `memory/UPDATE_LOG.md` — last 20 lines of the update log

Then run a quick validation:
```bash
uv run python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_harness.py"
```

Summarize:
- Active phase
- Which tests are Planned / In Progress / Passed
- Any `[warn]` issues from validation
- What the next workshop loop step should be
