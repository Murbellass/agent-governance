---
name: semantic-compression-test
description: Run a lightweight A/B behavioral probe on compressed governance rules (Canonical Term + 1-line Operational Hook) using flash_lite canary subagents before locking rule edits.
---

# Semantic Compression Test (`A/B Behavioral Probe`)

Use this skill when proposing or tightening `global/rules/*.md` or `AGENTS.md` clauses via **high-density semantic compression** (`Canonical Term + 1-line Operational Hook`).

## 1. Prepare Inputs
- **Candidate Clause:** The proposed compressed rule line (e.g., `**Gemba:** verify live runtime state/logs/UI, not stale docs.`).
- **Baseline:** Current verbose rule or absence of the clause.
- **3-Case Micro-Suite** *(keep prompts short and realistic)*:
  1. **Core Activation:** Typical scenario where the rule must trigger the intended action.
  2. **Messy / Edge Case:** Conflicting or ambiguous context (tests against *rule amnesia* on negative constraints).
  3. **Trivial / Boundary Case:** Simple 2-line fix (tests against *over-triggering* or unnecessary ceremony).

## 2. Run Canary-First Probes
1. **Deterministic Gate First:** Check net `always_on` byte/token impact with `python3 -B scripts/validate_governance.py`.
2. **Parallel Fresh-Context Probes:** Dispatch `research` subagents on **`flash_lite` (canary)**—and `flash` only if borderline—with **read-only** instructions:
   - **Arm A (Control):** Baseline rule wording.
   - **Arm B (Treatment):** Candidate `Keyword + Hook` wording.
   - **Arm C (Optional — Bare Keyword):** Keyword alone, to verify the operational hook is earning its keep.

## 3. Score & Decide
Score strictly on **observed behavior** (never prose style):
- **Constraint Adherence:** Did Arm B preserve hard boundaries and negative constraints on the Messy/Edge case?
- **Action Triggered:** Did Arm B perform/propose the intended behavior on the Core Activation case?
- **Zero Over-Triggering:** Did Arm B stay fast and ceremony-free on the Trivial/Boundary case?

**Verdict:**
- **Pass:** `flash_lite` matches or beats Arm A across all 3 axes with smaller token footprint → keep wording.
- **Refine:** Drops an edge constraint or over-triggers → tighten the operational hook (keep hard numeric/negative brakes explicit).
- **Drop:** Fails to move behavior or adds ceremony → reject the clause or move enforcement to a 0-token hook/test (**Poka-Yoke**).
