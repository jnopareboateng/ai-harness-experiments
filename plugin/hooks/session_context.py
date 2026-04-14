#!/usr/bin/env python3
"""
SessionStart hook — harness-exp plugin.

Runs harness validation and prints phase status + project memory
into agent context at the start of every session.
"""
import os
import subprocess
import sys
from pathlib import Path


def find_repo_root() -> Path | None:
    """Walk up from cwd to find the git repo root."""
    cwd = Path(os.environ.get("CLAUDE_CWD", os.getcwd())).resolve()
    for parent in [cwd, *cwd.parents]:
        if (parent / ".git").exists():
            return parent
    return None


def print_file_head(path: Path, label: str, lines: int = 60) -> None:
    if not path.exists():
        print(f"[harness] {label} not found at {path}")
        return
    content = path.read_text(encoding="utf-8", errors="replace").splitlines()
    print(f"\n=== {label} ===")
    print("\n".join(content[:lines]))


def run_validation(root: Path) -> None:
    validate_script = root / "scripts" / "agent_harness" / "validate_harness.py"
    if not validate_script.exists():
        # Try plugin-local copy
        plugin_root = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", ""))
        validate_script = plugin_root / "scripts" / "validate_harness.py"

    if not validate_script.exists():
        print("[harness] validate_harness.py not found — skipping validation")
        return

    result = subprocess.run(
        [sys.executable, str(validate_script)],
        capture_output=True,
        text=True,
        cwd=str(root),
    )
    output = (result.stdout + result.stderr).strip()
    if output:
        print(output)


def main() -> None:
    root = find_repo_root()
    if root is None:
        print("[harness] not inside a git repo — skipping session context")
        return

    run_validation(root)

    print_file_head(root / "docs" / "PHASE_STATUS.md", "PHASE STATUS")
    print_file_head(root / "memory" / "PROJECT_MEMORY.md", "PROJECT MEMORY")


if __name__ == "__main__":
    main()
