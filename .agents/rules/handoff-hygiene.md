---
paths: ["**/HANDOFF.md"]
---
# HANDOFF.md Hygiene (binding)
1. Each actively worked repo keeps `.agents/HANDOFF.md` (lazily created) with Phase/Slice Status, Decisions & Discoveries, Immediate Next Step, Operating Invariants. Submodule files track their in-flight slice; the root tracks cross-repo state and points at submodule files instead of duplicating. Update in the same change that alters any section.
2. Trim in the same edit that makes something stale: issues no longer reproducible; gaps now closed (the gap doc with `Status: closed` + closing commit is the record; HANDOFF is never a gap's only tracker); run/build/test reports superseded by a newer run (keep only the latest, only while relevant to the Immediate Next Step).
3. Growth trigger: if a new reader can't scan it in about a minute, do a dedicated trim, folding completed slices to one line (milestone + commit/PR pointer).
4. HANDOFF is forward-looking scratch state, not a changelog or build log: closed gaps -> gap doc; resolved bugs/completed slices -> git history; past reports -> CI logs.
5. Non-trivial implementation reviews include a quick HANDOFF read; stale entries are trimmed in that change.
