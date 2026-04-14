---
name: harness-validate
description: Run harness validation and report status. Checks git hooks path, required files, and memory timestamps.
---

Run harness validation in the current repo.

```bash
uv run python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_harness.py"
```

If you see `[warn]` entries:

| Warning | Fix |
|---|---|
| `git core.hooksPath is <unset>` | `git config core.hooksPath .githooks` |
| `missing .claude/settings.json` | Run `/harness-install` to scaffold |
| `missing .codex/config.toml` | Run `/harness-install` to scaffold |
| timestamp format invalid | Update `Last Updated:` line to `Friday, 10-04-2026, 4:35 pm` style |

For a hard failure mode (exit 1 on any warning):
```bash
uv run python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_harness.py" --strict
```
