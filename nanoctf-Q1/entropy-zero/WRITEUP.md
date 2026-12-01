# Entropy Zero — Organizer Write-up

The file begins with a 64-byte known plaintext header (`A` repeated). XORing this header with the first 64 ciphertext bytes exposes 512 consecutive bits of the generator's output.

The generator is a 64-bit linear-feedback shift register (LFSR). Its output therefore obeys a linear recurrence over GF(2). Berlekamp–Massey recovers the shortest recurrence from the observed sequence. The solver then extends the recovered stream and XORs it with the remaining ciphertext.

Run:

```sh
python3 solve.py
```
 
Expected output:

```
nanoCTF{linear_feedback_is_not_randomness}
```

No brute force is involved. The structural flaw is linear state evolution combined with a known-plaintext prefix.
