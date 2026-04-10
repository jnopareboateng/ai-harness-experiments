"""
PostToolUse hook: run ruff on any Python file written or edited.
Exits 0 always — lint output is informational, not blocking.
"""
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    tool_input = payload.get("tool_input") or {}
    file_path = str(tool_input.get("file_path") or "")
    if not file_path:
        return 0

    p = Path(file_path)
    if not p.exists() or p.suffix != ".py":
        return 0

    result = subprocess.run(
        ["uv", "run", "ruff", "check", "--fix", str(p)],
        capture_output=True,
        text=True,
    )

    if result.stdout.strip():
        print(result.stdout[:800])

    return 0


raise SystemExit(main())
