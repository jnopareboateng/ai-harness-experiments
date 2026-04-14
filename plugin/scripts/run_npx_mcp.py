"""
Cross-platform MCP server launcher.

On Windows: cmd /c npx <args>
On Unix:    npx <args>

Usage:
    python run_npx_mcp.py -y @upstash/context7-mcp
"""

import os
import subprocess
import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: run_npx_mcp.py <npx args...>", file=sys.stderr)
        return 2

    npx_args = sys.argv[1:]
    command = ["cmd", "/c", "npx", *npx_args] if os.name == "nt" else ["npx", *npx_args]

    process = subprocess.run(command)
    return process.returncode


raise SystemExit(main())
