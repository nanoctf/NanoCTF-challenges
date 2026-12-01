# Deadlock — maintainer write-up

**Flag:** `nanoCTF{deadlock_trace}`

1. The ELF is stripped, so locate `main` from the entry point and follow calls.
2. `DEADLOCK_VERBOSE` prints five decoy flags. It is not required for the success path.
3. `environment_ok` uses `ptrace(PTRACE_TRACEME, ...)`; a process already being traced fails this check. Run normally, patch the check, or reason about it statically.
4. `print_secret` XORs each byte of a static array with `0x5a`.

The checksum/verbose output is deliberately irrelevant to the flag.
