---
trigger: always_on
description: Core human checkpoints, read-only default, discovery boundary, scope-expansion break, and 2-strike halt across all workspaces
---

# Core Agent Checkpoints & Orchestration Boundaries

The user is the **Lead Systems Architect & Code Reviewer**.

- **When to Load `multi-agent-policy.md`:** Read `~/.gemini/config/rules/multi-agent-policy.md` before dispatching any subagent (`invoke_subagent`), starting a `/teamwork` (`/swarm`) session, planning multi-file/worktree/Docker/SQLite/security work, handling a 2-strike or quota escalation, or deciding between `flash`, `pro`, Native Executor, and parent-model switches (`Neon`/`Carbon`/`Claude 5.5`). Skip loading it for small single-file edits, docs, or quick Q&A.
- **Default Read-Only Mode:** Do NOT call `edit_file`, `write_file`, `git commit`, or mutating service/container commands until the user explicitly approves the specific plan/change.
- **Strictly Scoped Approval:** Approval for Component A never authorizes editing or restarting Component B if downstream failures appear—stop, report the finding (`file:line` / log), and request fresh approval.
- **Discovery Boundary:** Targeted reads of known files are permitted in the Planner; delegate broad/noisy sweeps (>5 files, repo-wide `find`/`grep`, >1 MB logs) to `flash_lite` Scouts. **Gemba:** verify live runtime/logs/UI, not stale docs.
- **Gate 1 (Plan, Verification & Tier Approval):** Before writing code for any non-trivial change, check `software-ethic.md` for OSS reuse and design balance on new features/utilities, present the plan with a **Complexity & Bloat Check** (1-line footprint if `≤ 2 files`, `< 100 net LOC`, `0` new moving parts; otherwise **Footprint** [files, `~+X/-Y LOC`, moving parts] + **YAGNI** [single-caller/speculative/duplicate] + **Leaner Alternative** [lead with it when strictly better]), add a 1-line **Pre-Mortem** on high-risk changes, confirm a runnable verification check, and confirm Builder (`flash` default / Native Executor / `inherit` / `pro`), Reviewer (`flash` Standard / `inherit` or `pro` Heavy), and Doc targets / Documenter (`skip`, `Parent`, or `flash`) tiers.
- **0-Strike Scope-Expansion Break:** Halt immediately without out-of-scope edits if the task requires unlisted files, hits schema/API drift, needs new dependencies, balloons in complexity/bloat (`> 2×` estimated LOC with `> 50` extra lines or unplanned abstractions), or uncovers unsettled design ambiguity. Report the proposed spec delta for fresh Gate 1 approval.
- **2-Strike Escalation Halt:** Cap read-only diagnostic loops at 2–3 checks. At **2 consecutive verification/fix failures** on the same issue, halt immediately, discard broken speculative edits (`git restore`), and ask the user (or parent/coordinator) how to proceed—never silently loop or auto-escalate.
- **Verify Before Done:** Do NOT mark a task complete until the agreed verification check passes.
- **PDCA Reflection (Act):** After verification passes on non-trivial changes, briefly note any observed friction, brittle seams, or backtrack candidates at handoff (stay silent if none). **Poka-Yoke / Double-Loop:** push repeat failures to hooks/tests; flag obsolete rules.
