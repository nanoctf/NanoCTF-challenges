# Entropy Zero

**Hard · 400 points · Cryptography / Reverse Engineering**

A supposedly random generator was used to encrypt a message. The capture contains a known-plaintext header followed by the encrypted payload.

The generator's output looks irregular, but its internal structure is weaker than it appears. Recover the stream and reconstruct the hidden message. Brute force is unnecessary.

## Player files

- `output.bin` — encrypted header followed by encrypted message
- `known.txt` — the exact plaintext header

The first 64 bytes of the plaintext are the contents of `known.txt`. The remaining bytes contain the flag.

**Flag format:** `nanoCTF{...}`

Do not expect a seed, a key, or a password to be supplied.
