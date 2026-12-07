# Rule: Subagent Zero-Recon (binding)
Binding for every spawned subagent (complements `subagent-discipline.md`, which binds the orchestrator to send self-contained prompts). Origin: 2026-11-01, coder sessions burned their whole step budget on recon and produced ~no edits.

A subagent **writes, not explores**.
1. **Banned** (each counts against the ~10–15 step budget): `ls`/glob to orient or verify prompt-stated paths; broad `grep` sweeps; reading any file other than the exact files to edit plus at most the 2 verification reads the prompt budgets; re-reading files the prompt quotes; reading registry/vendored crate sources unless budgeted; re-reading your own finished work.
2. **Prompt facts are ground truth** (paths, line numbers, type shapes, fields, mechanics).
3. **Missing fact**: stop and return one precise question; don't recon.
4. **Uncertain API** ("assumed X; if it fails use Y"): write X and let the compiler decide; one fix loop, no source archaeology.
5. **Budget**: writes first, ≤2 verification reads, one verify pass at the end.
6. **Exception**: explore/noter/auditor agents may recon but must return compact facts and not edit.

Enforcement: the orchestrator checks the first moves (dispatch → immediate edits). Recon past step 4 means hard-stop, salvage facts, resume write-only via `sessionID` (or re-dispatch with stricter inlining).
