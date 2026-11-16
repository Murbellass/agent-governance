---
trigger: model_decision
description: Multi-agent orchestration, model routing, quota efficiency, and 2-strike escalation policy
---

# Multi-Agent Orchestration & Model Policy

Governs multi-agent runs, deep web research, and multi-file/Docker/SQLite changes. For single-file edits (`@file` / `Ctrl+I`) or quick Q&A, use `inherit` directly.

## 1. Model Routing & Quota-Efficiency Matrix

| Task Type | Primary Model | Subagent `Model` | When to Use |
| :--- | :--- | :--- | :--- |
| **Grep, indexing, log/transcript parsing** | **3.8 Flash (Low)** | `flash_lite` | Ultra-fast, near-zero Pool A cost; no synthesis needed. |
| **Doc review, boundary scouting, multi-query web research** | **Hydrogen (Low)** | `flash_lite` / `inherit` | Stronger single-pass synthesis on `compose.yml`, `.sh`, docs, and web results without bloating main context. |
| **Lead Orchestrator** | **Hydrogen (Medium)** | `inherit` | Planning, diff synthesis, multi-agent coordination in fewer turns. |
| **Routine code, unit tests, `verify_stack.sh`** | **3.8 Flash / Hydrogen (Med)** | `flash` | **3.8 Flash (Med)** for boilerplate/scripts; **Hydrogen (Med)** for multi-file specs. |
| **Complex async (`bot.py`), refactors, Standard Review** | **Hydrogen (High)** | `flash` | Extended thinking + fresh-context **Adversarial Review (< 300 lines)** without touching Pool B. |
| **Heavy Review (> 300 lines), race conditions, Systems Architect** | **Hydrogen (Extra)** | `inherit` | Max Pool A reasoning depth for large architectural choices before spending weekly **Argon** (`pro`) quota. |
| **2-strike escalation, protocol/SQLite redesigns, Systems Architect** | **Argon (Low / Med)** | `pro` | Pool B; **requires user approval** before escalating. Save **Argon (High)** for crypto/ground-up redesigns. |
| **Surgical regex/parser, crypto (`vouch.md`)** | **Claude Sonnet / Opus** | Explicit opt-in | Pool C; disabled by default unless explicitly requested by the user. |

## 2. Adversarial Reviewer Rules
- **Skip Review:** Docs-only edits, `.gitignore` updates, or single-file mechanical fixes passing `py_compile`/`pytest`/`verify_stack.sh`.
- **Standard Review:** Dispatch **Hydrogen (High)** (or **3.8 Flash High**) in a **fresh subagent context** for multi-file Python diffs, SQLite/auth/sanitization, or `*-compose.yml`/`workflow.json` changes (< 300 lines).
- **Heavy Review:** Use **Hydrogen (Extra)** (or **Argon Low/Med** if approved) for diffs > 300 lines or async concurrency changes.

## 3. 4-Step Execution Lifecycle & Dispatch Contract
1. **Scout (`flash_lite`, read-only):** Gather exact file paths, line ranges, and risks. Never dump raw `.env` values or > 1 MB logs.
2. **User Gate (Planning & `SPEC.md` Review):** Stop after Scout report, confirm verification target (if no tests exist yet, define `py_compile`, `bash -n`, `curl`, or a new test file), and—whenever the Orchestrator creates or edits a `SPEC.md` (from `agent-governance/templates/SPEC.md`)—prompt the user to review and approve it before dispatching Builders.
3. **Build (`flash` / `builder`):** Implement on a feature branch or `../worktrees/<slug>` (or `/mnt/fast/worktrees/<slug>` on `toniabomserv`) per `git-workflow.md`. Never use `inherit` on Builders.
4. **Review & Verify:** Run Adversarial Review (if non-trivial) + `py_compile`/`pytest`/`verify_stack.sh`, and clean up any temporary `SPEC.md` before final commit handoff.

**Parent → Subagent Dispatch Contract:** Every `invoke_subagent` prompt must state:
- **Exact File Scope:** Read-only paths for Scouts; explicit **non-overlapping** write-allowed files for Builders (halt & report if out-of-scope edits are needed).
- **Goal & Verification:** Expected output and runnable check (`py_compile`, `pytest`, `verify_stack.sh`).
- **Exclusions:** Never read `.env` values, `*.tar.gz`, or raw transcripts.

## 4. 2-Strike Escalation & Quota Fallback
- **2-Strike Gate (Mandatory User Report):** If a Builder or Reviewer fails **twice in a row**, **halt immediately**. Report: (1) failure/traceback summary, (2) model tier used, and (3) recommended escalation (**Hydrogen-Extra**, **Argon-Low/Med**, or **Claude Sonnet**) and wait for user approval.
- **Quota Fallback:** If a tier hits a rate/quota limit, **notify the user before falling back** to confirm whether to step down one tier in Pool A (`Hydrogen-Extra` → `Hydrogen-High` → `Hydrogen/3.8 Flash-Med`), wait for the next quota reset, or use purchased credits.
