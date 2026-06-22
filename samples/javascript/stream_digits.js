// stream_digits.js
// Math-KAT sample: Node.js → stream to SHA-256 → compare against manifest
//
// Usage: node stream_digits.js [count]
//
// This example demonstrates the Math-KAT pattern in Node.js:
//   - Generate sequence terms
//   - Pipe each through crypto SHA-256
//   - Compare hex digest against expected manifest hash
// No files written, no temp data, no disk I/O.

const crypto = require('crypto');

// Expected hashes from Math-KAT manifest (A000040 prime numbers)
const EXPECTED = {
    min:      '5991e67de21b5e0aac4191be06e69b5e32e8431858a108c4029906aaa96a1371',
    ci_smoke: '18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048',
};

function* simpleSieve(limit) {
    if (limit < 2) return;
    yield 2;
    if (limit < 3) return;
    const size = Math.floor((limit - 1) / 2);
    const sieve = new Uint8Array(size).fill(1);
    for (let p = 3; p * p <= limit; p += 2) {
        const idx = Math.floor(p / 2) - 1;
        if (sieve[idx]) {
            const step = p;
            const start = Math.floor(p * p / 2) - 1;
            for (let i = start; i < size; i += step) sieve[i] = 0;
        }
    }
    for (let i = 0; i < size; i++) {
        if (sieve[i]) yield 2 * i + 1;
    }
}

function verifyGenerator(generator, count, expected) {
    const hash = crypto.createHash('sha256');
    let i = 0;
    for (const term of generator) {
        if (i++ >= count) break;
        hash.update(`${term}\n`);
    }
    const computed = hash.digest('hex');
    const match = computed === expected;
    console.log(`${count.toString().padStart(7)} terms  ${match ? '✓ PASS' : '✗ FAIL'}  sha256=${computed.slice(0, 16)}...`);
    return match;
}

const count = parseInt(process.argv[2]) || 1000;

console.log('Math-KAT Node.js Sample — A000040 Prime Numbers');
console.log('='.repeat(55));

// min tier (100 primes)
const limit100 = 550;
verifyGenerator(simpleSieve(limit100), 100, EXPECTED.min);

// ci_smoke tier (1000 primes)
const limit1000 = 8000;
verifyGenerator(simpleSieve(limit1000), 1000, EXPECTED.ci_smoke);

console.log('='.repeat(55));
console.log('No files written. No disk I/O. Instant verdict.');
