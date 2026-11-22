---
trigger: always_on
description: File system, Google Drive mirror, Git placement, and secret protection boundaries across homelab machines
---

# File System & Security Boundaries

- **Git Repos on Local SSD/NVMe Only:** Never run `git init` or store `.git` directories inside `/mnt/storage/gdrive_mirror/` (the rclone Google Drive mount). Keep all Git repositories and worktrees on local NVMe/SSD storage (e.g., `/mnt/fast/` on `toniabomserv`, `~/Antigravity/` on `nobara-1` / laptop).
- **No Symlinks in Shared Google Drive Mirror:** The Google Drive mirror mount does not support symbolic links (`Input/output error`). Always use relative path lookups or helper functions.
- **Secrets Protection:** Never read, print, or commit `.nexus_api_key`, `.env`, `rclone.conf`, tokens, passwords, or `*.key` values. Use key-presence checks only without exposing secret contents.
- **Relative File References:** Always use `Path(__file__).resolve().parent` in Python scripts and `SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"` in Bash scripts so tools run cleanly regardless of which machine or user account invokes them.
