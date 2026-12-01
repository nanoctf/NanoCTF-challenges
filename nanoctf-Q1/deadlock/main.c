#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/ptrace.h>
#include <unistd.h>

static int environment_ok(void) {
    /* PTRACE_TRACEME returns -1 when already traced. */
    return ptrace(PTRACE_TRACEME, 0, 0, 0) != -1;
}

static void print_secret(void) {
    static const unsigned char enc[] = {
        0x34,0x3b,0x34,0x35,0x19,0x0e,0x1c,0x21,0x3e,0x3f,0x3b,0x3e,
        0x36,0x35,0x39,0x31,0x05,0x2e,0x28,0x3b,0x39,0x3f,0x27
    };
    char flag[sizeof(enc) + 1];
    for (size_t i = 0; i < sizeof(enc); ++i) flag[i] = (char)(enc[i] ^ 0x5a);
    flag[sizeof(enc)] = 0;
    puts(flag);
}

int main(void) {
    puts("deadlock diagnostic console v2.1");
    puts("Checking runtime integrity...");
    if (getenv("DEADLOCK_VERBOSE")) {
        puts("nanoCTF{environment_variables_lie}");
        puts("nanoCTF{debugger_detected_not_really}");
        puts("nanoCTF{trace_the_wrong_branch}");
        puts("nanoCTF{symbols_would_help}");
        puts("nanoCTF{deadlock_decoy_05}");
    }
    if (!environment_ok()) {
        puts("Debugger detected. Integrity lockdown.");
        return 2;
    }
    puts("Integrity OK.");
    puts("A checksum routine in this binary is unused.");
    print_secret();
    return 0;
}
