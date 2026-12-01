
#!/usr/bin/env python3

"""
NanoCTF — The Broken RSA
Automated cryptographic solution.

Usage:
    uv run solution.py broken_rsa_build/challenge

Output:
    recovered.wav

Dependency:
    uv add pycryptodome
"""

import argparse
import hashlib
from itertools import combinations
from pathlib import Path

from Crypto.PublicKey import RSA
from Crypto.Util.number import GCD, inverse
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Hash import SHA256


RSA_E = 65537
NONCE_SIZE = 16
TAG_SIZE = 16


def fingerprint(key):
    """SHA-256 fingerprint of DER-encoded public key."""
    der = key.export_key(format="DER")
    return hashlib.sha256(der).hexdigest()


def load_public_keys(directory):
    """Load all public RSA keys."""
    files = sorted(directory.glob("*.pem"))

    if len(files) != 5:
        raise ValueError(
            f"Expected 5 public keys, found {len(files)}"
        )

    keys = []

    for path in files:
        key = RSA.import_key(path.read_bytes())

        if key.has_private():
            raise ValueError(f"Private key found: {path}")

        keys.append((path, key))

    return keys


def find_shared_prime(keys):
    """Find the shared prime through pairwise GCD."""

    print("[1/5] Investigating RSA public keys...")

    matches = []

    for (path1, key1), (path2, key2) in combinations(keys, 2):

        common = GCD(key1.n, key2.n)

        print(
            f"  {path1.name} vs {path2.name}: "
            f"{'SHARED FACTOR FOUND' if common > 1 else 'OK'}"
        )

        if common > 1:
            if common == key1.n or common == key2.n:
                raise ValueError("Duplicate or invalid RSA modulus")

            matches.append(
                (path1, key1, path2, key2, common)
            )

    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one compromised pair; "
            f"found {len(matches)}"
        )

    print("\n[2/5] Shared prime discovered.")

    return matches[0]


def identify_target(keys, fingerprint_file):
    """Identify recipient key from its SHA-256 fingerprint."""

    expected = fingerprint_file.read_text().strip().lower()

    for path, key in keys:
        actual = fingerprint(key).lower()

        if actual == expected:
            print(f"  Target RSA key: {path.name}")
            return key

    raise ValueError("Target fingerprint did not match any public key")


def recover_private_key(public_key, shared_prime):
    """Factor target modulus and reconstruct RSA private key."""

    print("\n[3/5] Recovering RSA private key...")

    n = public_key.n
    e = public_key.e

    if n % shared_prime != 0:
        raise ValueError(
            "Discovered prime does not divide target modulus"
        )

    q = n // shared_prime

    if shared_prime * q != n:
        raise ValueError("RSA factorization verification failed")

    phi = (shared_prime - 1) * (q - 1)

    if GCD(e, phi) != 1:
        raise ValueError("RSA exponent is not invertible")

    d = inverse(e, phi)

    private_key = RSA.construct(
        (n, e, d, shared_prime, q)
    )

    print("  RSA private key recovered.")
    return private_key


def decrypt_session_key(private_key, encrypted_key):
    """Decrypt AES key using RSA-OAEP SHA-256."""

    cipher = PKCS1_OAEP.new(
        private_key,
        hashAlgo=SHA256
    )

    aes_key = cipher.decrypt(encrypted_key)

    if len(aes_key) != 32:
        raise ValueError("Unexpected AES key length")

    print("  AES-256 session key recovered.")

    return aes_key


def decrypt_payload(aes_key, encrypted_payload, output_path):
    """Authenticate and decrypt AES-256-GCM payload."""

    print("\n[4/5] Decrypting audio payload...")

    if len(encrypted_payload) < NONCE_SIZE + TAG_SIZE:
        raise ValueError("Encrypted payload is too short")

    nonce = encrypted_payload[:NONCE_SIZE]

    tag = encrypted_payload[
        NONCE_SIZE:NONCE_SIZE + TAG_SIZE
    ]

    ciphertext = encrypted_payload[
        NONCE_SIZE + TAG_SIZE:
    ]

    cipher = AES.new(
        aes_key,
        AES.MODE_GCM,
        nonce=nonce
    )

    wav_data = cipher.decrypt_and_verify(
        ciphertext,
        tag
    )

    if not wav_data.startswith(b"RIFF") or wav_data[8:12] != b"WAVE":
        raise ValueError("Recovered data is not a valid WAV file")

    output_path.write_bytes(wav_data)

    print(f"  Recovered WAV: {output_path}")
    print(f"  Size: {len(wav_data):,} bytes")


def main():

    parser = argparse.ArgumentParser(
        description="Solve NanoCTF The Broken RSA"
    )

    parser.add_argument(
        "challenge",
        help="Path to challenge directory"
    )

    parser.add_argument(
        "-o",
        "--output",
        default="recovered.wav",
        help="Output WAV filename"
    )

    args = parser.parse_args()

    root = Path(args.challenge)

    public_dir = root / "public_keys"
    transmission = root / "transmission"

    fingerprint_file = (
        transmission / "intercepted.txt"
    )

    # Extract fingerprint from intercepted.txt.
    metadata = fingerprint_file.read_text()

    marker = "Recipient public-key SHA256 fingerprint:"

    if marker not in metadata:
        raise ValueError("Recipient fingerprint not found")

    fingerprint_value = metadata.split(marker, 1)[1].strip().splitlines()[0]

    temporary_fingerprint = Path(".target_fingerprint.tmp")
    temporary_fingerprint.write_text(fingerprint_value)

    try:
        keys = load_public_keys(public_dir)

        # Discover shared prime.
        _, _, _, _, shared_prime = find_shared_prime(keys)

        # Identify the intended recipient.
        target = identify_target(keys, temporary_fingerprint)

        # Recover target RSA private key.
        private_key = recover_private_key(
            target,
            shared_prime
        )

        # Load encrypted files.
        encrypted_key = (
            transmission / "key.enc"
        ).read_bytes()

        encrypted_payload = (
            transmission / "payload.enc"
        ).read_bytes()

        # Decrypt AES key.
        aes_key = decrypt_session_key(
            private_key,
            encrypted_key
        )

        # Decrypt WAV.
        output_path = Path(args.output)

        decrypt_payload(
            aes_key,
            encrypted_payload,
            output_path
        )

    finally:
        temporary_fingerprint.unlink(missing_ok=True)

    print("\n[5/5] SOLUTION COMPLETE")
    print("RSA vulnerability: Shared prime factor")
    print("AES authentication: PASSED")
    print(f"Recovered audio: {output_path.resolve()}")
    print("\nNext step: Decode the Morse transmission manually.")


if __name__ == "__main__":
    main()
