---
trigger: model_decision
description: Git branching, worktree isolation, commit hygiene, and rollback procedures
---

# Git & Worktree Operational Policy

## 1. Branch & Worktree Creation
- Never modify tracked files directly on `main`.
- For single-agent tasks, create a descriptive branch first: `git checkout -b <feat|fix>/<short-slug>`.
- For parallel multi-agent tasks, create an isolated worktree on local NVMe/SSD storage with strictly non-overlapping file write scopes:
  `git worktree add ../worktrees/<slug> -b <feat|fix>/<slug>` *(or `/mnt/fast/worktrees/<slug>` on `toniabomserv`)*
- Fresh worktrees omit `.venv/` and `.env`; symlink `.venv` from the main repo (or invoke its `pytest` binary directly) and keep `.env` mocked unless integration tests require it.
- If a subagent needs read access to a file inside another active subagent's write scope, the Orchestrator must wait until the owning subagent completes before granting access.

## 2. Staging & Commit Hygiene
- Inspect `git status` and `git diff` before every commit to confirm zero out-of-scope edits and zero plaintext credentials.
- Stage only files explicitly listed in the task scope (`git add <file1> <file2>`). Never run `git add .` or `git add -A`.
- Leave untracked scratch/probe scripts unstaged and clean up temporary probe files before final handoff.
- Antigravity worktree `.git` pointers reference the parent repo (often outside standard sandbox boundaries); when a repo uses Git submodules, commit the submodule before updating and committing the parent gitlink.

## 3. Failure Recovery & Two-Stage Teardown
- If a modification breaks tests, discard tracked edits with `git restore <file>` rather than stacking speculative patches.
- Never run `git reset --hard`, `git push --force`, `git branch -D`, or `rm -rf .git` without explicit user approval.
- Do NOT merge into `main`, push to remotes, or delete feature branches (`git branch -d`).
- **Teardown Sequence:** Remove the temporary worktree directory (`git worktree remove <path>`) after local verification passes, but retain the feature branch until the Lead Reviewer audits the diff, merges to `main`, and verifies in production.
- **End-of-Implementation Handoff:** Upon completing a full plan/artifact (or when explicitly asked), the main agent must list every modified Git repository, its branch, changed files, and a suggested commit message, and check whether any new projects or top-level docs (`README.md`, `AGENTS.md`, runbooks) should be added to `/mnt/fast/docker/stacks/scripts/sync-targets.conf` for the Google Drive mirror. For minor in-progress tweaks, only note that uncommitted changes remain.
