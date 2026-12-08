---
paths: ["**/docs/gaps/**","**/docs/plans/**"]
---
# Plan & Gap Tracking (binding)
- Gap (`docs/gaps/XXXX-slug.md`): one missing feature, stub, mock or hardcoded workaround. Plan (`docs/plans/XXXX-slug.md`): collection of gaps or multi-phase roadmap.
- Stubbing: if stub/mock/hardcoded data is used because real functionality is missing, unwired, unverified or out of scope, file a gap/plan in the repo that should provide it (upstream owner by root cause: UI needs endpoint -> `tantra-runtime`; indicator math -> `tantra-core`; broker feed -> `tantra-adapters`) and update that repo's `docs/{gaps,plans}/README.md` index. In the consuming repo cite it in a code comment at the workaround and the number in the commit message. No uncited workarounds or silent stub data.
- Numbering: per-repo sequential `0001...`, never reused; README index per repo.
- Gap template: `# XXXX — Title`, `**Status**: open | closed (link commit/PR)`, sections What's stubbed or hardcoded / Why / How to close it.
- Plan template: `# XXXX — Title`, `**Status**: Proposed | Ready for Implementation | Implemented (link commit/PR)`, sections 0. Executive Summary & Objective / 1. Context & Gaps Covered / 2. Component Specifications & Phases.
- Closing (implemented, tests and lint/check clean): delete the doc from active `docs/{plans,gaps}/`, record number/title/area/closing commit under "Implemented plans"/"Closed gaps" in the README index (no dangling links), update `docs/future-work-bottoms-up-build-order.md` and `HANDOFF.md`.
- Reviews inspect diffs for TODO/mock/stub/hardcoded data, confirm each has a filed and cited gap/plan, and that closed items were cleaned and indexed.
