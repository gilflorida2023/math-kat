// stream_primes.cpp
// Math-KAT sample: C++ prime sieve → pipe to math-kat verify --stdin
//
// Build: g++ -O3 -o stream_primes stream_primes.cpp
// Usage: ./stream_primes 1000 | math-kat verify --stdin --sequence A000040 --tier ci_smoke

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

void simple_sieve(int limit) {
    if (limit < 2) return;
    printf("2\n");
    if (limit < 3) return;

    int size = (limit - 1) / 2;
    std::vector<char> sieve(size, 1);

    for (int p = 3; p * p <= limit; p += 2) {
        int idx = p / 2 - 1;
        if (sieve[idx]) {
            int step = p;
            int start = p * p / 2 - 1;
            for (int i = start; i < size; i += step)
                sieve[i] = 0;
        }
    }

    for (int i = 0; i < size; ++i) {
        if (sieve[i])
            printf("%d\n", 2 * i + 1);
    }
}

int main(int argc, char* argv[]) {
    int n = argc > 1 ? atoi(argv[1]) : 1000;
    // Estimate upper bound for nth prime
    int limit = n < 6 ? 13 : (int)(n * (log(n) + log(log(n))));
    simple_sieve(limit);
    return 0;
}
