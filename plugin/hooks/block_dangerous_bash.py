#!/usr/bin/env python3
"""
PreToolUse hook — blocks dangerous bash commands.

Reads tool input from stdin as JSON.
Exits 2 with message to block execution.
Exits 0 to allow.
"""
import json
import re
import sys


BLOCKED_PATTERNS = [
    # Destructive git ops
    r"git\s+reset\s+--hard",
    r"git\s+checkout\s+--",
    r"git\s+clean\s+-[a-zA-Z]*f",
    r"git\s+push\s+--force(?!-with-lease)",
    # Destructive filesystem
    r"rm\s+-[a-zA-Z]*r[a-zA-Z]*f",   # rm -rf and variants
    r"rd\s+/[sS]",                    # Windows rd /s
    r"rmdir\s+/[sS]",                 # Windows rmdir /s
    r"Remove-Item\s+.*-Recurse.*-Force",
    r"del\s+/[fFsS]",
    # AI attribution trailers (must never appear in commits)
    r"Co-Authored-By:\s*(claude|codex|gpt|chatgpt|anthropic|openai)",
    r"Generated-By:\s*(claude|codex|gpt)",
]

COMPILED = [re.compile(p, re.IGNORECASE) for p in BLOCKED_PATTERNS]


def check_command(command: str) -> str | None:
    for pattern in COMPILED:
        if pattern.search(command):
            return pattern.pattern
    return None


def main() -> None:
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        sys.exit(0)  # can't parse — allow

    tool_input = data.get("tool_input", {})
    command = tool_input.get("command", "")

    matched = check_command(command)
    if matched:
        print(
            f"[harness] BLOCKED: command matches dangerous pattern: {matched}\n"
            f"Command: {command[:200]}\n"
            "To proceed, run the command manually in a terminal after confirming intent."
        )
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
