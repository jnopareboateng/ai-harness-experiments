from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ALLOWED_BRANCH_RE = re.compile(
    r"^(feat|fix|chore|docs|test|refactor|release|hotfix|wip)/.+$"
)
SUPPORT_ROOTS = {
    ".claude",
    ".codex",
    ".githooks",
    "docs",
    "memory",
    "scripts",
}


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def branch_name() -> str:
    result = git("branch", "--show-current")
    if result.returncode != 0:
        return ""
    return result.stdout.strip()


def staged_files() -> list[str]:
    result = git("diff", "--cached", "--name-only", "--diff-filter=ACMRD")
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def pushed_files() -> list[str]:
    upstream = git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    if upstream.returncode != 0:
        return []
    base = upstream.stdout.strip()
    result = git("diff", "--name-only", f"{base}..HEAD", "--diff-filter=ACMRD")
    if result.returncode != 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def top_level_root(path: str) -> str:
    first = path.split("/", 1)[0]
    return first.split("\\", 1)[0]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices={"pre-commit", "pre-push"}, required=True)
    args = parser.parse_args()

    current_branch = branch_name()
    if current_branch and current_branch != "HEAD" and not ALLOWED_BRANCH_RE.match(current_branch):
        print(
            f"[warn] branch '{current_branch}' does not follow the preferred feature-branch pattern "
            f"(feat/, fix/, chore/, docs/, test/, refactor/, release/, hotfix/, wip/).",
            file=sys.stderr,
        )

    files = staged_files() if args.mode == "pre-commit" else pushed_files()
    if not files:
        return 0

    roots = {top_level_root(path) for path in files}
    implementation_roots = sorted(root for root in roots if root not in SUPPORT_ROOTS)
    if len(implementation_roots) > 1:
        print(
            "[warn] this commit/push spans multiple implementation areas: "
            + ", ".join(implementation_roots)
            + ". Consider splitting by idea or file cluster if the changes are unrelated.",
            file=sys.stderr,
        )

    return 0


raise SystemExit(main())
