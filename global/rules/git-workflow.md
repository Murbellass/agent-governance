---
trigger: always_on
description: Git branching, worktree isolation, handoff, and rollback procedures
---

# Git & Worktree Operational Policy

## 1. Branch & Worktree Creation
- Never modify tracked files directly on `main`.
- **Gate 1:** Check `git status -sb`, `git branch`, and `git submodule status`; warn if not on `main`, if `main` is behind `origin/main` (when a remote exists), if uncommitted/untracked files or dirty submodules exist, or if unrelated local branches are present, and propose branching `<feat|fix|refactor>/<short-slug>` from `main` (plus isolated NVMe worktree paths if parallel per `multi-agent-policy.md`) for approval.
- Create single-agent branches from `main` with `git switch -c <feat|fix|refactor>/<short-slug> main`.

## 2. Agent Scope & Hygiene
- Agents only create branches/worktrees, inspect `git status` and `git diff`, and discard broken tracked edits with `git restore <file>`.
- Leave all `git add`, `git commit`, `git merge`, `git push`, `git reset --hard`, `git worktree remove`, and branch deletions (`-d`/`-D`) to the user.
- Clean up temporary scratch/probe files before handoff, and run `git diff --stat` and `git diff --check` to flag whitespace/conflict markers, unrelated formatting churn, stray debug code, or hardcoded local/user paths.
- Write permanent repo docs (`README.md`, runbooks, `ATTRIBUTION.md`) and suggested commit messages strictly around **actual functionality**—never leak ephemeral session/plan labels (`Phase X`, `Pass N`, `Part A`, `Milestone Y`).

## 3. End-of-Implementation Handoff
- Upon completing a full plan/artifact (or when explicitly asked), list every modified Git repository, its branch/worktree path (if any), changed files, and suggested commit message(s) as Conventional Commits (`type(scope): imperative summary` + 1–2 line *why* body). When a branch mixes distinct concerns (e.g., refactor vs. feature, or docs vs. code), group files into 2–3 atomic staged commits instead of one blob. For non-trivial branches, include a compact 4-bullet summary (**What / Why / Verified / Impact or Rollback**); for minor in-progress tweaks, only note that uncommitted changes remain.
- Note cleanup status: review `git worktree list`, `git branch --merged main` (plus any other leftover local branches), `git status -sb` (untracked files), and `git submodule status`; flag anything ready for removal or attention, and mark the current branch ready to merge & delete in VSCodium.
- Check whether any new projects or top-level docs (`README.md`, `AGENTS.md`, runbooks) should be added to `/mnt/fast/docker/stacks/scripts/sync-targets.conf` for the Google Drive mirror.
