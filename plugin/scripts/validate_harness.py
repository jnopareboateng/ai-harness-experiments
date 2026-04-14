from __future__ import annotations

"""
Harness validation script — harness-exp plugin.

Checks that git core.hooksPath is set, required harness files exist,
and durable memory files have valid timestamps.

Usage:
    python validate_harness.py [--strict]

--strict exits 1 on any warning. Default is advisory only (exit 0).
"""

import argparse
import re
import subprocess
from pathlib import Path


# Resolve root from script location; supports both repo and installed-plugin contexts.
ROOT = Path(__file__).resolve().parents[2] if (Path(__file__).resolve().parents[2] / ".git").exists() \
    else Path.cwd()

TIMESTAMP_RE = re.compile(r"^[A-Za-z]+, \d{2}-\d{2}-\d{4}, \d{1,2}:\d{2} (?:am|pm)$")

REQUIRED_FILES = [
    Path("AGENTS.md"),
    Path("CLAUDE.md"),
    Path(".claude/settings.json"),
    Path(".codex/config.toml"),
    Path(".mcp.json"),
    Path(".githooks/pre-commit"),
    Path(".githooks/pre-push"),
]

TIMESTAMPED_FILES = [
    Path("memory/PROJECT_MEMORY.md"),
    Path("memory/UPDATE_LOG.md"),
    Path("docs/PHASE_STATUS.md"),
]


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def emit(level: str, message: str) -> None:
    print(f"[{level}] {message}")


def check_hooks_path() -> bool:
    result = git("config", "--get", "core.hooksPath")
    value = result.stdout.strip()
    if value == ".githooks":
        emit("ok", "git core.hooksPath is .githooks")
        return True
    emit(
        "warn",
        f"git core.hooksPath is {value or '<unset>'}; run `git config core.hooksPath .githooks`",
    )
    return False


def check_required_files() -> bool:
    ok = True
    for relative in REQUIRED_FILES:
        path = ROOT / relative
        if path.exists():
            emit("ok", f"found {relative}")
        else:
            emit("warn", f"missing {relative}")
            ok = False
    return ok


def first_matching_line(path: Path, prefix: str) -> str | None:
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return None


def check_timestamp_line(path: Path, label: str) -> bool:
    value = first_matching_line(path, "Last Updated:")
    if value is None:
        emit("warn", f"{label} is missing a Last Updated line")
        return False
    if TIMESTAMP_RE.match(value):
        emit("ok", f"{label} timestamp format is valid")
        return True
    emit(
        "warn",
        f"{label} timestamp `{value}` does not match `Friday, 10-04-2026, 9:01 am` style",
    )
    return False


def check_update_log_headings(path: Path) -> bool:
    ok = True
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.startswith("## "):
            continue
        heading = line[3:].strip()
        if heading == "Update Log":
            continue
        if TIMESTAMP_RE.match(heading):
            continue
        emit("warn", f"{path.name} heading `{heading}` does not match the durable timestamp format")
        ok = False
    if ok:
        emit("ok", f"{path.name} timestamp headings are normalized")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the agent harness setup.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any warning.")
    args = parser.parse_args()

    checks = [
        check_hooks_path(),
        check_required_files(),
    ]

    for relative in TIMESTAMPED_FILES:
        path = ROOT / relative
        if path.exists():
            checks.append(check_timestamp_line(path, str(relative)))
        else:
            emit("warn", f"missing {relative}")
            checks.append(False)

    update_log = ROOT / "memory" / "UPDATE_LOG.md"
    if update_log.exists():
        checks.append(check_update_log_headings(update_log))

    if all(checks):
        emit("ok", "harness validation passed")
        return 0

    emit("warn", "harness validation found issues")
    return 1 if args.strict else 0


raise SystemExit(main())
