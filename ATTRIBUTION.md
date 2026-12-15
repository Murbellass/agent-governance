# Attribution & Conceptual Lineage (`ATTRIBUTION.md`)

`agent-governance` compresses operational guardrails into high-density **`Canonical Term + 1-line Operational Hook`** clauses so active rules stay light on context tokens. This file preserves full credit, primary authors, and source lineage at **0 context tokens**.

---

## 1. Iterative Improvement, Lean & Systems Frameworks

| Concept / Term | Primary Author(s) / Source | Where Applied |
| :--- | :--- | :--- |
| **PDCA (Plan–Do–Check–Act)** | Walter A. Shewhart & W. Edwards Deming | `multi-agent-core.md`, `multi-agent-policy.md` |
| **Toyota Production System (TPS) / Lean** (*Gemba*, *Poka-Yoke*, *Andon*, *Kaizen*, *A3 Thinking*, *Muda*) | Taiichi Ohno, Shigeo Shingo, Toyota | `multi-agent-core.md`, `templates/SPEC.md`, `README.md`, `scripts/validate_governance.py` |
| **Toyota Kata** (*Target Conditions*, *Obstacles Parking Lot*) | Mike Rother (*Toyota Kata*, 2009) | `templates/SPEC.md`, `stacks/scratch/IDEAL_STATE_GAPS.md` |
| **Theory of Constraints (TOC)** (*Bottleneck Subordination*, *WIP Caps*) | Eliyahu M. Goldratt (*The Goal*, 1984) | `multi-agent-policy.md` |
| **Cynefin Framework** (*Complicated vs. Complex*, *Probe–Sense–Respond*, *Chaotic*) | Dave Snowden (The Cynefin Co.) | `multi-agent-policy.md` |
| **Pre-Mortems** (*Prospective Hindsight*) | Gary Klein (*Performing a Project Premortem*, HBR 2007) | `multi-agent-core.md`, `templates/SPEC.md` |
| **Site Reliability Engineering (SRE)** (*Toil Tracking*, *Error/Noise Budgets*, *Blameless Postmortems*) | Google SRE — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Richard Murphy (*Site Reliability Engineering*, 2016) | `stacks/scratch/IDEAL_STATE_GAPS.md`, `multi-agent-core.md` |
| **Double-Loop Learning** (*Double-Loop Sunset*) | Chris Argyris (*Organizational Learning*, 1978) | `multi-agent-core.md`, `AGENTS.md`, `README.md` |
| ***Emergent Strategy*** (*Move at the Speed of Trust*, *Less Prep More Presence*, *Never a Failure Always a Lesson*, *Fractal*) | adrienne maree brown (*Emergent Strategy: Shaping Change, Changing Worlds*, AK Press, 2017) | `multi-agent-policy.md` (Speed of Trust / TOC + Probe–Sense–Respond), `AGENTS.md` |
| ***Holding Change*** (*Container Design / Making the Sustainable Path Easiest*, *Friction as Generative Data*) | adrienne maree brown (*Holding Change: The Way of Emergent Strategy Facilitation and Mediation*, AK Press, 2021) | `AGENTS.md` (0-token hooks/defaults philosophy & Sunset Reviews) |

---

## 2. Software Engineering Practices & Standards

| Concept / Standard | Origin / Reference | Where Applied |
| :--- | :--- | :--- |
| **YAGNI** (*You Aren't Gonna Need It*) | Extreme Programming (XP) — Kent Beck & Ron Jeffries | `multi-agent-core.md`, `multi-agent-policy.md` |
| **Characterization Testing** | Michael Feathers (*Working Effectively with Legacy Code*, 2004) | `refactoring-policy.md` |
| **Conventional Commits** | [conventionalcommits.org](https://www.conventionalcommits.org/) | `git-workflow.md`, `README.md` |
| **Mutualist Software Ethic & Digital Commons** | Open-source commons & mutualist stewardship traditions | `software-ethic.md` |

---

## 3. Referenced Open-Source Tooling

The templates, hooks, and CI workflows in this repository integrate or reference the following open-source projects:
- **[Ruff](https://github.com/astral-sh/ruff)** (Astral) — Python linting and formatting (`templates/ruff.toml`, `.githooks/pre-commit`, `templates/pre-commit-lightweight`, `templates/ci-python-mcp.yml`)
- **[Gitleaks](https://github.com/gitleaks/gitleaks)** (Zachary Rice & contributors) — Secret scanning in `.githooks/pre-commit`, `templates/pre-commit-lightweight`, `templates/ci-python-mcp.yml`
- **[Mypy](https://github.com/python/mypy)** — Static type checking (`templates/ci-python-mcp.yml`)
- **[Pytest](https://github.com/pytest-dev/pytest)** — Python test runner (`templates/ci-python-mcp.yml`, `templates/SPEC.md`, `templates/AGENTS.md.template`, `multi-agent-policy.md`)
- **[Rclone](https://github.com/rclone/rclone)** — Cloud/remote sync referenced in `filesystem-and-security.md` and secret-guard hooks
