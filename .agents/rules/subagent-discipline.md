# Rule: Subagent Discipline (binding)
Binding for every orchestrator and subagent.

1. **Concurrency**: at most 2 live subagents; dispatch a wave, collect/verify, then dispatch the next. Sequential (0–1) is preferred whenever tracks touch the same files.
2. **Self-contained prompts, zero recon**: the orchestrator supplies exact file paths, quoted verified signatures/types, design decisions, environment facts (verify commands, known warnings) and scope boundaries. Subagents don't discover the codebase; reads are limited to files they edit. A missing fact → stop and return the precise question.
3. **Write-first**: ~10–15 steps (writes, then one verify pass at the end, not after every file). Resume via `sessionID` with an "execute" prompt and the remaining-work list; don't re-read verified material.
4. **Context**: a subagent that over-ran on recon is resumed (context kept), not restarted. The orchestrator re-inlines verified facts into later prompts of the batch.
5. **Orchestrator duties**: split scopes so parallel tracks can't edit the same file; after each wave sanity-check `git diff --stat`, spot-read, run aggregate verification (`cargo check/clippy/test` at the workspace), then commit.
