#!/usr/bin/env bash
# generate_hpc_manifest.sh
# Generate A000040 HPC tiers (10^12, 10^13 primes) using fastsieve.
#
# Requirements:
#   - fastsieve installed and on PATH
#   - 100+ GB RAM (for 10^12 primes)
#   - 14+ hours of wall time (for 10^12 primes)
#
# Usage:  bash scripts/generate_hpc_manifest.sh

set -euo pipefail

FASTSIEVE="$(which fastsieve 2>/dev/null || true)"
if [ -z "$FASTSIEVE" ]; then
    echo "Error: fastsieve not found on PATH" >&2
    echo "Build from: https://github.com/gilflorida2023/fastsieve" >&2
    exit 1
fi

MANIFEST="manifests/A000040.json"
LIMITS=("1000000000000" "10000000000000")
TIERS=("hpc_1e12" "hpc_1e13")
CHECKPOINT_EVERY="1000000000" # every 10^9 terms

echo "=== Math-KAT HPC Prime Manifest Generator ==="
echo "Using fastsieve: $FASTSIEVE"
echo ""

for i in "${!LIMITS[@]}"; do
    LIMIT="${LIMITS[$i]}"
    TIER="${TIERS[$i]}"

    echo "--- Generating $TIER (primes <= $LIMIT) ---"
    echo "This will take hours and use significant RAM."
    echo ""

    # Run fastsieve with hash output and checkpointing
    TEMP_FILE=$(mktemp)
    $FASTSIEVE --limit "$LIMIT" --hash-output --checkpoint "$CHECKPOINT_EVERY" > "$TEMP_FILE"

    # Parse the hash output
    COMPUTED_HASH=$(grep -oP 'SHA256:\K[0-9a-f]{64}' "$TEMP_FILE" || true)
    TOTAL_TERMS=$(grep -oP 'Total terms:\K\d+' "$TEMP_FILE" || true)

    if [ -z "$COMPUTED_HASH" ]; then
        echo "Error: could not extract hash from fastsieve output" >&2
        exit 1
    fi

    echo "Computed SHA256: $COMPUTED_HASH"
    echo "Total terms: $TOTAL_TERMS"

    # Update manifest
    python3 -c "
import json
m = json.load(open('$MANIFEST'))
for t in m['verification_tiers']:
    if t['tier'] == '$TIER':
        t['sha256'] = '$COMPUTED_HASH'
        t['total_terms'] = $TOTAL_TERMS
        t['generated'] = True
        t.pop('notes', None)
        break
json.dump(m, open('$MANIFEST', 'w'), indent=2)
print('$MANIFEST updated for $TIER')
"

    rm -f "$TEMP_FILE"
done

echo ""
echo "Done. Verify with: math-kat verify A000040 --tier hpc_1e12"
