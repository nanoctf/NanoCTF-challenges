# Deadlock

**Category:** Reverse Engineering  
**Difficulty:** Medium  
**Points:** 250  
**Attachment:** `deadlock`  
**Flag format:** `nanoCTF{...}`

A Linux service diagnostic tool exits early when it thinks its execution environment is being inspected. Its log messages are not all trustworthy. Follow the actual execution path and reconstruct the secret.

The binary is built for Linux x86-64. Static analysis is possible; dynamic analysis may require understanding its environment check.

**Suggested tools:** Ghidra, GDB, objdump, strace.
