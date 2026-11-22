---
trigger: model_decision
description: "Multi-agent orchestration, native Orchestrator alignment, model routing, quota efficiency, builder scope breaks, and 2-strike escalation policy"
---

# Multi-Agent Orchestration & Model Policy

> *Baseline gates and checkpoints live in `multi-agent-core.md` (`always_on`); this file (`model_decision`) provides the full model-routing matrix, dispatch contract, Adversarial Reviewer tiers, and quota fallback rules.*

Governs multi-agent runs, native Orchestrator sessions, deep web research, and multi-file/Docker/SQLite changes. For single-file edits, small fixes, docs, or quick Q&A (especially on standalone **Gemini 4 Hydrogen**), work directly without heavy subagent ceremony.

## 1. Model Routing & Quota-Efficiency Matrix

> **Quota Pools:** Check live buckets via `/usage` (CLI) or **Settings → Models & Quota** (App).
> - **Gemini Pool (`Gemini Models`, shared 5h rolling + weekly ceiling):** **3.8 Flash**, **Hydrogen**, **Neon**. Treat **Argon** conservatively as **impacting the shared Gemini baseline pool in addition to its own stricter weekly cap/bucket**—do **not** assume Argon spares Gemini Pool quota.
> - **Partner Pool (`Claude & GPT`, separate 5h + weekly):** **Claude Sonnet/Opus 5.5** *(note: `GPT-OSS-120b` and Claude 4.6 retire Nov 30, 2026)*.
> - **Overages:** Purchased AI credits apply only when **AI Credit Overages** is enabled.
>
> **Subagent Tool Constraint:** `invoke_subagent` only accepts `flash_lite | flash | pro | inherit` (no model names or thinking levels). Use `flash` as the default Builder/Standard Reviewer and `pro` for escalated Builders or Heavy Reviews (accepting server-side routing). `inherit` copies whichever phase model is **currently active**—under **Native Orchestrator**, the execution phase runs **Hydrogen**, so `inherit` during execution inherits **Hydrogen, not Neon/Argon**. Whenever an exact model or quota pool is required (e.g., standalone **Neon (`High`/`Extra`)**, guaranteed **Argon**, or **Claude 5.5**), **break and ask the user to switch the parent model selector**.

| Task Type | Primary Model | Execution / Subagent `Model` | When to Use |
| :--- | :--- | :--- | :--- |
| **Grep, indexing, log/transcript parsing** | **3.8 Flash / Hydrogen (Low)** | `flash_lite` | Ultra-fast, near-zero Gemini Pool cost; keeps noisy repo/log sweeps out of main context. |
| **Doc review, boundary scouting, web research** | **Hydrogen (Low / Med)** | `flash_lite` / `flash` | Single-pass synthesis on `compose.yml`, `.sh`, docs, and web results without bloating main context. |
| **Lead Orchestrator (Dual User Default)** | **Hydrogen (Low–Med, standalone)** *or* **Orchestrator (Neon / Argon)** | `— (Parent session)` | **Standalone Hydrogen (Low–Med)** for smaller changes, single-service edits, docs, Q&A, and research (no separate planning phase needed); **Orchestrator (Neon / Argon)** for multi-file planning, async/Docker/SQLite coordination, and diff synthesis (note: Argon has a stricter weekly cap). Run `/compact` between tasks to avoid shared-thread cache-eviction burn. |
| **Builders (Routine edits → Complex async, SQLite, refactors)** | **`flash` Builder (Default)** / Orchestrator plan-routed | **`flash`** *(default)* / **`pro`** *(plan-evaluated)* / Native handoff *(short opt-in)* | **Default = `flash` subagent** (lowest Gemini Pool burn + isolated context). At Gate 1, the Orchestrator evaluates scope/complexity (e.g., routine fixes vs. complex `bot.py` async, multi-file refactors, or SQLite/auth edits) and prompts you to confirm **`flash`**, **Native Executor (Hydrogen)** (short 1–3 file lean-thread edits), or escalated **`pro`**. |
| **Architecture, Threat Modeling & Deep Reasoning *(Non-Builder)*** | **Neon (`High`/`Extra`)** or **Argon (`Med`/`High`)** | Parent selector switch *(break for user)* | **Upfront design & independent audit** (not code writing): greenfield protocol/SQLite schema design, cross-service Systems Architecture, Deep Security threat modeling, or `> 512K` context passes. Prefer **Neon (`High`/`Extra`)** by default; break for user-approved **Argon** when a cross-model second opinion or `> 512K` context is needed. |
| **Code Review (Standard `< 300 lines` / Heavy `> 300 lines`)** | **Orchestrator (Neon / Argon)** | **`flash`** *(Standard)* / **`pro`** *(Heavy, user-approved)* | Fresh-context Adversarial Review. Standard diffs use **`flash`**; Heavy diffs (`> 300 lines`, concurrency, security) use **`pro`** (pre-approved at Gate 1, or via post-build break when build results merit escalation). Break for parent selector switch if guaranteed **Argon** or **Claude 5.5** is required. |
| **Surgical regex/parser, crypto (`vouch.md`)** | **Claude Sonnet / Opus 5.5** | Parent selector switch *(opt-in)* | Partner Pool; disabled by default unless explicitly requested by the user. |

## 2. Adversarial Reviewer Rules
- **Skip Review:** Docs-only edits, `.gitignore` updates, or single-file mechanical fixes passing `py_compile`/`pytest`/`verify_stack.sh`.
- **Fresh-Context Requirement:** Native Orchestrator's in-thread review shares planner/executor history and does **not** replace a fresh-context Adversarial Reviewer on non-trivial diffs.
- **Standard Review (< 300 lines):** Dispatch in a **fresh subagent context** using **`flash`** for multi-file Python diffs, SQLite/auth/sanitization, or `*-compose.yml`/`workflow.json` changes.
- **Heavy Review (> 300 lines, concurrency, or security-sensitive changes):** Dispatch in a **fresh subagent context** using **`pro`**—either approved during the **Gate 1 plan phase**, or after the Orchestrator inspects build results and **breaks for user escalation to `pro`** when `flash` was the Gate 1 default. Break for a parent selector switch if guaranteed **Argon** or **Claude 5.5** is required.

## 3. 4-Step Execution Lifecycle, Builder Gates & Dispatch Contract
**Orchestrator Boundaries (Native Orchestrator & Standalone Sessions):**
- **Write Boundary:** Under **Native Orchestrator (`Orchestrator (Neon / Argon)`)**, planning mode enforces read-only investigation natively; when handing off, direct the execution phase to either dispatch **`flash` (or Gate 1-approved `pro`) Builder subagent(s)** (default) or apply short sequential edits directly (only if user selects Native Executor at Gate 1). Under **standalone Neon / Argon**, never call `write_file`/`edit_file` directly on code/config files—delegate code/config writes to **`flash` (or Gate 1-approved `pro`) Builders** (design docs/`SPEC.md` only in Planner/Architect). Under **standalone Hydrogen** for small/single-service tasks, direct targeted edits are permitted.
- **Discovery Boundary:** Targeted reads of known files/lines needed to author an exact plan are permitted directly in the Planner. Delegate broad/noisy discovery (repo-wide `find`/`grep`, > 5 files, schema/cache scraping, > 1 MB logs, or multi-source web research) to **`flash_lite` Scouts** (or `flash` for synthesis) to keep the main thread lean.
- **Permitted direct parent actions:** User Q&A, targeted reads, plan/artifact updates (`SPEC.md` / plan `.md`), git branch creation/status checks, and final synthesis/handoff.

1. **Scout (`flash_lite`, read-only — when discovery is broad):** Gather exact file paths, line ranges, and risks. Never dump raw `.env` values or > 1 MB logs.
2. **User Gate 1 (Mandatory Plan, Builder & Review-Tier Approval):** Before **exiting plan mode / handing off to execution** or dispatching Builders for any non-trivial change:
   - **Architecture / Non-Builder Pre-Check:** If the task involves greenfield protocol/SQLite schema design, cross-service Systems Architecture, Deep Security threat modeling, or `> 512K` context—and the session is not already standalone **Neon (`High`/`Extra`)** or **Argon**—recommend breaking for a parent-selector switch before locking an implementation plan.
   - Present the plan and confirm the runnable verification target (`py_compile`, `bash -n`, `pytest`, `curl`, or `verify_stack.sh`).
   - **Optional `SPEC.md`:** Create a `SPEC.md` (from `agent-governance/templates/SPEC.md`) only for multi-file, parallel worktree, or high-risk schema/infra tasks; bundle its review directly into this Gate 1 approval.
   - **Single-Stream Builder Selection:** Recommend the Builder tier based on complexity (explicitly evaluating `flash` vs. `pro` for complex async, SQLite/security implementations, or multi-file refactors) and ask the user to confirm: **`flash` subagent (Default — lowest quota, isolated context)**, **Native Hydrogen Executor** (short 1–3 file edits in a lean thread), or **Escalated `pro` Builder** (when complexity merits it upfront).
   - **Review-Tier Selection:** Confirm **`flash` (Standard)** vs. **`pro` (Heavy: `> 300 lines`, concurrency, or security-sensitive changes)** upfront when scope is already clear.
   - **Stop and wait for explicit user approval** *(skip only for trivial already-approved follow-ups or explicit immediate-execution authorization)*.
3. **Build (`flash` Default *or* User-Approved Tier):** Implement on a feature branch or `../worktrees/<slug>` (or `/mnt/fast/worktrees/<slug>` on `toniabomserv`) per `git-workflow.md`. Use isolated **`flash` (or Gate 1-approved `pro`) Builders** with non-overlapping write scopes for parallel worktrees; never double-spawn a `flash` Builder when user explicitly picked Native Hydrogen Executor for a short sequential edit.
4. **Review & Verify:** Run verification (`py_compile`/`pytest`/`bash -n`/`verify_stack.sh`). For non-trivial diffs, dispatch a fresh-context Adversarial Reviewer (mirroring the Discovery Boundary: direct reads for small/known diff lookups, **`flash_lite` Scout** for wide, messy, or multi-file lookups). If build results exceed what `flash` review should cover, **break and request user escalation to `pro`**. **Halt and report any review findings to the user** before applying fixes or advancing phases, and clean up any temporary `SPEC.md` before final commit handoff.

**Builder Scope-Expansion Break (0 Strikes — Clean Re-Plan Halt):**
A Builder or Executor must **halt immediately without making out-of-scope edits** and report back to the Orchestrator/User whenever it hits:
1. **File-scope expansion:** Completing or fixing the task requires creating/editing a file not listed in the approved plan / `SPEC.md` `Allowed Files`.
2. **Contract / schema drift:** Existing APIs, CLI flags, SQLite schemas, or Docker Compose topology contradict plan assumptions.
3. **Dependency / boundary expansion:** Requires new packages, host/global config changes, or touching `.env`, `*.sqlite`, or neighboring stacks.
4. **Unsettled design ambiguity:** A newly discovered edge case with multiple valid behaviors not settled by the plan.
- *Return format:* (1) out-of-scope files/assumptions hit, (2) why the current spec cannot finish cleanly, and (3) proposed spec delta for a fresh Gate 1 approval. Clean scope breaks are **0 strikes** (never penalized as failure strikes).

**Parent → Subagent Dispatch Contract:** Every `invoke_subagent` prompt must state:
- **Exact File / Diff Scope:** Read-only paths for **Scouts**; explicit **non-overlapping** write-allowed files for **Builders** (trigger Scope-Expansion Break if out-of-scope edits are needed); changed files / `git diff` target + acceptance criteria for **Reviewers** (strictly read-only—report findings, never edit).
- **Goal & Verification:** Expected output/findings format (Reviewers) or runnable check (`py_compile`, `pytest`, `bash -n`, `verify_stack.sh` for Builders).
- **Exclusions:** Never read `.env` values, `*.tar.gz`, or raw transcripts.

## 4. 2-Strike Escalation & Quota Fallback
- **What Counts as a Strike:**
  - *Counts as 1 Strike:* (a) Verification check fails after an attempted edit/fix (2nd failed fix on the same issue = **2 strikes**); (b) consecutive failure on the same edit/build/runtime blocker without resolving root cause; (c) Adversarial Reviewer flags a blocking defect and the fix fails re-verification/re-review (= **2 strikes**); (d) Native Orchestrator Executor hands back to Planner on an error, Planner revises, and Executor fails again on the same task (= **2 strikes**).
  - *Does NOT count as a Strike:* Clean **Scope-Expansion Breaks**, intentional initial red→green TDD failing tests before implementation, or read-only diagnostic commands (separately capped at 2–3 checks per `AGENTS.md`).
- **2-Strike Gate (Mandatory User Checkpoint for ALL Escalations):** Applies to **both** native Orchestrator executor → planner bounce-backs and subagent Builders/Reviewers. At **2 consecutive strikes**, **halt immediately**—do not silently loop re-plans or escalate (even within the Gemini Pool). Discard broken speculative edits (`git restore <file>` if needed), report: (1) failure/traceback summary, (2) model/phase and strike count, and (3) available paths (e.g., escalate `flash` → **`pro`** / **Native Executor** / parent-selector switch (**Neon (`High`/`Extra`)** / **Argon** / **Claude Sonnet/Opus 5.5**), revise spec, or pause), and **wait for the user to choose**.
- **Quota Fallback:** If a tier hits a rate/quota limit, **notify the user before falling back** (suggest checking `/usage`) to confirm whether to:
  1. Step down within the Gemini Pool (`Neon (Extra/High)` → `Neon (Med/Low)` → `Hydrogen (High/Med)` → `3.8 Flash (Med)`),
  2. Switch to an alternate pool (e.g., Partner Pool **Claude 5.5**) or user-approved **Argon** (checking `/usage` first since Argon may also draw from the Gemini Pool), or
  3. Wait for the next 5h/weekly quota reset / use purchased AI credits.

## 5. `/teamwork` (`/swarm`) Governance Addendum
- **When to Use:** Reserve `/teamwork` (`/swarm`) for large, genuinely parallelizable projects (4+ independent files/modules or cross-repo sweeps). Use **Orchestrator (Neon / Argon)** + `invoke_subagent` (`flash`/`pro`) for 1–3 sequential or tightly coupled streams.
- **Gate 1 Before Spawning Writers:** Do NOT call `swarm{action:"add"}` for `workspace:"share"`/`"branch"` authors until the user approves the plan, verification target, non-overlapping file ownership, and worker/verifier model assignments at Gate 1.
- **Explicit Per-Worker Model Selection (Quota Guardrail):** Because `swarm` defaults every worker (plus `narrator`/`monitor`) to the coordinator's own model, call `swarm{action:"models"}` and confirm explicit `model` overrides at Gate 1 (e.g., **Neon** coordinator/verifier + **Hydrogen** or **3.8 Flash** builders) rather than defaulting N workers onto **Neon** or **Argon**.
- **Workspaces vs. `git worktree`:** Ensure the parent repo is already on a feature branch (`git checkout -b <feat|fix>/<slug>`, per `git-workflow.md`) *before* spawning any `workspace:"share"`/`"branch"` workers—never start a `/swarm` on `main`. During a `/swarm`, use `swarm`'s built-in `workspace:"share"` (or `"branch"`) for parallel authors instead of manual `git worktree add`, and keep read-only scouts/verifiers on `inherit`. Have authors commit in their workspace and merge/cherry-pick their changes into your feature-branch working copy *before* calling `swarm{action:"kill"}` (which deletes the `share`/`branch` workspace).
