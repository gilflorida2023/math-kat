// verify_stream.go
// Math-KAT sample: Go prime sieve → SHA-256 streaming verification
//
// Usage: go run verify_stream.go [count]
//
// Build: go build -o verify_stream verify_stream.go
// Pipe:  ./sieve | math-kat verify --stdin

package main

import (
	"crypto/sha256"
	"fmt"
	"os"
	"strconv"
)

func simpleSieve(limit int, out chan<- int) {
	defer close(out)
	if limit < 2 {
		return
	}
	out <- 2
	if limit < 3 {
		return
	}
	size := (limit - 1) / 2
	sieve := make([]bool, size)
	for i := range sieve {
		sieve[i] = true
	}
	for p := 3; p*p <= limit; p += 2 {
		idx := p/2 - 1
		if sieve[idx] {
			step := p
			start := p*p/2 - 1
			for i := start; i < size; i += step {
				sieve[i] = false
			}
		}
	}
	for i, ok := range sieve {
		if ok {
			out <- 2*i + 1
		}
	}
}

func main() {
	n := 1000
	if len(os.Args) > 1 {
		if v, err := strconv.Atoi(os.Args[1]); err == nil {
			n = v
		}
	}

	// Expected hash from Math-KAT manifest (A000040 ci_smoke)
	expected := "18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048"

	// Estimate upper bound for nth prime
	limit := n
	if n >= 6 {
		limit = int(float64(n) * (float64(n) + 1.0))
	}
	if limit < 13 {
		limit = 13
	}

	// Stream: generate → SHA-256 (no file, no temp)
	h := sha256.New()
	ch := make(chan int, 1024)
	go simpleSieve(limit, ch)

	count := 0
	for p := range ch {
		if count >= n {
			break
		}
		fmt.Fprintf(h, "%d\n", p)
		count++
	}

	computed := fmt.Sprintf("%x", h.Sum(nil))
	match := computed == expected

	fmt.Printf("A000040  %d primes  ", count)
	if match {
		fmt.Print("✓ PASS")
	} else {
		fmt.Print("✗ FAIL")
	}
	fmt.Printf("  sha256=%s...\n", computed[:16])
	fmt.Println("No files written. No disk I/O.")
}
