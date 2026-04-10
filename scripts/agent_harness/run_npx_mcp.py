import os
import subprocess
import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: run_npx_mcp.py <npx args...>", file=sys.stderr)
        return 2

    npx_args = sys.argv[1:]
    if os.name == "nt":
        command = ["cmd", "/c", "npx", *npx_args]
    else:
        command = ["npx", *npx_args]

    process = subprocess.run(command)
    return process.returncode


raise SystemExit(main())
