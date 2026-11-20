---
trigger: model_decision
description: Multi-agent orchestration, model routing, quota efficiency, and 2-strike escalation policy
---

# Multi-Agent Orchestration & Model Policy

Governs multi-agent runs, deep web research, and multi-file/Docker/SQLite changes. For single-file edits (`@file` / `Ctrl+I`) or quick Q&A, use `inherit` directly.

## 1. Model Routing & Quota-Efficiency Matrix

> **Quota Pools:** **Pool A** (`Gemini Models`, shared 5h + Weekly) = **3.8 Flash**, **Hydrogen**, **Neon**. **Pool B** (`Gemini 4 Argon`, isolated Weekly) = **Argon**. **Pool C** (`Claude & GPT`, shared 5h + Weekly) = **Claude Sonnet/Opus 5.5**, **GPT-OSS 120B**.
>
> **Subagent Tool Constraint:** `invoke_subagent` only accepts `flash_lite | flash | pro | inherit` (no model names or thinking levels). `inherit` copies the parent session's active model + thinking level—so it is the only deterministic way to run **Neon** on a subagent. `pro` is server-routed and not guaranteed to hit Argon; switch the parent selector directly when guaranteed **Argon** or **Claude** is needed.

| Task Type | Primary Model | Subagent `Model` | When to Use |
| :--- | :--- | :--- | :--- |
| **Grep, indexing, log/transcript parsing** | **3.8 Flash / Hydrogen (Low)** | `flash_lite` | Ultra-fast, near-zero Pool A cost; no synthesis needed. |
| **Doc review, boundary scouting, web research** | **Hydrogen (Low / Med)** | `flash_lite` / `flash` | Single-pass synthesis on `compose.yml`, `.sh`, docs, and web results without bloating main context. |
| **Lead Orchestrator (Dual Default)** | **Hydrogen (Med)** / **Neon (Med–High)** | `— (Parent session)` | **Hydrogen (Med)** for Q&A, docs, single-service edits; **Neon (Med/High)** for multi-file planning, async/Docker/SQLite coordination, and diff synthesis. Keep contexts lean (`/compact` between tasks) to avoid Neon cache-eviction burn. |
| **Routine code, unit tests, `verify_stack.sh`** | **3.8 Flash / Hydrogen** *(task-matched thinking)* | `flash` | Execution workhorse; **never `inherit`** on Builders when parent is Neon. |
| **Complex async (`bot.py`), refactors, Standard Review** | **Neon (Med / High)** | Orchestrator choice (`flash` / `inherit`) | Fresh-context **Standard Review (< 300 lines)**: `inherit` (when parent is Neon) for multi-file/SQLite/auth diffs, or `flash` for lighter diffs. |
| **Heavy Review (> 300 lines), race conditions, Security/Arch** | **Neon (High / Extra)** or **Argon (Med / High)** | `inherit` / Parent selector (`pro` if approved) | **Neon (High/Extra)** in Pool A, or **Argon (Pool B, user-approved)** for an independent cross-model audit / massive-context synthesis that preserves Pool A. |
| **Protocol/SQLite redesigns, Systems Architect, Deep Security** | **Argon (Med / High)** | Parent selector (`pro` if approved) | Pool B (isolated weekly cap); **requires user approval** before use. Switch parent selector to Argon for guaranteed Pool B routing. |
| **Surgical regex/parser, crypto (`vouch.md`)** | **Claude Sonnet / Opus 5.5** | Explicit opt-in (Parent selector) | Pool C; disabled by default unless explicitly requested by the user. |

## 2. Adversarial Reviewer Rules
- **Skip Review:** Docs-only edits, `.gitignore` updates, or single-file mechanical fixes passing `py_compile`/`pytest`/`verify_stack.sh`.
- **Standard Review (< 300 lines):** Dispatch in a **fresh subagent context** using `inherit` (when parent is **Neon**) or `flash` (**Hydrogen / 3.8 Flash**) for multi-file Python diffs, SQLite/auth/sanitization, or `*-compose.yml`/`workflow.json` changes.
- **Heavy Review (> 300 lines or async concurrency):** Use **Neon (High/Extra)** (`inherit` from Neon parent), or ask the user to approve/switch to **Argon (Med/High)** (Pool B) for cross-model verification and to conserve Pool A weekly quota.

## 3. 4-Step Execution Lifecycle & Dispatch Contract
**Orchestrator-Only Boundary (Neon / Argon Parent Sessions):**
- When running a multi-step or multi-file task, the Lead Orchestrator operates strictly as a **planning, dispatch, and synthesis layer**.
- **Do NOT** run exploratory searches (`find`, `grep`, multi-file `read_file`, schema/cache scraping) or write/edit project/config files (`write_file`, `edit_file`) directly in parent context. Delegate all discovery to **`flash_lite` Scouts** and all code/config writes to **`flash` Builders**.
- Permitted direct parent actions: user Q&A, plan/artifact updates (`SPEC.md` / plan `.md`), git branch creation/status checks, and final synthesis/handoff.
1. **Scout (`flash_lite`, read-only):** Gather exact file paths, line ranges, and risks. Never dump raw `.env` values or > 1 MB logs.
2. **User Gate (Planning & `SPEC.md` Review):** Stop after Scout report, confirm verification target (if no tests exist yet, define `py_compile`, `bash -n`, `curl`, or a new test file), and—whenever the Orchestrator creates or edits a `SPEC.md` (from `agent-governance/templates/SPEC.md`)—prompt the user to review and approve it before dispatching Builders.
3. **Build (`flash` / `builder`):** Implement on a feature branch or `../worktrees/<slug>` (or `/mnt/fast/worktrees/<slug>` on `toniabomserv`) per `git-workflow.md`. Never use `inherit` on Builders; keep parent orchestrator context lean.
4. **Review & Verify:** Dispatch a fresh-context Adversarial Reviewer (explicitly granting it **`flash_lite` Scout** access for read-only lookups to conserve parent-tier quota) + run `py_compile`/`pytest`/`verify_stack.sh`. **Halt and report any review findings to the user** before applying fixes or advancing phases, and clean up any temporary `SPEC.md` before final commit handoff.

**Parent → Subagent Dispatch Contract:** Every `invoke_subagent` prompt must state:
- **Exact File Scope:** Read-only paths for Scouts; explicit **non-overlapping** write-allowed files for Builders (halt & report if out-of-scope edits are needed).
- **Goal & Verification:** Expected output and runnable check (`py_compile`, `pytest`, `verify_stack.sh`).
- **Exclusions:** Never read `.env` values, `*.tar.gz`, or raw transcripts.

## 4. 2-Strike Escalation & Quota Fallback
- **2-Strike Gate (Mandatory User Checkpoint for ALL Escalations):** If **any** Builder or Reviewer fails **twice in a row**, **halt immediately**—every strike escalation is a breakpoint to check in with the user (even within Pool A). Report: (1) failure/traceback summary, (2) model tier used, and (3) available escalation paths (e.g., **Neon (Med/High/Extra)**, **Argon [Pool B]**, **Claude Sonnet/Opus [Pool C]**, or retrying with revised guidance), and **wait for the user to choose the next model/tier**.
- **Quota Fallback:** If a tier hits a rate/quota limit, **notify the user before falling back** to confirm whether to:
  1. Step down within Pool A (`Neon (Extra/High)` → `Neon (Med/Low)` → `Hydrogen (High/Med)` → `3.8 Flash (Med)`),
  2. Shift planning/Heavy Review to **Argon (Pool B)** to relieve Pool A's 5h/weekly cap, or
  3. Wait for the next quota reset / use purchased AI credits.
