# `agent-governance`

Shared Antigravity governance rules and project templates synced across `toniabomserv`, `nobara-1`, and CachyOS laptop.

## Structure
- `global/rules/` — Symlinked into `~/.gemini/rules/` on each machine (`multi-agent-policy.md`, `git-workflow.md`).
- `global/templates/` — Starting templates for new repositories (`AGENTS.md.template`, `.gitignore.base`, `SPEC.md`).

## Setup on a Machine
```bash
git clone https://github.com/Murbellass/agent-governance.git /mnt/fast/Antigravity/agent-governance
mkdir -p ~/.gemini/rules
ln -sf /mnt/fast/Antigravity/agent-governance/global/rules/multi-agent-policy.md ~/.gemini/rules/multi-agent-policy.md
ln -sf /mnt/fast/Antigravity/agent-governance/global/rules/git-workflow.md ~/.gemini/rules/git-workflow.md
```

## Syncing Across Machines
After updating rules on one machine (`git push`), run `git pull` in `agent-governance` on your other machines (`toniabomserv`, `nobara-1`, CachyOS laptop) to sync immediately.
