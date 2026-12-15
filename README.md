# `agent-governance`

Shared Antigravity governance rules and project templates synced across `toniabomserv`, `nobara-1`, CachyOS laptop, and `steamdeck`.

## Structure
- `global/rules/` — Symlinked into `~/.gemini/config/rules/` on each machine (`multi-agent-core.md`, `multi-agent-policy.md`, `swarm-policy.md`, `git-workflow.md`, `filesystem-and-security.md`, `software-ethic.md`, `refactoring-policy.md`). Shared automatically by both Antigravity App (AppImage) and Antigravity CLI (`agy`).
- `templates/` — Starting templates for new repositories (`AGENTS.md.template`, `.gitignore.base`, `SPEC.md`).
- `install_global_rules.sh` — Idempotent script to symlink all `global/rules/*.md` into `~/.gemini/config/rules/` (and clean up legacy `~/.gemini/rules/` symlinks).

## Setup on a Machine
```bash
git clone https://github.com/Murbellass/agent-governance.git <path/to/agent-governance>
<path/to/agent-governance>/install_global_rules.sh
```
*(e.g., `/mnt/fast/Antigravity/agent-governance` on `toniabomserv`, or `~/Antigravity/agent-governance` on `nobara-1` / laptop.)*

## New Project Bootstrap
1. Create the repository on NVMe (`/mnt/fast/Antigravity/<project>/`), never on `/mnt/storage/gdrive_mirror/`.
2. Run `git init -b main`.
3. Copy `templates/.gitignore.base` to `.gitignore`, add project-specific ignores (e.g., `.nexus_api_key`, `/bin/`, `*.AppImage`), and commit it as the baseline on `main`.
4. Branch per `git-workflow.md` (`chore/standardize-governance`), copy `templates/AGENTS.md.template` to `AGENTS.md` (~30 lines), and add any project-specific `.agents/rules/` or `.agents/skills/`.
5. Review whether the new project's `README.md`, `AGENTS.md`, or runbooks should be added to `/mnt/fast/docker/stacks/scripts/sync-targets.conf` for the Google Drive mirror.

## Syncing Across Machines
After updating rules on one machine (`git push`), run `git pull` in `agent-governance` on your other machines (`toniabomserv`, `nobara-1`, CachyOS laptop, `steamdeck`) and re-run `./install_global_rules.sh` if new rule files were added.

## License
Licensed under the [MIT License](LICENSE).
