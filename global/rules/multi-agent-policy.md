---
trigger: model_decision
description: "Multi-agent orchestration, native Orchestrator alignment, model routing, quota efficiency, builder scope breaks, and 2-strike escalation policy"
---

# Multi-Agent Orchestration & Model Policy

> *Baseline gates live in `multi-agent-core.md` (`always_on`); `/teamwork` (`/swarm`) rules live in `swarm-policy.md` (`model_decision`). For small single-file edits, docs, or quick Q&A (especially on standalone **Hydrogen**), work directly without subagent ceremony.*

## 1. Model Routing & Quota-Efficiency Matrix

> **Quota Pools (`/usage` or Settings → Models & Quota):**
> - **Gemini Models (shared 5h + weekly):** **Hydrogen**, **Neon**, **Carbon**.
> - **Claude and GPT models (separate 5h + weekly):** **Claude Sonnet/Opus 5.5**.
>
> **Subagent Tool Resolution (`invoke_subagent`):** `flash_lite` → `gemini-3.5-flash-lite` (scouting); `flash` → `gemini-4-hydrogen-tiered-high` (default Builder / Standard Reviewer); `pro` → `gemini-4-hydrogen-tiered-xhigh` (**Hydrogen** at `xhigh` thinking—not Neon); `inherit` → copies the parent's active model + thinking level.
> **Escalated Tier (`Escalated`):** Prefer switching the parent selector to **Neon (`Med`/`High`)** + **`inherit`** for stronger base-model judgment (complex async/concurrency, SQLite schema/locking, security/auth, cross-module state, or Heavy Review); use **`pro`** (`hydrogen-xhigh`) as the no-switch fallback when staying on Hydrogen.

| Task Type | Primary Model | Subagent `Model` | When to Use |
| :--- | :--- | :--- | :--- |
| **Grep, indexing, log/transcript parsing** | **Hydrogen (Low)** | `flash_lite` | Fast, near-zero pool cost; keeps noisy sweeps out of main context. |
| **Doc review, boundary scouting, web research** | **Hydrogen (Low / Med)** | `flash_lite` / `flash` | Single-pass synthesis (`flash`) on `compose.yml`, `.sh`, docs, and web results. |
| **Lead Orchestrator (Dual Default)** | **Hydrogen (Low–Med)** or **Orchestrator (Neon / Carbon)** | `— (Parent)` | **Standalone Hydrogen** for small/single-service edits, docs, Q&A; **Orchestrator (Neon)** for multi-file planning, async/Docker/SQLite coordination, diff synthesis (**Carbon** for long-horizon/high-ambiguity refactors). Run `/compact` between tasks. |
| **Builders** | **`flash` (Default)** / **`Escalated`** | **`flash`** / **`Escalated`** / Native Executor | Gate 1 selects `flash`, Native Hydrogen Executor (1–3 file lean edits), or **`Escalated`**. |
| **Architecture & Deep Reasoning *(Non-Builder)*** | **Neon (`High`/`Extra`)** or **Carbon (`Med`/`High`)** | Parent switch | Greenfield protocol/SQLite schema, Systems Arch, Deep Security threat modeling, or `> 512K` context (**Neon** everyday heavy; **Carbon** high-stakes/second opinion). |
| **Code Review** | **Orchestrator / Standalone Parent** | **`flash`** (Std) / **`Escalated`** (Heavy) | Fresh-context Adversarial Review (Section 2). |
| **Documenter** | **Parent / `flash` Subagent** | **`flash`** / **Parent** / `skip` | Post-Review doc updates (Section 2b): `flash` for multi-file/runbooks, Parent for 1–2 line tweaks, `skip` if no user/API/ops surface changed. |
| **Surgical regex/parser, crypto (`vouch.md`)** | **Claude Sonnet / Opus 5.5** | Parent switch | Separate pool; opt-in only when requested by the user. |

## 2. Adversarial Reviewer & Documenter Rules
- **Skip Review:** Docs-only edits, `.gitignore` updates, or single-file mechanical fixes passing `py_compile`/`pytest`/`verify_stack.sh`.
- **Fresh-Context Requirement:** Native Orchestrator's in-thread review shares history and does **not** replace a fresh-context Reviewer on non-trivial diffs.
- **Tiers:** **Standard (`< 300` lines)** → fresh `flash` subagent. **Heavy (`> 300` lines, concurrency, SQLite/state, or security-sensitive)** → **`Escalated`**. *(Pure mechanical splits/moves with no concurrency, state, security, or contract changes may use Standard `flash` per `refactoring-policy.md`.)*
- **YAGNI & Bloat Check:** Flag unnecessary abstractions, dead code, speculative knobs, or complexity drift beyond Gate 1 alongside correctness and security; surface strictly leaner designs prominently.
- **Test Refactor / Pruning Audit:** On test cleanups, audit every removed `assert`/`raises` line for 1-to-1 invariant preservation and verify a before/after production coverage diff (stdlib `trace` if `coverage` is absent)—passing `pytest` alone is insufficient.

### 2b. Post-Review Documenter Rules
- **Skip:** Pure internal refactors, bug fixes with no behavior/CLI/API/config change, test-only edits, or docs-only tasks.
- **Trigger:** New/changed CLI flags, APIs/endpoints, env vars, Compose topology, runbook steps, or `README.md`/`AGENTS.md` invariants.
- **Grounded & Scoped:** Document strictly from the verified `git diff` and final files, touching only Gate 1-approved doc targets without ephemeral session/plan labels (`git-workflow.md` §2). Builders own inline docstrings; Documenter owns `*.md`/runbooks (`skip` extra code review for docs-only edits, or re-run checks if source is touched).

## 3. PDCA Execution Lifecycle, Builder Gates & Dispatch Contract
**Write Boundaries:** Under **Native Orchestrator**, Planning is read-only; Execution uses `flash` / `Escalated` Builders or Native Hydrogen Executor. Under **standalone Neon/Carbon**, never edit code/config directly (design docs/`SPEC.md` only); delegate to Builders. Under **standalone Hydrogen**, direct targeted edits are permitted for small/single-service tasks. Parent handles discovery (delegating `> 5` files, repo-wide sweeps, `> 1 MB` logs, or multi-source web to `flash_lite` Scouts), Gate 1/`SPEC.md`, git checks, and final synthesis.

1. **Plan — Scout (`flash_lite`, read-only — when broad):** Gather exact `file:line` targets and risks; never dump `.env` or `> 1 MB` logs. For large audits (`> 5K` LOC), run a 0-token deterministic pre-filter (`ast`/`grep`/`wc`) before sharding Scouts; never delete security/contract tests on a `flash_lite` recommendation without a targeted parent/higher-tier read.
2. **Plan — User Gate 1:** Before execution or Builder dispatch on non-trivial work:
   - Recommend a parent switch first if the task matches **Architecture & Deep Reasoning** or **`Escalated`** (`Neon Med/High` + `inherit` preferred over `pro`; user may switch back after the subagent completes).
   - Present the plan, runnable verification (`py_compile`, `bash -n`, `pytest`, `curl`, or `verify_stack.sh`), **Complexity & Bloat Check** + high-risk **Pre-Mortem** (per `multi-agent-core.md`), and confirm **Builder** and **Reviewer** tiers, then **stop and wait for explicit approval**.
   - **Create `SPEC.md`:** From `agent-governance/templates/SPEC.md` whenever dispatching Builder subagents (enforced by `pre_tool_guard.py`) or running multi-file/worktree/high-risk schema or infra tasks.
3. **Do — Build (`flash` Default or Approved Tier):** Feature branch or NVMe worktree (`git worktree add ../worktrees/<slug> -b <feat|fix>/<slug>`, or `/mnt/fast/worktrees/<slug>` on `toniabomserv`) with non-overlapping write scopes; never double-spawn `flash` when Native Hydrogen Executor is selected.
   - *Worktrees:* Symlink `.venv` (or run its `pytest` directly); mock `.env` unless integration tests require it; wait for an owning subagent to finish before another reads its write-scope files.
4. **Check — Review & Verify:** Run verification, then dispatch a fresh-context Adversarial Reviewer for non-trivial diffs (pre-scout wide caller lookups with `flash_lite` before Heavy Review; Scouts only locate, never summarize). Escalate tier on user approval if needed; **halt and report findings** before fixing.
5. **Document & Act:** Update Gate 1-approved doc targets per §2b, **delete temporary `SPEC.md`** before commit handoff, and close PDCA **Act** per `multi-agent-core.md` (stay silent on clean routine passes).

**Flow & Domain Rigor:** *Cynefin* — Complicated → Gate 1; Complex (prompts/UX/emergent) → cheap reversible **Probe–Sense–Respond** spike; Chaotic (prod down) → stabilize first. *TOC WIP Cap* — cap WIP at `1–2` branches and slice diffs `~200–300` LOC.

**0-Strike Scope-Expansion Break:** Halt immediately per `multi-agent-core.md` whenever a Builder hits (1) out-of-scope files, (2) API/schema/Compose drift, (3) new deps or `.env`/`*.sqlite`/neighboring-stack edits, (4) unsettled design ambiguity, or (5) complexity drift (`> 2×` Gate 1 LOC by `> 50` lines or unplanned abstractions). Report the hit assumptions and proposed `SPEC.md`/plan delta for fresh Gate 1 approval.

**Parent → Subagent Dispatch Contract:** Every `invoke_subagent` prompt must state:
- **Exact File / Diff Scope:** Read-only paths for **Scouts**; explicit **non-overlapping** write files for **Builders**; `git diff` target + acceptance criteria for **Reviewers** (read-only); verified `git diff` + Gate 1-approved doc files for **Documenters**.
- **Builder `SPEC.md`:** Builders must reference `SPEC.md` in `Prompt` (created from `templates/SPEC.md`, enforced by `pre_tool_guard.py`)—no need to duplicate A3/Complexity/Pre-Mortem prose inline.
- **Goal, Verification & Guardrails:** Runnable check, **0-Strike Scope-Expansion Break**, **2-Strike Halt**, and exclusions (never read `.env` values, `*.tar.gz`, or raw transcripts).

## 4. 2-Strike Escalation & Quota Fallback
- **What Counts as 1 Strike:** (a) Failed verification after an attempted fix; (b) consecutive failure on the same edit/build/runtime blocker; (c) Reviewer flags blocking defect and fix fails re-check; (d) Executor/Planner bounce fails again on the same task. *(Not a strike: clean Scope-Expansion Breaks, TDD red→green tests, or max 2–3 read-only checks.)*
- **2-Strike Gate:** At **2 consecutive strikes**, halt per `multi-agent-core.md`, `git restore <file>`, report failure summary + model/phase + options (`flash` → **`Escalated`** / Native Executor / parent switch to **Carbon** or **Claude 5.5** / revise spec / pause), and wait for user choice.
- **Quota Fallback:** Notify user before fallback (suggest `/usage`): (1) step down Gemini pool (**Carbon** → **Neon (`Extra`/`High`)** → **Neon (`Med`/`Low`)** → **Hydrogen (`High`/`Med`/`Low`)**), (2) switch to **Claude 5.5**, or (3) wait for reset.
