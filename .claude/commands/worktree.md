---
description: Set up a git worktree for parallel isolated development on a named slice
---

Set up a git worktree for isolated parallel development.

Usage: /worktree <branch-name>
Example: /worktree feature/general-calling-domain

Steps to execute:
1. Run: `git worktree add ../crm-<branch-name> -b <branch-name>`
2. Confirm the new directory was created at `../crm-<branch-name>`
3. Remind the user to run `uv sync` inside the new worktree before working
4. Remind the user to open a separate Claude Code session inside that directory: `claude` from `../crm-<branch-name>`

Rules for worktree sessions:
- Each worktree is fully isolated: separate working tree, separate branch, shared git history
- Do not edit files in the parent repo from inside a worktree session
- Run all dev tools (uv, pytest, ruff, mypy) from inside the worktree directory
- When done: `git worktree remove ../crm-<branch-name>` or let Claude auto-clean if no changes were made

Practical limit: 3-5 parallel worktrees before context-switching overhead exceeds benefit.
