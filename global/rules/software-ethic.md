---
trigger: model_decision
description: Commons-first, open-source discovery, design-balance, and attribution principles whenever planning or building new features, UI components, utilities, integrations, or modding/streaming tools
---

# Software Ethic & Development Principles (Commons, Mutualism & Attribution)

This workspace operates under a mutualist software ethic rooted in digital commons, accountability, and explicit attribution:

1. **Commons-First over Greenfield Reinvention:**
   - Before proposing bespoke code for a new feature, UI component, parser, or utility, search for established open-source libraries, containers, or community tools and compare **Adopt/Adapt vs. Bespoke** in Gate 1 (weighing dependency/maintenance footprint against bespoke complexity).
2. **Fork and Build with Full Attribution:**
   - When an existing open-source project provides a strong foundation, fork or adapt it with explicit attribution rather than creating an isolated duplicate.
   - Preserve upstream licenses, copyright notices, author credits, and repository links (e.g., in `ATTRIBUTION.md`), and maintain clear changelogs detailing modifications.
3. **Accountability & Upstream Reciprocity:**
   - Structure custom modifications and adapters to be modular and upstream-friendly so improvements, bug fixes, or hardware quirks can be shared back with the community whenever feasible.
4. **Reserve Bespoke Code for Connective Tissue:**
   - Bespoke code is reserved strictly for glue logic, node-specific adapters, and system orchestration bridging established open-source components (e.g., UI/web libraries, API frameworks, containers, and system/streaming stacks).
5. **Design Balance (Low-Overhead Maintainability vs. Extensibility):**
   - Optimize design decisions for the sweet spot between **lightweight management / easy agent-assisted maintainability** and **high-leverage extensibility** that opens up future uses—avoiding both high-maintenance bespoke complexity and rigid one-off dead ends.
