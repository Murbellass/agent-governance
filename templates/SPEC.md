# SPEC: <Feature or Fix Name>

## 1. Goal
<One-sentence functional outcome.>

## 2. File Scope & Escalation Boundary
- **Allowed Files (Create/Modify ONLY):**
  - `<path/to/target_file>`
  - `<path/to/test_file>`
- **Prohibited:** Do NOT modify `.env`, `*.sqlite`, neighboring stacks, or global Python packages. Halt and report to the Orchestrator if out-of-scope edits are required.

## 3. Interface & Runtime Contract
- **Inputs / Endpoints:** `<URL/port, timeout, or function signature>`
- **Outputs / Failure Action:** `<Expected JSON/status or error handling>`
- **Runtime:** Python `venv`/`uv` or existing container; Bash scripts must use `#!/usr/bin/env bash` and `set -eo pipefail`.

## 4. Black-Box Acceptance Criteria
- `<Exact runnable check: py_compile, pytest, or ./verify_stack.sh exits 0>`
