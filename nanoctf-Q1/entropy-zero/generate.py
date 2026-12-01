#!/usr/bin/env python3
"""Organizer-only deterministic artifact generator."""
from pathlib import Path

MASK = (1 << 64) - 1
TAPS = (1 << 63) | (1 << 62) | (1 << 60) | (1 << 59)
INITIAL_STATE = 0xD1CE_BA5E_1234_9876
FLAG = b"nanoCTF{linear_feedback_is_not_randomness}"
KNOWN = b"A" * 64


def stream_bits(state: int, count: int):
    for _ in range(count):
        out = (state >> 63) & 1
        feedback = (state & TAPS).bit_count() & 1
        state = ((state << 1) & MASK) | feedback
        yield out


def pack_bits(bits):
    bits = list(bits)
    return bytes(
        sum(bits[i + j] << (7 - j) for j in range(8))
        for i in range(0, len(bits), 8)
    )


def main():
    plain = KNOWN + FLAG
    bits = stream_bits(INITIAL_STATE, len(plain) * 8)
    keystream = pack_bits(bits)
    ciphertext = bytes(a ^ b for a, b in zip(plain, keystream))
    out = Path("dist")
    out.mkdir(exist_ok=True)
    (out / "output.bin").write_bytes(ciphertext)
    (out / "known.txt").write_bytes(KNOWN)
    print(f"Generated {len(ciphertext)} bytes")


if __name__ == "__main__":
    main()
