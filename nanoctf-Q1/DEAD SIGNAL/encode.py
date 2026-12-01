
#!/usr/bin/env python3

"""
NanoCTF — The Broken RSA
Hybrid encryption challenge generator.

Dependency:
    uv add pycryptodome

Usage:
    uv run encode.py morse.wav

Output:
    broken_rsa_build/
        challenge/
        organizer/
"""

import argparse
import hashlib
import secrets
from pathlib import Path
from itertools import combinations

from Crypto.PublicKey import RSA
from Crypto.Util.number import getPrime, inverse, GCD
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Hash import SHA256


# ==============================
# CONFIGURATION
# ==============================

RSA_BITS = 2048
AES_BITS = 256
PUBLIC_EXPONENT = 65537
AES_NONCE_SIZE = 16


# ==============================
# RSA GENERATION
# ==============================

def generate_prime():
    """Generate a prime compatible with RSA exponent."""
    while True:
        p = getPrime(RSA_BITS // 2)

        if GCD(PUBLIC_EXPONENT, p - 1) == 1:
            return p


def generate_rsa(shared_prime=None):
    """
    Generate an RSA key.

    If shared_prime is supplied, reuse it.
    Otherwise generate an independent prime.
    """

    p = shared_prime if shared_prime is not None else generate_prime()

    while True:
        q = generate_prime()

        if p == q:
            continue

        n = p * q

        if n.bit_length() != RSA_BITS:
            continue

        phi = (p - 1) * (q - 1)

        if GCD(PUBLIC_EXPONENT, phi) != 1:
            continue

        d = inverse(PUBLIC_EXPONENT, phi)

        return RSA.construct((n, PUBLIC_EXPONENT, d, p, q))


# ==============================
# UTILITIES
# ==============================

def fingerprint(key):
    """Return SHA-256 fingerprint of public key."""
    public_der = key.publickey().export_key(format="DER")
    return hashlib.sha256(public_der).hexdigest()


def save_public_key(key, path):
    path.write_bytes(key.publickey().export_key())


def save_private_key(key, path):
    path.write_bytes(key.export_key())


# ==============================
# SHARED PRIME VALIDATION
# ==============================

def find_shared_prime_pairs(keys):
    """
    Compare all RSA moduli using GCD.

    Does not depend on RSA .p/.q ordering.
    """

    matches = []

    for i, j in combinations(range(len(keys)), 2):

        common = GCD(keys[i].n, keys[j].n)

        if common > 1:
            matches.append((i, j, common))

    return matches


def validate_keys(keys):
    """Require exactly one compromised pair."""

    matches = find_shared_prime_pairs(keys)

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected exactly one shared-prime pair; "
            f"found {len(matches)}"
        )

    i, j, shared_prime = matches[0]

    if shared_prime.bit_length() != RSA_BITS // 2:
        raise RuntimeError("Shared factor has unexpected size")

    if keys[i].n == keys[j].n:
        raise RuntimeError("RSA moduli must be different")

    print("\nRSA relationship verification:")

    for a, b in combinations(range(len(keys)), 2):
        common = GCD(keys[a].n, keys[b].n)

        status = (
            "SHARED PRIME FOUND"
            if common > 1
            else "INDEPENDENT"
        )

        print(f"  Key {a+1} vs Key {b+1}: {status}")

    print("\nExactly one compromised pair verified.")

    return i, j, shared_prime


# ==============================
# HYBRID ENCRYPTION
# ==============================

def encrypt_wav(wav_data):
    """
    Encrypt WAV bytes using AES-256-GCM.

    Format:
        nonce (16 bytes)
        authentication tag (16 bytes)
        ciphertext (remaining bytes)
    """

    aes_key = secrets.token_bytes(AES_BITS // 8)
    nonce = secrets.token_bytes(AES_NONCE_SIZE)

    cipher = AES.new(
        aes_key,
        AES.MODE_GCM,
        nonce=nonce
    )

    ciphertext, tag = cipher.encrypt_and_digest(wav_data)

    encrypted_payload = nonce + tag + ciphertext

    return aes_key, encrypted_payload


def encrypt_session_key(aes_key, rsa_public_key):
    """Encrypt AES key using RSA-OAEP SHA-256."""

    cipher = PKCS1_OAEP.new(
        rsa_public_key.publickey(),
        hashAlgo=SHA256
    )

    return cipher.encrypt(aes_key)


# ==============================
# DECRYPTION VERIFICATION
# ==============================

def verify_decryption(
    encrypted_payload,
    encrypted_key,
    target_private_key,
    original_wav
):
    """Verify RSA and AES decryption end-to-end."""

    rsa_cipher = PKCS1_OAEP.new(
        target_private_key,
        hashAlgo=SHA256
    )

    aes_key = rsa_cipher.decrypt(encrypted_key)

    nonce = encrypted_payload[:AES_NONCE_SIZE]
    tag = encrypted_payload[AES_NONCE_SIZE:AES_NONCE_SIZE + 16]
    ciphertext = encrypted_payload[AES_NONCE_SIZE + 16:]

    aes_cipher = AES.new(
        aes_key,
        AES.MODE_GCM,
        nonce=nonce
    )

    recovered = aes_cipher.decrypt_and_verify(
        ciphertext,
        tag
    )

    if recovered != original_wav:
        raise RuntimeError("WAV verification failed")

    return True


# ==============================
# MAIN
# ==============================

def main():

    parser = argparse.ArgumentParser(
        description="Generate NanoCTF Broken RSA challenge"
    )

    parser.add_argument(
        "wav",
        help="Original Morse WAV file"
    )

    parser.add_argument(
        "-o",
        "--output",
        default="broken_rsa_build",
        help="Output directory"
    )

    args = parser.parse_args()

    wav_path = Path(args.wav)

    if not wav_path.is_file():
        raise SystemExit(f"WAV file not found: {wav_path}")

    wav_data = wav_path.read_bytes()

    if not wav_data:
        raise SystemExit("WAV file is empty")

    root = Path(args.output)

    challenge = root / "challenge"
    public_dir = challenge / "public_keys"
    transmission = challenge / "transmission"

    organizer = root / "organizer"

    public_dir.mkdir(parents=True, exist_ok=True)
    transmission.mkdir(parents=True, exist_ok=True)
    organizer.mkdir(parents=True, exist_ok=True)

    # --------------------------
    # STEP 1: COMPROMISED PAIR
    # --------------------------

    print("[1/6] Generating compromised RSA pair...")

    shared_prime = generate_prime()

    key1 = generate_rsa(shared_prime)
    key2 = generate_rsa(shared_prime)

    keys = [key1, key2]

    # --------------------------
    # STEP 2: DECOYS
    # --------------------------

    print("[2/6] Generating three independent decoys...")

    for _ in range(3):
        keys.append(generate_rsa())

    # --------------------------
    # STEP 3: RANDOMIZE
    # --------------------------

    print("[3/6] Randomizing public key order...")

    secrets.SystemRandom().shuffle(keys)

    # --------------------------
    # STEP 4: VALIDATE
    # --------------------------

    print("[4/6] Validating RSA relationships...")

    i, j, actual_shared_prime = validate_keys(keys)

    compromised_pair = [keys[i], keys[j]]

    # Select one member of compromised pair.
    target = secrets.choice(compromised_pair)

    # Save five public keys.
    for index, key in enumerate(keys, start=1):

        save_public_key(
            key,
            public_dir / f"{index:02}.pem"
        )

        # Organizer-only private keys.
        save_private_key(
            key,
            organizer / f"{index:02}_private.pem"
        )

    # --------------------------
    # STEP 5: AES ENCRYPTION
    # --------------------------

    print("[5/6] Encrypting WAV with AES-256-GCM...")

    aes_key, encrypted_payload = encrypt_wav(wav_data)

    (transmission / "payload.enc").write_bytes(
        encrypted_payload
    )

    # Encrypt session key using target RSA key.
    encrypted_key = encrypt_session_key(
        aes_key,
        target
    )

    (transmission / "key.enc").write_bytes(
        encrypted_key
    )

    # --------------------------
    # STEP 6: METADATA
    # --------------------------

    target_fingerprint = fingerprint(target)

    metadata = f"""INTERCEPTED TRANSMISSION
========================

Recipient public-key SHA256 fingerprint:
{target_fingerprint}

RSA encryption:
RSA-OAEP / SHA-256

Symmetric encryption:
AES-256-GCM

Encrypted session key:
key.enc

Encrypted payload:
payload.enc

Payload binary layout:
16-byte nonce | 16-byte authentication tag | ciphertext

Original transmission format:
WAV audio

The original transmission was recovered intact.
"""

    (transmission / "intercepted.txt").write_text(
        metadata,
        encoding="utf-8"
    )

    # --------------------------
    # ORGANIZER METADATA
    # --------------------------

    (organizer / "target_fingerprint.txt").write_text(
        target_fingerprint + "\n",
        encoding="utf-8"
    )

    (organizer / "shared_prime.txt").write_text(
        str(actual_shared_prime) + "\n",
        encoding="utf-8"
    )

    (organizer / "target_key_index.txt").write_text(
        str(keys.index(target) + 1) + "\n",
        encoding="utf-8"
    )

    (organizer / "generation_info.txt").write_text(
        f"""NanoCTF — The Broken RSA

RSA bits: {RSA_BITS}
Public exponent: {PUBLIC_EXPONENT}
AES: AES-256-GCM
RSA padding: OAEP-SHA256

Total keys: {len(keys)}
Compromised pair: {i+1}, {j+1}
Decoys: 3

Original WAV size: {len(wav_data)} bytes
Encrypted payload size: {len(encrypted_payload)} bytes

Target fingerprint:
{target_fingerprint}
""",
        encoding="utf-8"
    )

    # --------------------------
    # FINAL VERIFICATION
    # --------------------------

    print("[6/6] Performing end-to-end verification...")

    verify_decryption(
        encrypted_payload,
        encrypted_key,
        target,
        wav_data
    )

    print("\n" + "=" * 45)
    print("CHALLENGE GENERATED SUCCESSFULLY")
    print("=" * 45)

    print(f"Original WAV:       {len(wav_data):,} bytes")
    print(f"Encrypted WAV:      {len(encrypted_payload):,} bytes")
    print(f"RSA keys:           {len(keys)}")
    print("Compromised pairs:  1")
    print("Independent decoys: 3")
    print("AES verification:   PASSED")
    print("RSA verification:   PASSED")

    print(f"\nChallenge: {challenge}")
    print(f"Organizer: {organizer}")

    print("\nDO NOT DISTRIBUTE THE ORGANIZER DIRECTORY!")


if __name__ == "__main__":
    main()
