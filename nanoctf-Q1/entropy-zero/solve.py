#!/usr/bin/env python3
"""Reference solver: recover the LFSR recurrence with Berlekamp-Massey."""
from pathlib import Path


def bits_from_bytes(data):
    return [(byte >> shift) & 1 for byte in data for shift in range(7, -1, -1)]


def berlekamp_massey(sequence):
    n = len(sequence)
    c = [0] * (n + 1)
    b = [0] * (n + 1)
    c[0] = b[0] = 1
    length = 0
    shift = 1

    for pos in range(n):
        discrepancy = sequence[pos]
        for i in range(1, length + 1):
            discrepancy ^= c[i] & sequence[pos - i]

        if discrepancy:
            previous = c[:]
            for j in range(n + 1 - shift):
                c[j + shift] ^= b[j]
            if 2 * length <= pos:
                length = pos + 1 - length
                b = previous
                shift = 1
            else:
                shift += 1
        else:
            shift += 1

    return c[:length + 1], length


def main():
    ciphertext = Path("output.bin").read_bytes()
    known = Path("known.txt").read_bytes()
    if len(ciphertext) <= len(known):
        raise SystemExit("Ciphertext is missing the encrypted payload")

    known_stream = bytes(a ^ b for a, b in zip(ciphertext, known))
    observed = bits_from_bytes(known_stream)
    connection, degree = berlekamp_massey(observed)
    if degree == 0 or degree > 64:
        raise SystemExit(f"Unexpected recurrence degree: {degree}")

    recovered = observed[:]
    total_bits = len(ciphertext) * 8
    while len(recovered) < total_bits:
        index = len(recovered)
        bit = 0
        for tap in range(1, degree + 1):
            bit ^= connection[tap] & recovered[index - tap]
        recovered.append(bit)

    stream = bytes(
        sum(recovered[i + j] << (7 - j) for j in range(8))
        for i in range(0, total_bits, 8)
    )
    plaintext = bytes(a ^ b for a, b in zip(ciphertext, stream))
    message = plaintext[len(known):]
    print(message.decode("utf-8"))


if __name__ == "__main__":
    main()
