#!/usr/bin/env bash
# Initialize submodules and prepare the shared workspace Python environment.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> Initializing git submodules"
git submodule update --init --recursive

if [[ ! -d .venv ]]; then
  echo "==> Creating workspace .venv"
  if command -v uv >/dev/null 2>&1; then
    uv venv .venv --python 3.12
  else
    python3 -m venv .venv
  fi
fi

echo "==> Installing pinned Python dependencies from requirements-lock.txt"
if command -v uv >/dev/null 2>&1; then
  uv pip install --python .venv/bin/python -r requirements-lock.txt
else
  .venv/bin/python -m pip install -r requirements-lock.txt
fi

echo "==> Bootstrap complete."
echo "Note: For SSH push access on submodules using HTTPS .gitmodules URLs, run:"
echo '  git config --global url."git@github.com-dev:tantra-labs/".insteadOf "https://github.com/tantra-labs/"'
