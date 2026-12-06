# Shared Python Makefile rules for Tantra Labs Python repositories (Plan 0023 R1)
VENV_BIN ?= ../$(if $(wildcard ../.venv/bin/pytest),.venv/bin,.venv/bin)
RUFF ?= $(if $(wildcard .venv/bin/ruff),.venv/bin/ruff,ruff)
MYPY ?= $(if $(wildcard .venv/bin/mypy),.venv/bin/mypy,mypy)
PYTEST ?= $(if $(wildcard .venv/bin/pytest),.venv/bin/pytest,pytest)

.PHONY: lint fmt-check typecheck test check

lint:
	$(RUFF) check .

fmt-check:
	$(RUFF) format --check .

typecheck:
	$(MYPY) --strict $(PY_PKG) tests

test:
	$(PYTEST) -q tests

check: lint fmt-check typecheck test
