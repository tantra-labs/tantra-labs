# Rule: Plan & Gap Tracking (binding)
Binding for every orchestrator and subagent in every repo.

## 1. Definitions
- **Gap** (`docs/gaps/XXXX-slug.md`): one missing feature, stub, mock or hardcoded workaround.
- **Plan** (`docs/plans/XXXX-slug.md`): a collection of gaps or multi-phase roadmap.

## 2. Stubbing rule
1. If hardcoded/stub/mock/sample data is used because real functionality is missing, unwired, unverified or out of scope, **file a gap/plan in the repo that should provide it** (the upstream/owning repo, found by root-cause diagnosis, e.g. UI needs an endpoint → `tantra-runtime`; indicator math → `tantra-core`; broker feed → `tantra-adapters`) and update that repo's `docs/{gaps,plans}/README.md` index.
2. In the consuming repo, cite it: a code comment at the workaround (`// stand-in for tantra-core/docs/gaps/0001-quant-transforms.md`) and the gap/plan number in the commit message. No uncited workarounds or silent stub data.

## 3. Numbering & templates
Per-repo sequential `0001…`, never reused. Each repo with gaps/plans keeps `docs/gaps/README.md` / `docs/plans/README.md` as index.
- Gap: `# XXXX — Title`, `**Status**: open | closed (link commit/PR)`, sections *What's stubbed or hardcoded*, *Why*, *How to close it*.
- Plan: `# XXXX — Title`, `**Status**: Proposed | Ready for Implementation | Implemented (link commit/PR)`, sections *0. Executive Summary & Objective*, *1. Context & Gaps Covered*, *2. Component Specifications & Phases*.

## 4. Closing
When implemented and verified (tests, lint/check clean): delete the doc from active `docs/{plans,gaps}/`, record number/title/area/closing commit under "Implemented plans"/"Closed gaps" in the README index (no dangling links), and update workspace references (`docs/future-work-bottoms-up-build-order.md`, `HANDOFF.md`). Git history plus the index is the permanent record.

## 5. Enforcement
Reviews inspect diffs for `TODO`/`mock`/`stub`/hardcoded data, confirm each has a filed and cited gap/plan, and confirm closed items were cleaned up and indexed.
