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

    tool_input = payload.get("tool_input") or {}
    command = str(tool_input.get("command") or "")
    lowered = command.lower()

    for pattern in BLOCKED:
        if pattern.lower() in lowered:
            print(
                json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": "PreToolUse",
                            "permissionDecision": "deny",
                            "permissionDecisionReason": f"Blocked dangerous command pattern: {pattern}"
                        }
                    }
                )
            )
            return 0

    if "git commit" in lowered and "co-authored-by:" in lowered:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": "Blocked commit command containing Co-Authored-By trailer text."
                    }
                }
            )
        )
        return 0

    return 0


raise SystemExit(main())
