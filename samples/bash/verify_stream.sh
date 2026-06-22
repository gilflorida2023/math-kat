#!/usr/bin/env bash
# verify_stream.sh
# Math-KAT sample: Bash prime sieve → SHA-256 streaming verification
#
# Usage: bash verify_stream.sh [count]
# Pipe:  bash verify_stream.sh --pipe 1000 | math-kat verify --stdin
#
# Requires: openssl (for sha256), coreutils (factors, seq)

set -euo pipefail

PIPE_MODE=0
COUNT="${2:-1000}"

if [ "${1:-}" = "--pipe" ]; then
    PIPE_MODE=1
    COUNT="${2:-1000}"
elif [ -n "${1:-}" ]; then
    COUNT="$1"
fi

EXPECTED="18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048"

# Sieve: generate primes using od (odd numbers only)
simple_sieve() {
    local limit="$1"
    local count="$2"
    local i p

    if [ "$limit" -lt 2 ]; then return; fi
    echo 2
    if [ "$limit" -lt 3 ]; then return; fi

    local size=$(( (limit - 1) / 2 ))
    # Use bash associative array for sieve (slow but portable)
    declare -a sieve
    for ((i = 0; i < size; i++)); do sieve[i]=1; done

    for ((p = 3; p * p <= limit; p += 2)); do
        local idx=$(( p / 2 - 1 ))
        if [ "${sieve[$idx]}" -eq 1 ]; then
            local step=$p
            local start=$(( p * p / 2 - 1 ))
            for ((i = start; i < size; i += step)); do
                sieve[i]=0
            done
        fi
    done

    local cnt=0
    for ((i = 0; i < size && cnt < count; i++)); do
        if [ "${sieve[$i]}" -eq 1 ]; then
            echo $(( 2 * i + 1 ))
            cnt=$((cnt + 1))
        fi
    done
}

# Echo the actual limit we will use
LIMIT=$COUNT
if [ "$COUNT" -ge 6 ]; then
    LIMIT=$(awk "BEGIN { printf \"%d\", $COUNT * (log($COUNT) + log(log($COUNT))) }" 2>/dev/null || echo $((COUNT * 10)))
fi
[ "$LIMIT" -lt 13 ] && LIMIT=13

if [ "$PIPE_MODE" -eq 1 ]; then
    simple_sieve "$LIMIT" "$COUNT"
else
    COMPUTED=$(simple_sieve "$LIMIT" "$COUNT" | openssl sha256 -r 2>/dev/null | cut -d' ' -f1 || true)
    if [ -z "$COMPUTED" ]; then
        echo "Error: openssl not available" >&2
        exit 1
    fi
    if [ "$COMPUTED" = "$EXPECTED" ]; then
        echo "A000040  $COUNT primes  ✓ PASS  sha256=${COMPUTED:0:16}..."
    else
        echo "A000040  $COUNT primes  ✗ FAIL  sha256=${COMPUTED:0:16}..."
    fi
    echo "No files written. No disk I/O."
fi
