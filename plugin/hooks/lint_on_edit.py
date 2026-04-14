#!/usr/bin/env python3
"""
PostToolUse hook — auto-lint Python files after write/edit.

Non-blocking: always exits 0.
Requires `uv` and `ruff` in the environment.
"""
import json
import subprocess
import sys
from pathlib import Path


def main() -> None:
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path or not file_path.endswith(".py"):
        sys.exit(0)

    path = Path(file_path)
    if not path.exists():
        sys.exit(0)

    result = subprocess.run(
        ["uv", "run", "ruff", "check", "--fix", str(path)],
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        print(f"[harness:lint] {result.stdout.strip()}")
    if result.stderr.strip():
        print(f"[harness:lint] {result.stderr.strip()}")

    sys.exit(0)  # always non-blocking


if __name__ == "__main__":
    main()
