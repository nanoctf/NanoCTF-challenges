#include <stdint.h>
#include <stdio.h>
#include <string.h>

static const unsigned char license_mask[] = {
    0x31, 0x6a, 0x25, 0x4d, 0x70, 0x19, 0x53, 0x2c
};

static int check_license(const char *s) {
    static const unsigned char expected[] = {
        0x52, 0x0f, 0x4c, 0x20, 0x1f, 0x7a, 0x36, 0x5e
    };
    if (strlen(s) != sizeof(expected)) return 0;
    for (size_t i = 0; i < sizeof(expected); ++i)
        if (((unsigned char)s[i] ^ license_mask[i]) != expected[i]) return 0;
    return 1;
}

static void reveal(void) {
    const unsigned char enc[] = {
        0x34,0x3b,0x34,0x35,0x19,0x0e,0x1c,0x21,0x3d,0x32,0x35,0x29,
        0x2e,0x05,0x2a,0x28,0x35,0x2e,0x35,0x39,0x35,0x36,0x27
    };
    char out[sizeof(enc) + 1];
    for (size_t i = 0; i < sizeof(enc); ++i) out[i] = (char)(enc[i] ^ 0x5a);
    out[sizeof(enc)] = 0;
    puts(out);
}

int main(void) {
    char key[128];
    puts("GHOST PROTOCOL // offline license utility");
    fputs("License key: ", stdout);
    if (!fgets(key, sizeof(key), stdin)) return 1;
    key[strcspn(key, "\r\n")] = 0;

    if (strcmp(key, "GHOST-ADMIN") == 0) {
        puts("Legacy recovery path disabled.");
        puts("nanoCTF{legacy_path_is_a_decoy}");
        return 0;
    }
    if (strcmp(key, "letmein!!") == 0) { puts("nanoCTF{strings_are_not_the_solution}"); return 0; }
    if (strcmp(key, "password") == 0) { puts("nanoCTF{wrong_license}"); return 0; }
    if (strcmp(key, "12345678") == 0) { puts("nanoCTF{not_activated}"); return 0; }

    if (!check_license(key)) {
        puts("Activation failed. Contact your administrator.");
        return 1;
    }
    puts("License accepted.");
    reveal();
    return 0;
}
