/* verify_stream.c
 * Math-KAT sample: C prime sieve → SHA-256 streaming verification
 *
 * Build: gcc -O3 -lcrypto -o verify_stream verify_stream.c
 * Usage: ./verify_stream [count]
 *
 * Pipe mode: ./verify_stream --pipe 1000 | math-kat verify --stdin
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <openssl/sha.h>

void print_usage(const char *name) {
    fprintf(stderr, "Usage: %s [--pipe] [count]\n", name);
    fprintf(stderr, "  --pipe    Output to stdout (for math-kat verify --stdin)\n");
    fprintf(stderr, "  count     Number of primes to generate (default: 1000)\n");
    exit(1);
}

int main(int argc, char *argv[]) {
    int pipe_mode = 0;
    int n = 1000;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--pipe") == 0) {
            pipe_mode = 1;
        } else if (argv[i][0] == '-') {
            print_usage(argv[0]);
        } else {
            n = atoi(argv[i]);
        }
    }

    /* Expected hash from Math-KAT manifest (A000040 ci_smoke) */
    const char *expected = "18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048";

    /* Estimate upper bound for nth prime */
    int limit = n < 6 ? 13 : (int)(n * (log(n) + log(log(n))));

    /* Sieve */
    if (limit < 2) return 0;

    int size = (limit - 1) / 2;
    unsigned char *sieve = calloc(size, 1);
    memset(sieve, 1, size);

    /* SHA-256 context */
    SHA256_CTX ctx;
    if (!pipe_mode) SHA256_Init(&ctx);

    if (!pipe_mode) {
        unsigned char buf[32];
        char hex[65];
        snprintf(buf, sizeof(buf), "%d\n", 2);
        SHA256_Update(&ctx, buf, strlen((char*)buf));
    } else {
        printf("2\n");
    }
    int count = 1;

    for (int p = 3; p * p <= limit && count < n; p += 2) {
        int idx = p / 2 - 1;
        if (sieve[idx]) {
            int step = p;
            int start = p * p / 2 - 1;
            for (int i = start; i < size; i += step)
                sieve[i] = 0;
        }
    }

    for (int i = 0; i < size && count < n; i++) {
        if (sieve[i]) {
            int prime = 2 * i + 1;
            if (pipe_mode) {
                printf("%d\n", prime);
            } else {
                unsigned char buf[32];
                snprintf((char*)buf, sizeof(buf), "%d\n", prime);
                SHA256_Update(&ctx, buf, strlen((char*)buf));
            }
            count++;
        }
    }

    free(sieve);

    if (!pipe_mode) {
        unsigned char digest[SHA256_DIGEST_LENGTH];
        SHA256_Final(digest, &ctx);

        char computed[65];
        for (int i = 0; i < 32; i++)
            sprintf(computed + i * 2, "%02x", digest[i]);
        computed[64] = 0;

        int match = (strcmp(computed, expected) == 0);
        printf("A000040  %d primes  %s  sha256=%.16s...\n",
               count, match ? "✓ PASS" : "✗ FAIL", computed);
        printf("No files written. No disk I/O.\n");
    }

    return 0;
}
