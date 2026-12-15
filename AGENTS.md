# Workspace Rules (`AGENTS.md`)

Authoring defaults for maintaining shared global rules (`global/rules/`) and project templates (`templates/`) in `agent-governance`.

## Ideal State
We are never "done," but every rule and template should move our human–AI collaboration closer to this state—and never away from it:

- **Aligned Without Being Unfettered:** Agents consistently pull toward the project's long-term vision while staying firmly bounded by human intent, clear checkpoints, and honest uncertainty—never overreaching, guessing silently, or mistaking capability for authority.
- **Effortless, Earned Guardrails:** Guidance feels lightweight, clear, and proportional to real risk. Every constraint earns its keep by preventing actual failure modes rather than adding ceremony or noise.
- **Human Sovereignty & Understanding:** The human architect always retains full ownership, situational awareness, and final judgment—never waking up to mysterious complexity, lost context, or systems they can no longer reason about.
- **Co-Evolving & Self-Simplifying:** Governance is not a static rulebook. As tools, models, and habits mature, we learn from real friction—tightening what matters, retiring constraints that no longer serve, and refining the building blocks so working together gets calmer and more capable over time.

## Governance Philosophy: Compass & Brakes
Governance balances two realities:
- **The Compass (`Ideal State`):** Project `AGENTS.md` files define a long-term experiential vision so every change pulls in a coherent direction rather than accruing ad-hoc patches.
- **The Brakes (`global/rules/` & Gates):** Current AI systems have real limitations—context drift, overconfident assumptions, blind spots across system boundaries, and no real-world accountability. Agents are **bounded, human-steered tools, not autonomous peers or full partners** in achieving the Ideal State.
- **Authoring Balance:** Rules must never let agents chase the Ideal State unfettered. Keep `always_on` guardrails crisp and enforceable (human gates, narrow scope, explicit verification), and keep directional vision non-prescriptive so the human architect—not the model—decides when and how to evolve the system.

## 1. Placement & Context-Budget Ladder
Place every new governance item in the lowest-cost tier that still enforces the invariant:
1. **Deterministic Enforcement (`global/hooks/`, `.agents/hooks.json`, `.githooks/`, CI — `0` tokens):** Mechanical, high-risk, or easily checked invariants (secrets protection, forbidden paths, `main` edit/commit gates, syntax/lint/frontmatter validation).
2. **`global/rules/` (`trigger: always_on`):** Universal hard guardrails across all machines/repos only. Keep each edit to a single tight clause; prefer condensing over appending.
3. **`global/rules/` (`trigger: model_decision`):** Heavy conditional policies (e.g., orchestration, swarm, ethics) that cost `0` always-on tokens until loaded.
4. **Project `AGENTS.md` / `.agents/rules/`:** Repo-specific invariants, paths, test commands, and environment boundaries (never leak repo-specific paths, filenames, or service names into `global/rules/`).
5. **Project `.agents/skills/<name>/SKILL.md`:** Multi-step runbooks, tool chains, and domain procedures (`0` rule-budget tokens; ~30-token index entry).

## 2. Authoring Standards
- **No Ephemeral or Brittle References:** Never include session/plan labels (`Phase X`, `Pass N`, `Part A`) or fragile filenames in rules or templates; state the underlying invariant.
- **No Duplication:** Do not repeat `agy-customizations` mechanics, generic coding advice, or prose already covered by another rule—cross-reference instead.
- **Canonical Repo Edits Only:** Always edit files in this repo on a feature branch from `main`—never edit `~/.gemini/config/rules/*` directly without branching here.
- **Template & Inventory Parity:** When adding, renaming, or removing a file under `global/rules/`, update the rule list in `README.md` and `templates/AGENTS.md.template`, and re-run `./install_global_rules.sh` to refresh symlinks and prune stale ones.
- **Semantic Compression Pass:** During governance updates and reviews, evaluate new and existing verbose prose for opportunities to tighten into `Canonical Term + 1-line Operational Hook` (across any domain—e.g., `fail-closed`, `idempotent`, `YAGNI`, `Gemba`) and suggest candidates to the user before rewriting—probing uncertain edits with `semantic-compression-test`, logging source lineage in `ATTRIBUTION.md` (`0` tokens), and never compressing hard mechanical brakes or numeric thresholds into bare buzzwords.
- **Double-Loop Sunset:** After major model/tooling upgrades, retire rules that no longer prevent real failures or can move to 0-token hooks.

## 3. Verification Before Handoff
- Run `python3 -B scripts/validate_governance.py --check-symlinks` to verify YAML frontmatter (`trigger` + `description`), per-file `< 24 KB` cap, aggregate `always_on` budget, `hooks.json` structure, and `~/.gemini/config/` symlinks.
- Run `python3 -B -m unittest discover -s scripts/tests -v` and `bash -n install_global_rules.sh .githooks/pre-commit`.
- For new project bootstraps, check whether top-level docs (`README.md`, `AGENTS.md`, runbooks) should be added to `/mnt/fast/docker/stacks/scripts/sync-targets.conf`.
