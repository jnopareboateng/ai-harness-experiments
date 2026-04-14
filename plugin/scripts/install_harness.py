#!/usr/bin/env python3
"""
Harness installer — harness-exp plugin.

Scaffolds a target repo with the full agent harness:
  - .claude/settings.json (Claude Code config + SessionStart hook)
  - .codex/config.toml    (Codex config + MCP server)
  - .codex/hooks.json     (Codex hook policy)
  - .mcp.json             (shared MCP server config)
  - .githooks/pre-commit  (memory freshness gate)
  - .githooks/pre-push    (memory freshness gate)
  - scripts/agent_harness/ (validation and helper scripts)
  - memory/PROJECT_MEMORY.md
  - memory/UPDATE_LOG.md
  - docs/PHASE_STATUS.md  (if missing)
  - AGENTS.md             (if missing)

Usage:
    python install_harness.py [--target /path/to/repo] [--dry-run] [--force]

Options:
    --target    Target repo root. Defaults to cwd.
    --dry-run   Print what would be written without writing.
    --force     Overwrite existing files.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_SRC = PLUGIN_ROOT / "scripts"


def now_timestamp() -> str:
    """Return timestamp in harness format: Friday, 10-04-2026, 4:35 pm"""
    dt = datetime.now()
    day = dt.strftime("%A")
    date = dt.strftime("%m-%d-%Y")
    time = dt.strftime("%I:%M %p").lower().lstrip("0")
    return f"{day}, {date}, {time}"


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)


def write_file(path: Path, content: str, dry_run: bool, force: bool) -> None:
    if path.exists() and not force:
        print(f"  skip   {path.relative_to(path.parents[len(path.parts) - 2])} (exists; use --force to overwrite)")
        return
    if dry_run:
        print(f"  would write  {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote  {path}")


def copy_file(src: Path, dest: Path, dry_run: bool, force: bool) -> None:
    if dest.exists() and not force:
        print(f"  skip   {dest.name} (exists; use --force to overwrite)")
        return
    if dry_run:
        print(f"  would copy  {src.name} -> {dest}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    print(f"  copied {src.name} -> {dest}")


def install(target: Path, dry_run: bool, force: bool) -> int:
    ts = now_timestamp()
    print(f"\nInstalling harness into: {target}")
    print(f"Timestamp: {ts}\n")

    # ── .claude/settings.json ────────────────────────────────────────────
    claude_settings = {
        "attribution": {"commit": "", "pr": ""},
        "permissions": {"allow": ["Bash(*)"], "deny": []},
        "hooks": {
            "SessionStart": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": "uv run python scripts/agent_harness/session_context.py"
                        }
                    ]
                }
            ]
        }
    }
    write_file(
        target / ".claude" / "settings.json",
        json.dumps(claude_settings, indent=2) + "\n",
        dry_run,
        force,
    )

    # ── .codex/config.toml ───────────────────────────────────────────────
    codex_config = """\
[features]
codex_hooks = true

[mcp_servers.context7]
command = "uv"
args = ["run", "python", "scripts/agent_harness/run_npx_mcp.py", "-y", "@upstash/context7-mcp"]
startup_timeout_sec = 20
tool_timeout_sec = 90
enabled = true
"""
    write_file(target / ".codex" / "config.toml", codex_config, dry_run, force)

    # ── .codex/hooks.json ────────────────────────────────────────────────
    codex_hooks = {
        "SessionStart": [
            {
                "matcher": "startup|resume",
                "command": "uv run python scripts/agent_harness/session_context.py"
            }
        ],
        "PreToolUse": [
            {
                "matcher": "Bash",
                "command": "uv run python scripts/agent_harness/block_dangerous_bash.py"
            }
        ]
    }
    write_file(
        target / ".codex" / "hooks.json",
        json.dumps(codex_hooks, indent=2) + "\n",
        dry_run,
        force,
    )

    # ── .mcp.json ────────────────────────────────────────────────────────
    mcp_json = {
        "mcpServers": {
            "context7": {
                "command": "uv",
                "args": [
                    "run", "python",
                    "scripts/agent_harness/run_npx_mcp.py",
                    "-y", "@upstash/context7-mcp"
                ]
            },
            "postgres": {
                "command": "uv",
                "args": [
                    "run", "python",
                    "scripts/agent_harness/run_npx_mcp.py",
                    "-y", "@modelcontextprotocol/server-postgres",
                    "${DATABASE_URL}"
                ],
                "env": {"DATABASE_URL": "${DATABASE_URL}"}
            },
            "github": {
                "command": "uv",
                "args": [
                    "run", "python",
                    "scripts/agent_harness/run_npx_mcp.py",
                    "-y", "@modelcontextprotocol/server-github"
                ],
                "env": {"GITHUB_TOKEN": "${GITHUB_TOKEN}"}
            }
        }
    }
    write_file(target / ".mcp.json", json.dumps(mcp_json, indent=2) + "\n", dry_run, force)

    # ── .githooks/ ───────────────────────────────────────────────────────
    pre_commit_content = """\
#!/bin/sh
uv run python scripts/agent_harness/check_memory_freshness.py --mode pre-commit
"""
    pre_push_content = """\
#!/bin/sh
uv run python scripts/agent_harness/check_memory_freshness.py --mode pre-push
"""
    write_file(target / ".githooks" / "pre-commit", pre_commit_content, dry_run, force)
    write_file(target / ".githooks" / "pre-push", pre_push_content, dry_run, force)

    if not dry_run:
        for hook_file in ["pre-commit", "pre-push"]:
            hook_path = target / ".githooks" / hook_file
            if hook_path.exists():
                hook_path.chmod(0o755)

    # ── scripts/agent_harness/ ───────────────────────────────────────────
    agent_harness_dir = target / "scripts" / "agent_harness"
    for script_name in [
        "validate_harness.py",
        "check_memory_freshness.py",
        "run_npx_mcp.py",
        "session_context.py",
        "block_dangerous_bash.py",
        "lint_on_edit.py",
    ]:
        src = SCRIPTS_SRC / script_name
        # fall back to hooks dir for hook scripts
        if not src.exists():
            src = PLUGIN_ROOT / "hooks" / script_name
        if src.exists():
            copy_file(src, agent_harness_dir / script_name, dry_run, force)
        else:
            print(f"  missing source: {script_name} — skipping")

    # ── memory/ ──────────────────────────────────────────────────────────
    project_memory_content = f"""\
# Project Memory

Last Updated: {ts}

## Durable Facts

- This repo uses the harness-exp agent harness for long-horizon pair programming.
- The harness enforces session preload, hook execution, memory freshness, and commit hygiene.
- `docs/PHASE_STATUS.md` is the operational test plan for the current phase.
- `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` must stay current when workflow changes.
- Preferred commit shape: one idea or one file cluster per commit, on a feature branch.

## Current Test Focus

| Area | Expected proof |
|---|---|
| Harness readiness | validation script runs and surfaces setup issues early |
| Session preload | current phase and durable memory arrive in agent context at session open |
| Hook behavior | pre-commit and pre-push checks execute as intended |
| Memory freshness | status and memory refreshed before release actions |
"""
    write_file(target / "memory" / "PROJECT_MEMORY.md", project_memory_content, dry_run, force)

    update_log_content = f"""\
# Update Log

Last Updated: {ts}

## {ts}

- Harness installed via harness-exp plugin.
- Initial scaffold: `.claude/`, `.codex/`, `.githooks/`, `scripts/agent_harness/`, `memory/`.
"""
    write_file(target / "memory" / "UPDATE_LOG.md", update_log_content, dry_run, force)

    # ── docs/PHASE_STATUS.md ─────────────────────────────────────────────
    phase_status_content = f"""\
# Phase Status

Last Updated: {ts}

## Active Phase

Harness validation.

## Objective

Prove that Claude and Codex can work together in this repo over time without losing context,
skipping guardrails, or breaking commit and push hygiene.

## Test Matrix

| Test | What it validates | Pass criteria | Status |
|---|---|---|---|
| Harness readiness | repo setup is sane before work starts | validate_harness.py exits 0 | Planned |
| Session preload | phase and memory arrive in agent context | agent states active phase without guessing | Planned |
| Hook execution | git hooks actually run | pre-commit and pre-push fire | Planned |
| Memory freshness | durable memory stays current | memory updated before commit/push | Planned |
| Commit hygiene | commit metadata is clean | no Co-Authored-By trailers | Planned |
"""
    write_file(target / "docs" / "PHASE_STATUS.md", phase_status_content, dry_run, force)

    # ── AGENTS.md ────────────────────────────────────────────────────────
    agents_md_src = PLUGIN_ROOT.parent / "AGENTS.md"
    if agents_md_src.exists():
        copy_file(agents_md_src, target / "AGENTS.md", dry_run, force)
    else:
        write_file(
            target / "AGENTS.md",
            "# Agent Contract\n\nProject-wide rules for all agents. See harness-exp docs.\n",
            dry_run,
            force,
        )

    # ── CLAUDE.md ────────────────────────────────────────────────────────
    claude_md_content = """\
@AGENTS.md

## Claude Code

This file exists because Claude Code officially reads `CLAUDE.md`.
Project-wide operating rules live in `AGENTS.md` above. Keep this file Claude-specific and short.

### Hooks

- `SessionStart` → `scripts/agent_harness/session_context.py` (validation + phase + memory preload)
- `PreToolUse[Bash]` → `scripts/agent_harness/block_dangerous_bash.py` (hard block on destructive commands)
- `PostToolUse[Write|Edit]` → `scripts/agent_harness/lint_on_edit.py` (auto ruff, non-blocking)

Hooks are configured in `.claude/settings.json`. Do not reconfigure ad hoc in prompts.

### Memory timestamps

Durable memory entries must use this exact format:
`Friday, 10-04-2026, 9:01 am`

ISO timestamps will fail harness validation.

### Commit rules

- Update `memory/PROJECT_MEMORY.md` and `memory/UPDATE_LOG.md` before any commit or push that changes repo behavior.
- One idea per commit. No `Co-Authored-By` or AI attribution trailers.
- Prefer feature branches. Do not drift on `main`.

### Validation

Run before commit drills or after changing harness files:
```sh
uv run python scripts/agent_harness/validate_harness.py
```

Use `--strict` for a hard exit-1 gate.
"""
    write_file(target / "CLAUDE.md", claude_md_content, dry_run, force)

    # ── git config ───────────────────────────────────────────────────────
    if not dry_run:
        result = run_git(["config", "core.hooksPath", ".githooks"], cwd=target)
        if result.returncode == 0:
            print("  git config core.hooksPath .githooks  [ok]")
        else:
            print(f"  git config failed: {result.stderr.strip()}")

    print("\nHarness installed.")
    print("Next steps:")
    print("  1. Set local git identity:  git config user.name <name>  &&  git config user.email <email>")
    print("  2. Run validation:          uv run python scripts/agent_harness/validate_harness.py")
    print("  3. Open in Claude Code or Codex.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Install the agent harness into a repo.")
    parser.add_argument("--target", type=Path, default=Path.cwd(), help="Target repo root.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be written.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files.")
    args = parser.parse_args()

    target = args.target.resolve()
    if not target.exists():
        print(f"error: target {target} does not exist", file=sys.stderr)
        return 1

    return install(target, dry_run=args.dry_run, force=args.force)


raise SystemExit(main())
