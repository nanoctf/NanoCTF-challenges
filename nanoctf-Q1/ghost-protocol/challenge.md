# Ghost Protocol

**Category:** Reverse Engineering  
**Difficulty:** Easy  
**Points:** 100  
**Attachment:** `ghost-protocol.exe`  
**Flag format:** `nanoCTF{...}`

An abandoned Windows utility still asks for a license key. The vendor insists the activation routine is unbreakable. Inspect the executable, understand the validation path, and recover the flag.

The application is self-contained. No network connection or Windows installation is required if you use a PE analysis tool.

**Suggested tools:** Ghidra, strings, x64dbg.
