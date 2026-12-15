# SPEC: <Feature or Fix Name>

## 1. A3 Context & Goal
- **Current Condition (Gemba):** <Observed live state / evidence at the point of activity.>
- **Root Cause / Hypothesis:** <Why the gap exists or what we expect to learn.>
- **Target Condition (Kata):** <Concrete, observable functional outcome.>

## 2. File Scope & Escalation Boundary
- **Allowed Files (Create/Modify ONLY):**
  - `<path/to/target_file>`
  - `<path/to/test_file>`
- **Doc Targets (Post-Review):** `none / skip` *(or list approved `*.md` / runbook paths)*
- **Prohibited:** Do NOT modify `.env`, `*.sqlite`, neighboring stacks, or global Python packages. Halt and report to the Orchestrator if out-of-scope edits are required.
- **Complexity Budget:** ~`<N files, +X/-Y LOC, 0 new deps/abstractions>` (halt if `> 2×` LOC with `> 50` extra lines or unplanned abstractions).
- **Pre-Mortem (High-Risk Only):** <If this breaks silently in 2 weeks, what are the top 1–2 likely causes?>

## 3. Interface & Runtime Contract
- **Inputs / Endpoints:** `<URL/port, timeout, or function signature>`
- **Outputs / Failure Action:** `<Expected JSON/status or error handling>`
- **Runtime:** Python `venv`/`uv` or existing container; Bash scripts must use `#!/usr/bin/env bash` and `set -eo pipefail`.

## 4. Black-Box Acceptance Criteria
- `<Exact runnable check: py_compile, pytest, or ./verify_stack.sh exits 0>`
