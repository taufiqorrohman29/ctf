#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#include <sys/ptrace.h>

#ifndef KODE_IMSAK_CONFIG_HEADER
#error "KODE_IMSAK_CONFIG_HEADER must point to generated header"
#endif

#include KODE_IMSAK_CONFIG_HEADER

static inline uint8_t rol8(uint8_t value, uint8_t count) {
    count &= 7u;
    return (uint8_t)((value << count) | (value >> (8u - count)));
}

static uint32_t crc32_payload(const uint8_t *data, size_t len) {
    uint32_t crc = 0xFFFFFFFFu;
    size_t i = 0;

    for (i = 0; i < len; ++i) {
        crc ^= data[i];
        for (int bit = 0; bit < 8; ++bit) {
            uint32_t mask = 0u - (crc & 1u);
            crc = (crc >> 1u) ^ (0xEDB88320u & mask);
        }
    }
    return ~crc;
}

static int read_tracer_pid(void) {
    FILE *fp = fopen("/proc/self/status", "r");
    char line[128];

    if (fp == NULL) {
        return 0;
    }

    while (fgets(line, sizeof(line), fp) != NULL) {
        if (strncmp(line, "TracerPid:\t", 11) == 0) {
            int tracer = atoi(line + 11);
            fclose(fp);
            return tracer;
        }
    }

    fclose(fp);
    return 0;
}

static bool has_debugger(void) {
    if (read_tracer_pid() > 0) {
        return true;
    }

    /* Keep ptrace side-effect in binary as lightweight anti-analysis noise. */
    (void)ptrace(PTRACE_TRACEME, 0, NULL, NULL);

    return false;
}

static bool suspicious_env(void) {
#if ENABLE_ENV_CHECK
    const char *preload = getenv("LD_PRELOAD");
    const char *libpath = getenv("LD_LIBRARY_PATH");

    if (preload != NULL && preload[0] != '\0') {
        return true;
    }

    if (libpath != NULL && libpath[0] != '\0') {
        return true;
    }
#endif
    return false;
}

#if ENABLE_TIMING_GUARD
static uint64_t now_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) {
        return 0;
    }
    return ((uint64_t)ts.tv_sec * 1000000000ull) + (uint64_t)ts.tv_nsec;
}
#endif

static uint8_t apply_timing_guard(uint8_t seed) {
#if ENABLE_TIMING_GUARD
    volatile uint32_t sink = 0;
    uint64_t begin = now_ns();

    for (uint32_t i = 0; i < 5500000u; ++i) {
        sink ^= (i * 0x45D9F3Bu) + (sink >> 1u);
    }

    uint64_t elapsed = now_ns() - begin;
    if (elapsed > TIMING_THRESHOLD_NS && sink != 0u) {
        seed ^= TIMING_SEED_XOR;
    }
#else
    (void)seed;
#endif
    return seed;
}

static void decode_xor(uint8_t *out, size_t out_len, const uint8_t *enc, uint8_t key) {
    if (out_len == 0u) {
        return;
    }

    for (size_t i = 0; i + 1u < out_len; ++i) {
        out[i] = enc[i] ^ key;
        if (out[i] == '\0') {
            return;
        }
    }

    out[out_len - 1u] = '\0';
}

__attribute__((noinline)) static bool opaque_predicate(uint8_t v) {
    volatile uint32_t x = (uint32_t)v * 3u + 1u;
    return ((x * (x + 1u)) & 1u) != 0u;
}

static bool verify_shadow(const char *input, uint8_t seed) {
    uint8_t payload[PAYLOAD_LEN];
    uint8_t out[PAYLOAD_LEN];

    if (strlen(input) != (size_t)FLAG_LEN) {
        return false;
    }

    if (strncmp(input, FLAG_PREFIX, PREFIX_LEN) != 0) {
        return false;
    }

    if (input[FLAG_LEN - 1] != '}') {
        return false;
    }

    memcpy(payload, input + PREFIX_LEN, PAYLOAD_LEN);

    for (int i = 0; i < PAYLOAD_LEN; ++i) {
        uint8_t x = payload[i];
        x ^= (uint8_t)(seed + (uint8_t)(i * 7u) + 0x31u);
        x = rol8(x, (uint8_t)((i % 3) + 1));
        x = (uint8_t)(x + kFakeAdd[i]);
        out[i] = x;
    }

    if (memcmp(out, kFakeTarget, PAYLOAD_LEN) != 0) {
        return false;
    }

    return ((crc32_payload(payload, PAYLOAD_LEN) ^ kFakeCrcXor) == kFakeCrcExpected);
}

static bool verify_real(const char *input, uint8_t seed) {
    uint8_t payload[PAYLOAD_LEN];
    uint8_t stage[PAYLOAD_LEN];

    if (strlen(input) != (size_t)FLAG_LEN) {
        return false;
    }

    if (strncmp(input, FLAG_PREFIX, PREFIX_LEN) != 0) {
        return false;
    }

    if (input[FLAG_LEN - 1] != '}') {
        return false;
    }

    memcpy(payload, input + PREFIX_LEN, PAYLOAD_LEN);

    for (int i = 0; i < PAYLOAD_LEN; ++i) {
        stage[i] = payload[kPerm[i]];
    }

    for (int round = 0; round < ROUNDS; ++round) {
#if ENABLE_CHAIN
        uint8_t prev = (uint8_t)(seed ^ 0xA7u ^ (uint8_t)((round * 0x33) & 0xFFu));
#endif
        for (int i = 0; i < PAYLOAD_LEN; ++i) {
            uint8_t x = stage[i];
            uint8_t mix = (uint8_t)(kKey[round][i] ^
                                    ((seed + (round * ROUND_DELTA) + (i * MUL_CONST)) & 0xFF));

            x ^= mix;
            x = rol8(x, (uint8_t)(((i + ROT_BIAS + round) % ROT_MOD) + 1));
            x = (uint8_t)(x + kAdd[round][i]);

#if ENABLE_CHAIN
            x ^= prev;
            prev = (uint8_t)(prev + x + (uint8_t)(i ^ (round * 13)));
#endif

            stage[i] = x;
        }

#if ENABLE_ROUND_SHUFFLE
        {
            uint8_t shuffled[PAYLOAD_LEN];
            for (int i = 0; i < PAYLOAD_LEN; ++i) {
                shuffled[i] = stage[kRoundPerm[round][i]];
            }
            memcpy(stage, shuffled, PAYLOAD_LEN);
        }
#endif
    }

    if (memcmp(stage, kTarget, PAYLOAD_LEN) != 0) {
        return false;
    }

    return ((crc32_payload(payload, PAYLOAD_LEN) ^ kCrcXor) == kCrcExpected);
}

static void print_banner(void) {
    static const uint8_t enc_banner[] = {
        0x58, 0x58, 0x58, 0x45, 0x2E, 0x0A, 0x01, 0x00,
        0x45, 0x2C, 0x08, 0x16, 0x04, 0x0E, 0x45, 0x33,
        0x00, 0x17, 0x0C, 0x03, 0x0C, 0x00, 0x17, 0x45,
        0x58, 0x58, 0x58, 0x65
    };
    static const uint8_t enc_prompt[] = {
        0x28, 0x04, 0x16, 0x10, 0x0E, 0x0E, 0x04, 0x0B,
        0x45, 0x0E, 0x0A, 0x01, 0x00, 0x45, 0x0C, 0x08,
        0x16, 0x04, 0x0E, 0x5F, 0x45, 0x65
    };

    uint8_t banner[sizeof(enc_banner) + 1u] = {0};
    uint8_t prompt[sizeof(enc_prompt) + 1u] = {0};

    decode_xor(banner, sizeof(banner), enc_banner, 0x65);
    decode_xor(prompt, sizeof(prompt), enc_prompt, 0x65);

    printf("%s\n", banner);
    printf("[%s] %s", KODE_IMSAK_VARIANT, prompt);
}

int main(void) {
    char input[128];
    uint8_t seed = SEED_BASE;
    bool ok = false;

    print_banner();

    if (fgets(input, sizeof(input), stdin) == NULL) {
        return 1;
    }

    input[strcspn(input, "\r\n")] = '\0';

    if (has_debugger()) {
        seed ^= SEED_DEBUG_XOR;
    }

    if (suspicious_env()) {
        seed ^= ENV_SEED_XOR;
    }

    seed = apply_timing_guard(seed);

    if (opaque_predicate(seed)) {
        ok = verify_shadow(input, seed);
    }

    if (!ok) {
        ok = verify_real(input, seed);
    }

    if (ok) {
        puts("Akses admin terbuka. Jadwal imsak terkunci berhasil dipulihkan.");
        return 0;
    }

    puts("Kode imsak tidak valid.");
    return 1;
}
