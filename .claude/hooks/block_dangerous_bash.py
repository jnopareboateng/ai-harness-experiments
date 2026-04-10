import json
import sys


BLOCKED = [
    "rm -rf",
    "git reset --hard",
    "git checkout --",
    "git clean -fd",
    "git clean -xfd",
    "git push --force",
    "git push --force-with-lease",
    "Remove-Item -Recurse -Force",
    "del /f /s /q",
    "cipher /w",
]


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    command = ""
    tool_input = payload.get("tool_input") or {}
    if isinstance(tool_input, dict):
        command = str(tool_input.get("command") or "")
    if not command and "command" in payload:
        command = str(payload.get("command") or "")

    for pattern in BLOCKED:
        if pattern in command:
            print(f"Blocked dangerous command pattern: {pattern}", file=sys.stderr)
            return 2

    lowered = command.lower()
    if "git commit" in lowered and "co-authored-by:" in lowered:
        print("Blocked commit command containing Co-Authored-By trailer text.", file=sys.stderr)
        return 2
    return 0


raise SystemExit(main())
