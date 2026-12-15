---
trigger: model_decision
description: "Multi-agent orchestration, native Orchestrator alignment, model routing, quota efficiency, builder scope breaks, and 2-strike escalation policy"
---

# Multi-Agent Orchestration & Model Policy

> *Baseline gates live in `multi-agent-core.md` (`always_on`); `/teamwork` (`/swarm`) rules live in `swarm-policy.md` (`model_decision`). For small single-file edits, docs, or quick Q&A (especially on standalone **Hydrogen**), work directly without heavy subagent ceremony.*

## 1. Model Routing & Quota-Efficiency Matrix

> **Quota Pools (`/usage` or Settings → Models & Quota):**
> - **Gemini Models (shared 5h + weekly):** **Hydrogen**, **Neon**, **Carbon**.
> - **Claude and GPT models (separate 5h + weekly):** **Claude Sonnet/Opus 5.5**.
>
> **Subagent Tool Resolution:** `invoke_subagent` accepts `flash_lite | flash | pro | inherit`: `flash_lite` → `gemini-3.5-flash-lite` (scouting); `flash` → `gemini-4-hydrogen-tiered-high` (default Builder/Std Reviewer); `pro` → `gemini-4-hydrogen-tiered-xhigh` (**Hydrogen** at `xhigh` thinking—not Neon, high thinking-token overhead); `inherit` → copies the parent's active model + thinking level (on a standalone parent switched to **Neon (`Med`/`High`)**, **Carbon**, or **Claude 5.5**, spawns a fresh-context subagent on that exact model; under Native Orchestrator Execution, `inherit` copies the active Hydrogen phase model).
> **Escalated Tier (`inherit` or `pro`):** Prefer switching the parent selector to **Neon (`Med`/`High`)** + **`inherit`** for stronger base-model judgment (complex async/concurrency, SQLite schema/locking, security/auth, cross-module state, or Heavy Review); use **`pro`** (`hydrogen-xhigh`) as the no-switch fallback when staying on Hydrogen.

| Task Type | Primary Model | Subagent `Model` | When to Use |
| :--- | :--- | :--- | :--- |
| **Grep, indexing, log/transcript parsing** | **Hydrogen (Low)** | `flash_lite` | `gemini-3.5-flash-lite`; fast, near-zero Gemini Models pool cost; keeps noisy sweeps out of main context. |
| **Doc review, boundary scouting, web research** | **Hydrogen (Low / Med)** | `flash_lite` / `flash` | Single-pass synthesis (`flash` = `hydrogen-high`) on `compose.yml`, `.sh`, docs, and web results. |
| **Lead Orchestrator (Dual Default)** | **Hydrogen (Low–Med)** or **Orchestrator (Neon / Carbon)** | `— (Parent)` | **Standalone Hydrogen** for small/single-service edits, docs, Q&A; **Orchestrator (Neon)** for multi-file planning, async/Docker/SQLite coordination, diff synthesis (reserve **Carbon** for long-horizon/high-ambiguity refactors). Run `/compact` between tasks. |
| **Builders** | **`flash` (`hydrogen-high`, Default)** / **Escalated (`inherit` or `pro`)** | **`flash`** / **escalated (`inherit` or `pro`)** / Native Executor | Gate 1 selects `flash` (default), Native Hydrogen Executor (1–3 file lean edits), or **escalated** (`inherit` on parent-switched **Neon `Med/High`**, or `pro` no-switch fallback) for complex async/concurrency, SQLite schema/locking, auth/security, or cross-module state. |
| **Architecture & Deep Reasoning *(Non-Builder)*** | **Neon (`High`/`Extra`)** or **Carbon (`Med`/`High`)** | Parent switch | Upfront design/audit: greenfield protocol/SQLite schema, Systems Arch, Deep Security threat modeling, or `> 512K` context. Prefer **Neon** as everyday heavy default; **Carbon** for high-stakes threat modeling, gnarly concurrency, or second opinion. |
| **Code Review** | **Orchestrator / Standalone Parent** | **`flash`** (Std) / **escalated (`inherit` or `pro`)** (Heavy) | Fresh-context Adversarial Review (Section 2): `flash` for Standard, **escalated** (`inherit` on **Neon `Med/High`**, or `pro` fallback) for Heavy. |
| **Documenter** | **Parent / `flash` Subagent** | **`flash`** / **Parent** / `skip` | Post-Review doc updates (Section 2b): `flash` for multi-file/runbook updates, Parent for 1–2 line doc tweaks, `skip` when no user/API/ops surface changed. |
| **Surgical regex/parser, crypto (`vouch.md`)** | **Claude Sonnet / Opus 5.5** | Parent switch | Claude and GPT models pool; opt-in only when requested by the user. |

## 2. Adversarial Reviewer Rules
- **Skip Review:** Docs-only edits, `.gitignore` updates, or single-file mechanical fixes passing `py_compile`/`pytest`/`verify_stack.sh`.
- **Fresh-Context Requirement:** Native Orchestrator's in-thread review shares planner/executor history and does **not** replace a fresh-context Reviewer on non-trivial diffs.
- **Tiers:** **Standard (`< 300` lines)** → fresh `flash` (`hydrogen-high`) subagent. **Heavy (`> 300` lines, concurrency, SQLite/state, or security-sensitive)** → **escalated** (`inherit` on parent-switched **Neon `Med`/`High`**, or `pro` no-switch fallback). *(Pure mechanical splits/moves with no concurrency, state, security, or contract changes may use Standard `flash` review per `refactoring-policy.md`.)*
- **YAGNI & Bloat Check:** Flag unnecessary abstractions, dead code, speculative knobs, or complexity drift beyond the Gate 1 footprint alongside correctness and security; surface strictly leaner designs prominently rather than as buried nits.
- **Test Refactor / Pruning Audit:** When reviewing test cleanups, audit every removed `assert` / `raises` line in the diff for 1-to-1 invariant preservation and verify a before/after production coverage diff (stdlib `trace` if `coverage` is absent)—passing `pytest` alone is insufficient.

### 2b. Post-Review Documenter Rules
- **Skip Document:** Pure internal refactors, bug fixes with no behavior/CLI/API/config change, test-only edits, or already docs-only tasks.
- **Trigger Document:** New or changed CLI flags, APIs/endpoints, env vars, Compose/service topology, setup/runbook steps, or `README.md` / `AGENTS.md` invariants.
- **Grounded & Scoped:** Document strictly from the verified `git diff` and final files, touching only Gate 1-approved doc targets; never leak ephemeral session/plan labels (per `git-workflow.md` §2).
- **Docstrings vs. Markdown & Re-Check:** Builders own inline code docstrings (verified during Build/Review); Documenter owns `*.md` / runbook files (`skip` extra code review for docs-only edits, or re-run `py_compile`/`pytest` if any source file is touched).

## 3. PDCA Execution Lifecycle, Builder Gates & Dispatch Contract
**Boundaries:**
- **Write:** Under **Native Orchestrator**, Planning is read-only; Execution uses `flash` / escalated (`inherit` or `pro`) Builders or Native Hydrogen Executor (if Gate 1-approved). Under **standalone Neon/Carbon**, never edit code/config directly (design docs/`SPEC.md` only); delegate to `flash` / escalated (`inherit` or `pro`) Builders. Under **standalone Hydrogen**, direct targeted edits are permitted for small/single-service tasks.
- **Discovery & Parent Actions:** Targeted reads of known files/lines are permitted in Planner; delegate broad/noisy sweeps (`> 5` files, repo-wide `find`/`grep`, schema/cache scraping, `> 1 MB` logs, multi-source web) to `flash_lite` Scouts (or `flash` for synthesis). Parent handles Q&A, plan/`SPEC.md` updates, git branch/status checks, and final synthesis.

1. **Plan — Scout (`flash_lite`, read-only — when broad):** Gather exact `file:line` targets and risks; never dump `.env` or `> 1 MB` logs.
   - *Large Audits (`> 5K` LOC):* Run a 0-token deterministic pre-filter (`ast`/`grep`/`wc`) before sharding across parallel `flash_lite` Scouts. Never act on a `flash_lite` recommendation to delete security, hardening, or contract tests without a targeted parent/higher-tier read first.
2. **Plan — User Gate 1 (Plan, Complexity, Verification & Tiers):** Before handing off to execution or dispatching Builders for any non-trivial change:
   - **Architecture Pre-Check:** If the task matches **Architecture & Deep Reasoning** (Section 1) and the session is not already standalone **Neon (`High`/`Extra`)** or **Carbon**, recommend a parent-selector switch before locking a plan.
   - **Escalation Pre-Check (`inherit` vs. `pro`):** For Builders or Heavy Reviewers needing stronger base-model judgment (complex async/concurrency, SQLite schema/locking, security/auth, cross-module state, or `> 300` LOC reviews), proactively recommend the **escalated** tier—preferring a parent switch to **`Neon (Med/High)` + `inherit`** over `pro` (`hydrogen-xhigh`) (user may switch back to Hydrogen after the subagent completes).
   - Present the plan + runnable verification (`py_compile`, `bash -n`, `pytest`, `curl`, or `verify_stack.sh`).
   - **Complexity & Bloat Check:** Per `multi-agent-core.md` (`≤ 2` files, `< 100` net LOC, `0` new moving parts → 1-line footprint; otherwise **Footprint**, **Complexity/YAGNI** [flag single-caller abstractions, speculative knobs, or re-inventing stdlib/Compose/host features], and **Leaner Alternative**—lead with it prominently in Gate 1 when strictly better).
   - **Optional `SPEC.md`:** Create from `agent-governance/templates/SPEC.md` only for multi-file, parallel worktree, or high-risk schema/infra tasks; bundle into Gate 1.
   - Confirm **Builder** (`flash` default, Native Hydrogen Executor, or escalated [`inherit` or `pro`]) and **Reviewer** (`flash` Standard vs. escalated [`inherit` or `pro`] Heavy) tiers, then **stop and wait for explicit approval** *(skip only for trivial already-approved follow-ups or explicit immediate-execution authorization)*.
3. **Do — Build (`flash` Default or Approved Tier):** Feature branch or NVMe worktree (`git worktree add ../worktrees/<slug> -b <feat|fix>/<slug>`, or `/mnt/fast/worktrees/<slug>` on `toniabomserv`) with non-overlapping write scopes; never double-spawn `flash` when Native Hydrogen Executor is selected.
   - *Worktrees:* Symlink `.venv` (or run its `pytest` directly); mock `.env` unless integration tests require it; wait for an owning subagent to finish before another reads its write-scope files; `.git` pointers reference the parent repo (often outside sandbox).
4. **Check — Review & Verify:** Run verification (`py_compile`/`pytest`/`bash -n`/`verify_stack.sh`). For non-trivial diffs, dispatch a fresh-context Adversarial Reviewer (reads `git diff` and critical lines directly; for wide caller lookups—especially before Heavy Review—pre-scout `file:line` targets with `flash_lite` upfront and pass them in the prompt; Scouts only locate, never summarize). Escalate tier (`inherit` or `pro`) on user approval if needed; **halt and report findings** before fixing.
5. **Document (Post-Review, When Scoped):** After Review & Verify pass, dispatch the Documenter (or update as Parent) strictly for Gate 1-approved doc targets per Section 2b; delete temporary `SPEC.md` before commit handoff.
6. **Act — Parent Reflection Pass:** After verification (and any scoped Document pass) completes on non-trivial work, close the PDCA loop at handoff with a brief reflection (stay silent on routine clean passes): note any genuine friction, brittle seams, or backtrack candidates noticed, and flag candidate refactoring items or repeatable workflows worth turning into a skill only when clearly earned.

**Flow & Domain Rigor (Cynefin + TOC):**
- **Cynefin:** *Complicated* → Gate 1; *Complex* (prompts/UX/emergent) → cheap reversible **Probe–Sense–Respond** spike before full spec; *Chaotic* (prod down) → stabilize first.
- **TOC WIP Cap:** Human review is the bottleneck—cap WIP at `1–2` branches and slice diffs `~200–300` LOC.

**Builder Scope-Expansion Break (0 Strikes — Clean Re-Plan Halt):**
Halt immediately without out-of-scope edits whenever a Builder/Executor hits:
1. **File-scope expansion:** Requires creating/editing a file outside the approved plan / `SPEC.md` `Allowed Files`.
2. **Contract / schema drift:** Existing APIs, CLI flags, SQLite schemas, or Compose topology contradict plan assumptions.
3. **Dependency / boundary expansion:** Requires new packages, host/global config changes, or touching `.env`, `*.sqlite`, or neighboring stacks.
4. **Unsettled design ambiguity:** Newly discovered edge case with multiple valid behaviors not settled by the plan.
5. **Bloat / complexity drift:** Implementation exceeds `~2×` the Gate 1 LOC estimate (by `> 50` extra lines) or requires an unplanned helper module, wrapper, or abstraction.
- *Return format:* (1) out-of-scope files/assumptions hit, (2) why current spec cannot finish cleanly, (3) proposed spec delta for fresh Gate 1 approval. Clean scope breaks are **0 strikes**.

**Parent → Subagent Dispatch Contract:** Every `invoke_subagent` prompt must state:
- **Exact File / Diff Scope:** Read-only paths for **Scouts**; explicit **non-overlapping** write-allowed files for **Builders**; changed files / `git diff` target + acceptance criteria for **Reviewers** (strictly read-only); read-only verified `git diff` + changed code and write-allowed *only* to Gate 1-approved doc files for **Documenters**.
- **Goal & Verification:** Expected findings format (Reviewers), approved doc targets + diff-grounding rule (Documenters), or runnable check (`py_compile`, `pytest`, `bash -n`, `verify_stack.sh` for Builders).
- **A3 Context & Budget (Builders):** State `Context (Gemba → Target)`, `Complexity Budget`, and `Pre-Mortem` (high-risk only)—skip temp `SPEC.md` unless multi-worktree.
- **Strike & Gate Guardrails:** State **0-Strike Scope-Expansion Break** and **2-Strike Halt** (stop after 2 consecutive verification/fix failures and report to parent/coordinator—never silently retry or bypass gates).
- **Exclusions:** Never read `.env` values, `*.tar.gz`, or raw transcripts.

## 4. 2-Strike Escalation & Quota Fallback
- **What Counts as a Strike:**
  - *1 Strike:* (a) Failed verification after an attempted fix; (b) consecutive failure on same edit/build/runtime blocker; (c) Reviewer flags blocking defect and fix fails re-check; (d) Orchestrator Executor bounces to Planner, Planner revises, and Executor fails again on same task. (2 consecutive = **2 strikes**.)
  - *Not a Strike:* Clean Scope-Expansion Breaks, initial TDD red→green failing tests, or read-only checks (max 2–3 per `multi-agent-core.md`).
- **2-Strike Gate:** At **2 consecutive strikes**, **halt** per `multi-agent-core.md`, `git restore <file>`, report (1) failure summary, (2) model/phase + strike count, (3) options (`flash` → escalated [`inherit` on **Neon `Med/High`** or `pro`] / Native Executor / parent switch to **Carbon** or **Claude 5.5** / revise spec / pause), and **wait for user choice**.
- **Quota Fallback:** Notify user before fallback (suggest `/usage`): (1) step down Gemini Models pool (**Carbon** → **Neon (`Extra`/`High`)** → **Neon (`Med`/`Low`)** → **Hydrogen (`High`/`Med`/`Low`)**), (2) switch to **Claude 5.5** (Claude and GPT models pool), or (3) wait for reset.
