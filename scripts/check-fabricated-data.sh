#!/usr/bin/env bash
# CI grep gate (root gap 0012, step 8): non-test source must not reintroduce the fabricated-data
# patterns removed under root gap 0012. A missing value is reported as unavailable (null, a typed
# error, `PortError::unavailable`), never invented.
#
#   scripts/check-fabricated-data.sh        # exit 1 and list offending lines
#
# Test code (tests/, *_test.rs, test_*.py, *.test.ts[x], fixtures) is out of scope: deterministic
# fixtures are allowed there. Each allow-listed source file below cites the open gap that removes it.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

EXCLUDES=(
  --glob '!**/target/**'
  --glob '!**/node_modules/**'
  --glob '!**/.next/**'
  --glob '!**/.venv/**'
  --glob '!**/tests/**'
  --glob '!**/fixtures/**'
  --glob '!**/*_test.rs'
  --glob '!**/test_*.py'
  --glob '!**/*.test.ts'
  --glob '!**/*.test.tsx'
  --glob '!**/docs/**'
  --glob '!**/CHANGELOG*'
)

status=0

# check <label> <pattern> <allow-glob|-> <paths...>
check() {
  local label="$1" pat="$2" allow="$3"
  shift 3
  local extra=()
  if [[ "$allow" != "-" ]]; then
    extra=(--glob "!$allow")
  fi
  local out
  if out=$(rg --pcre2 -n --no-heading "${EXCLUDES[@]}" "${extra[@]}" -e "$pat" "$@" 2>/dev/null); then
    echo "fabricated-data pattern ($label):"
    echo "$out" | sed 's/^/  /'
    status=1
  fi
}

# 1. Removed synthetic market-data generators (ui 0008, ui-web 0079, dashboard sparkline).
#    Allowed: tantra-ui/crates/tantra-cli/src/backtest_gen.rs until tantra-ui gap 0014 closes.
check "synthetic market-data generator" \
  '\b(generate_market_bars|synthetic_bars|deterministicOiProfile|buildOptionChainRows|syntheticPoints)\b' \
  'tantra-ui/crates/tantra-cli/src/backtest_gen.rs' \
  tantra-ui/crates tantra-ui-web/src tantra-runtime/crates tantra-agent/crates tantra-ffi/crates tantra-ffi/python/tantra

# 2. Sine-wave "market" series in UI / strategy code. Polar-chart geometry is allowed.
check "sine-wave series in UI/strategy code" \
  '\.sin\(\)|Math\.sin\(' \
  'tantra-ui-web/src/components/organisms/journal/JournalDashboardView.tsx' \
  tantra-ui/crates tantra-ui-web/src

# 3. Fabricated tool results (tantra-agent 0011).
check "fabricated tool result" 'ALL PASSED' - tantra-agent/crates

# 4. Python broker adapters: inbound zero defaults (tantra-adapters 0013).
check "adapter zero default" '\.get\("[A-Za-z_]+",\s*0\)' - tantra-adapters/tantra_adapters

# 5. FFI runner: zero fill price for orders without one (tantra-ffi 0009).
check "zero fill price" 'unwrap_or\((tantra_core::)?Price::ZERO\)' - tantra-ffi/crates

# 6. Options chain: unknown OI / change / volume served as 0 (tantra-runtime 0027).
check "options-chain zero stand-in" \
  '\b(oi|oi_change_pct|ltp_change_pct|volume):\s*Decimal::ZERO' - \
  tantra-runtime/crates/tantra-runtime-api/src tantra-runtime/crates/tantra-runtime-api-rest/src

# 7. Broker mappings: missing wire price/quantity defaulted to zero (tantra-exec 0015, closed).
check "broker mapping zero default" \
  'unwrap_or\((tantra_core::)?(Price|Quantity)::ZERO\)' - \
  tantra-exec/crates/tantra-exec-zerodha/src tantra-exec/crates/tantra-exec-upstox/src tantra-exec/crates/tantra-exec-angelone/src

if [[ $status -eq 0 ]]; then
  echo "fabricated-data gate: OK"
fi
exit $status
