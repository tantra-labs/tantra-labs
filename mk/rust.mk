# Shared Rust Makefile rules for Tantra Labs Rust workspaces (Plan 0023 R1)
# Canonical build profile is always `prod` (`.agents/rules/build-discipline.md`).

.PHONY: fmt fmt-check clippy check prod test audit

fmt:
	cargo fmt --all

fmt-check:
	cargo fmt --all -- --check

clippy:
	cargo clippy --workspace --all-targets --profile prod -- -D warnings

check: fmt-check clippy

prod:
	cargo build --workspace --locked --profile prod

test:
	cargo test --workspace --locked --profile prod

audit:
	cargo deny check --config ../deny.toml
