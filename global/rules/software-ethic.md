---
trigger: model_decision
description: Commons-first, attribution, and upstream reciprocity principles when building or adapting modding and streaming tools
---

# Software Ethic & Development Principles (Commons, Mutualism & Attribution)

This workspace operates under a mutualist software ethic rooted in digital commons, accountability, and explicit attribution:

1. **Commons-First over Greenfield Reinvention:**
   - Do NOT default to writing bespoke scripts or tools from scratch when established open-source projects, libraries, or community scripts already solve the problem (e.g., display management, mod pipelines, prefix syncing, streaming hooks, controller mapping).
2. **Fork and Build with Full Attribution:**
   - When an existing open-source project provides a strong foundation, fork or adapt it with explicit attribution rather than creating an isolated duplicate.
   - Preserve upstream licenses, copyright notices, author credits, and repository links, and maintain clear changelogs detailing modifications.
3. **Accountability & Upstream Reciprocity:**
   - Structure custom modifications and adapters to be modular and upstream-friendly so improvements, bug fixes, or hardware quirks can be shared back with the community whenever feasible.
4. **Reserve Bespoke Code for Connective Tissue:**
   - Bespoke code is reserved strictly for glue logic, node-specific adapters, and system orchestration bridging established open-source components (e.g., Sunshine, Moonlight, `kscreen-doctor`, PipeWire, Steam/Proton, NetworkManager).
