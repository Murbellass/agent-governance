---
trigger: model_decision
description: "Code refactoring invariants, structural/behavioral separation, characterization-first testing, soft complexity smell triggers, and agent-maintainable module boundaries"
---

# Code Refactoring Policy

> *Complements `multi-agent-core.md` (Gate 1, Complexity & Bloat Check, 0-Strike Scope Break), `multi-agent-policy.md` (Adversarial Review & Test Refactor Audit), `software-ethic.md` (Commons-First / OSS adoption), and `git-workflow.md` (`refactor/<slug>` branches).*

## 1. Core Invariants
- **Separate Structural from Behavioral Changes:** Never mix pure refactors (renames, file splits, extractions, deduplication, dead-code removal) with bug fixes or new features in the same branch/commit.
- **Characterization Before Mutation:** Lock existing behavior with runnable tests *before* restructuring code. If the target slice is untested, adding characterization tests is Step 1 of the plan (verified green before moving code).
- **Measurable Simplification:** Every Gate 1 refactor plan must state its concrete payoff (reduced coupling, eliminated duplication, smaller agent read footprint, or explicit boundary contracts). Never add speculative wrappers, base classes, or single-caller abstractions.
- **Retire Bespoke Code for OSS (`software-ethic.md`):** During refactor audits, check whether hand-rolled parsers, validators, sanitizers, or schedulers can be replaced by already-installed or established OSS libraries (compare **Adopt/Adapt vs. Keep Bespoke** in Gate 1, and schedule as a separate non-mechanical refactor branch).
- **Expand -> Migrate -> Contract:** Any refactor altering a persisted schema, API/webhook payload, CLI flag, or cross-service contract must be additive first, migrate callers second, and delete legacy paths last.

## 2. Soft Smell Triggers (Investigate — Never Auto-Split)
Use these as diagnostic triggers, not hard caps (exempt generated files, declarative configs, and flat lookup tables):
- **File size:** `> 450–500 LOC` — candidate to split along real domain boundaries so modules fit cleanly in a single agent file read.
- **Function size / depth:** `> 60–80 LOC` or nesting `> 3` levels — candidate to extract pure helpers or early returns.
- **Duplication (Rule of Three):** Extract a shared primitive once non-trivial logic is duplicated across **2–3+ real call sites**.

## 3. Agent-Maintainable Codebase Shape
- **Domain-Vertical Slicing:** Group code by capability (so a `flash` Builder opens 1–2 files per change) rather than scattering one feature across generic horizontal files (`utils.py`, `helpers.py`, `constants.py`).
- **Explicit Boundary Contracts:** Prefer typed/validated structures (dataclasses, Pydantic models, explicit schemas) at module and service boundaries over untyped nested dicts.
- **Zero Dead Code & Stale Comments:** Deleting unused helpers, dead branches, and outdated comments is a first-class refactor—they degrade retrieval and waste reasoning tokens.

## 4. Review & Verification Alignment
- **Mechanical vs. Non-Mechanical Refactors:** Pure zero-behavior-change mechanical splits/moves (even `> 300` lines of unchanged code, with zero concurrency, SQLite/state, auth/security, or contract edits) may use **Standard (`flash`) Adversarial Review** with passing tests + coverage check. **Non-mechanical refactors** (OSS library swaps, schema/sanitizer replacements, or state-machine and concurrency parity changes) require **Heavy Review** (`Model="inherit"` on parent-switched `Neon Med/High`, or `pro` fallback per `multi-agent-policy.md`) + regression tests.
- **Test Cleanups:** Always follow the **Test Refactor / Pruning Audit** in `multi-agent-policy.md` (1-to-1 `assert`/`raises` preservation + production coverage diff). When refactoring both production and test files, verify untouched tests pass after production extraction first, then split or prune tests in a separate commit with a before/after coverage diff.
