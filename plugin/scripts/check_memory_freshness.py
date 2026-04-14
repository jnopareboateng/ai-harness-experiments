from __future__ import annotations

"""
Memory freshness gate — harness-exp plugin.

Used by .githooks/pre-commit and .githooks/pre-push.
Blocks commit/push if non-trivial files are staged without updating
memory/PROJECT_MEMORY.md or memory/UPDATE_LOG.md.

Usage:
    python check_memory_freshness.py --mode pre-commit
    python check_memory_freshness.py --mode pre-push
"""

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] if (Path(__file__).resolve().parents[2] / ".git").exists() \
    else Path.cwd()

MEMORY_FILES = {
    "memory/PROJECT_MEMORY.md",
    "memory/UPDATE_LOG.md",
}

ALWAYS_ALLOWED_WITHOUT_MEMORY = {
    ".githooks/pre-commit",
    ".githooks/pre-push",
    "scripts/agent_harness/check_memory_freshness.py",
    "plugin/scripts/check_memory_freshness.py",
}


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def changed_files_for_pre_commit() -> list[str]:
    result = git("diff", "--cached", "--name-only", "--diff-filter=ACMRD")
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def upstream_ref() -> str:
    candidate = git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    if candidate.returncode == 0:
        return candidate.stdout.strip()
    origin_main = git("rev-parse", "--verify", "origin/main")
    if origin_main.returncode == 0:
        return "origin/main"
    return "HEAD~1"


def changed_files_for_pre_push() -> list[str]:
    base = upstream_ref()
    result = git("diff", "--name-only", f"{base}..HEAD", "--diff-filter=ACMRD")
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def needs_memory_update(files: list[str]) -> bool:
    meaningful = [
        p for p in files
        if p not in MEMORY_FILES and p not in ALWAYS_ALLOWED_WITHOUT_MEMORY
    ]
    return bool(meaningful)


def has_memory_update(files: list[str]) -> bool:
    return any(p in MEMORY_FILES for p in files)


def fail(mode: str, files: list[str]) -> int:
    print(
        f"{mode} blocked: memory files must be updated when the codebase changes.",
        file=sys.stderr,
    )
    print("Required files:", file=sys.stderr)
    for p in sorted(MEMORY_FILES):
        print(f"  - {p}", file=sys.stderr)
    print("Changed files seen:", file=sys.stderr)
    for p in files:
        print(f"  - {p}", file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices={"pre-commit", "pre-push"}, required=True)
    args = parser.parse_args()

    files = (
        changed_files_for_pre_commit()
        if args.mode == "pre-commit"
        else changed_files_for_pre_push()
    )

    if not needs_memory_update(files):
        return 0
    if has_memory_update(files):
        return 0
    return fail(args.mode, files)


raise SystemExit(main())
