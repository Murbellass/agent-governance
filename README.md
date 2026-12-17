# `agent-governance`

Lightweight, multi-layer governance for AI coding assistants (Antigravity App/CLI and tool-agnostic `AGENTS.md` workflows). Designed around a **Compass & Brakes** philosophy: keep long-term vision clear, keep `always_on` context small, and back up mechanical safety rules with deterministic hooks and CI instead of relying on prompt compliance alone.

## Architecture & Repository Layout

- **`global/rules/`** — Symlinked into `~/.gemini/config/rules/`:
  - *Always-on:* `multi-agent-core.md` (human checkpoints, default read-only mode, 0-strike scope break, 2-strike halt), `git-workflow.md` (branching, diff hygiene, Conventional Commits, handoff), `filesystem-and-security.md` (local NVMe repos, secret protection, relative paths).
  - *Model-decision (`0` always-on tokens until needed):* `multi-agent-policy.md`, `swarm-policy.md`, `refactoring-policy.md`, `software-ethic.md`.
- **`global/hooks/`** — Symlinked into `~/.gemini/config/hooks.json` and `~/.gemini/config/hooks/`:
  - `hooks.json` + `pre_tool_guard.py`: Deterministic `PreToolUse` gates blocking secret reads/writes (`.env`, `*.key`, `*.pem`, `rclone.conf`), requiring `SPEC.md` on Builder `invoke_subagent` calls, prompting (`force_ask`) on direct `main` edits and Git state mutations (`commit`, `merge`, `push`, `reset --hard`), and denying bare `git push --force`.
- **`scripts/`** — `validate_governance.py` (frontmatter, byte/token budget, `hooks.json`, and symlink checks) and `scripts/tests/` (`unittest` suite for hooks and validator).
- **`.githooks/` & `.github/workflows/ci.yml`** — Commit-time and CI enforcement (`git diff --cached --check`, `gitleaks` with regex fallback, `ruff` with `py_compile` fallback, `main` branch guard with `*.md`/submodule exception, and governance validation).
- **`templates/`** — Portable starters for new personal or shared/work repositories:
  - `AGENTS.md.template`, `.gitignore.base`, `SPEC.md`
  - `ruff.toml`, `pre-commit-lightweight` (strict `main` protection for shared repos), `ci-python-mcp.yml` (Python/MCP CI with `ruff`, `mypy`, `pytest`, `gitleaks`).
- **`AGENTS.md` / `ATTRIBUTION.md`** — Governance authoring standards, Ideal State, and zero-token attribution for all borrowed methodologies and OSS tooling.
- **`install_global_rules.sh`** — Idempotent installer symlinking `global/rules/*.md`, `global/hooks/hooks.json`, and `global/hooks/` into `~/.gemini/config/` (and pruning stale links).

## Choosing the Right Layer (Hooks vs. Rules vs. Skills)

Place every new guardrail or workflow in the lowest-cost layer that reliably enforces it:

| Layer | Mechanism | Token Cost | Use When... |
| :--- | :--- | :--- | :--- |
| **1. Hard Gate** | `hooks.json`, `.githooks/`, CI | `0` | Rule is mechanical, high-risk, or deterministically checkable (secrets, syntax, `main` protection, forbidden paths). |
| **2. Global Rule** | `global/rules/*.md` | `always_on` or `0` (`model_decision`) | Universal habit across *all* repos/machines (Gate 1, Git hygiene, 2-strike halt). Keep repo-neutral. |
| **3. Repo `AGENTS.md`** | Root `AGENTS.md` | `always_on` (project) | Repo map, exact build/test/lint commands, and tool-agnostic boundaries (readable by Copilot, Gemini, Antigravity, etc.). |
| **4. Local Rule** | `.agents/rules/*.md` | `0` (`model_decision`) or small `always_on` | A complex subsystem has architectural invariants ("never break X when editing Y") that would bloat `AGENTS.md`. |
| **5. Local Skill** | `.agents/skills/<name>/SKILL.md` | `0` rule tokens (~30-token index) | Repeatable multi-step diagnostic runbook, safe-edit procedure, or tool workflow run more than twice. |

**Promotion heuristics:**
- Repeated a mistake twice? → **Hook** (if mechanical) or **Rule** (if judgment-based).
- Repeated a 4+ step procedure twice? → **Skill** (`SKILL.md`).
- `AGENTS.md` growing past ~150 lines? → Split subsystem invariants into a `model_decision` `.agents/rules/*.md`.
- Failure or friction repeated twice? → Push prevention down a rung (prose → test/hook) rather than adding more rule text (**Poka-Yoke**).
- Rule hasn't prevented a real failure after a model/tooling upgrade? → Retire or collapse it (**Double-Loop Sunset**).

## Setup on a Machine

```bash
git clone https://github.com/Murbellass/agent-governance.git <path/to/agent-governance>
cd <path/to/agent-governance>
./install_global_rules.sh
git config core.hooksPath .githooks
```

Optional single-binary CLI tools for full pre-commit lint and secret scanning (hooks fall back cleanly to `py_compile` + regexes if absent):
- **Arch / CachyOS:** `sudo pacman -S --needed ruff gitleaks`
- **Other OSes:** install [`ruff`](https://docs.astral.sh/ruff/) and [`gitleaks`](https://github.com/gitleaks/gitleaks) via your package manager.

## Bootstrapping a New Project

1. Initialize the repo on local SSD/NVMe (`git init -b main`).
2. Copy `templates/.gitignore.base` to `.gitignore` and commit as the baseline on `main`.
3. Copy `templates/AGENTS.md.template` to `AGENTS.md` and tailor paths, verification commands, and boundaries.
4. For shared/work Python repos, copy `templates/ruff.toml`, `templates/pre-commit-lightweight` (as `.githooks/pre-commit`), and `templates/ci-python-mcp.yml` (as `.github/workflows/ci.yml`), then activate with `git config core.hooksPath .githooks`.
5. Add project-specific `.agents/hooks.json`, `.agents/rules/`, or `.agents/skills/` only as complexity earns them.

## Verification

```bash
python3 -B scripts/validate_governance.py --check-symlinks
python3 -B -m unittest discover -s scripts/tests -v
bash -n install_global_rules.sh .githooks/pre-commit templates/pre-commit-lightweight
```

## Syncing Across Machines

After pushing updates (`git push`), run `git pull` on other machines and re-run `./install_global_rules.sh` whenever rule or hook files are added or removed.

## License

Licensed under the [MIT License](LICENSE).
