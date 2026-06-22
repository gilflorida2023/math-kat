// main.rs
// Math-KAT sample: Rust prime sieve → stdout → pipe to CLI verifier
//
// Build: cargo build --release
// Usage: ./target/release/math-kat-sample 1000 | math-kat verify --stdin --sequence A000040
//
// Cargo.toml:
//   [package]
//   name = "math-kat-sample"
//   version = "0.1.0"
//   edition = "2021"

use std::env;

fn simple_sieve(limit: usize) -> impl Iterator<Item = usize> {
    let mut primes = Vec::new();
    if limit < 2 { return primes.into_iter(); }
    primes.push(2);
    if limit < 3 { return primes.into_iter(); }

    let size = (limit - 1) / 2;
    let mut sieve = vec![true; size];
    let mut p = 3;
    while p * p <= limit {
        let idx = p / 2 - 1;
        if let Some(true) = sieve.get(idx) {
            let step = p;
            let start = p * p / 2 - 1;
            for i in (start..size).step_by(step) {
                sieve[i] = false;
            }
        }
        p += 2;
    }
    for (i, &is_prime) in sieve.iter().enumerate() {
        if is_prime {
            primes.push(2 * i + 1);
        }
    }
    primes.into_iter()
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let n: usize = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(1000);
    let limit = if n < 6 { 13 } else { (n as f64 * (n as f64).ln().max(1.0)).ceil() as usize };
    for p in simple_sieve(limit).take(n) {
        println!("{}", p);
    }
}
