# Workspace Rules (`AGENTS.md`)

Authoring defaults for maintaining shared global rules (`global/rules/`) and project templates (`templates/`) in `agent-governance`.

## 1. Placement & Context-Budget Ladder
Place every new governance item in the lowest-cost tier that still enforces the invariant:
1. **`global/rules/` (`trigger: always_on`):** Universal hard guardrails across all machines/repos only. Keep each edit to a single tight clause; prefer condensing over appending.
2. **`global/rules/` (`trigger: model_decision`):** Heavy conditional policies (e.g., orchestration, swarm, ethics) that cost `0` always-on tokens until loaded.
3. **Project `AGENTS.md` / `.agents/rules/`:** Repo-specific invariants, paths, test commands, and environment boundaries (never leak repo-specific paths, filenames, or service names into `global/rules/`).
4. **Project `.agents/skills/<name>/SKILL.md`:** Multi-step runbooks, tool chains, and domain procedures (`0` rule-budget tokens; ~30-token index entry).

## 2. Authoring Standards
- **No Ephemeral or Brittle References:** Never include session/plan labels (`Phase X`, `Pass N`, `Part A`) or fragile filenames in rules or templates; state the underlying invariant.
- **No Duplication:** Do not repeat `agy-customizations` mechanics, generic coding advice, or prose already covered by another rule—cross-reference instead.
- **Canonical Repo Edits Only:** Always edit files in this repo on a feature branch from `main`—never edit `~/.gemini/config/rules/*` directly without branching here.
- **Template & Inventory Parity:** When adding, renaming, or removing a file under `global/rules/`, update the rule list in `README.md` and `templates/AGENTS.md.template`, and re-run `./install_global_rules.sh` to refresh symlinks and prune stale ones.

## 3. Verification Before Handoff
- Check `readlink -f ~/.gemini/config/rules/*.md` resolves cleanly into this repo's `global/rules/`.
- Verify every `global/rules/*.md` has valid YAML frontmatter (`trigger` + `description`), stays well under the `24 KB` per-file cap, and keeps aggregate always-on rules well within the `20K` token budget.
- For new project bootstraps, check whether top-level docs (`README.md`, `AGENTS.md`, runbooks) should be added to `/mnt/fast/docker/stacks/scripts/sync-targets.conf`.
