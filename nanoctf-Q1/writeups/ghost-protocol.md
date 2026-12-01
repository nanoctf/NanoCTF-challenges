# Ghost Protocol — maintainer write-up

**Flag:** `nanoCTF{ghost_protocol}`

1. Inspect the PE in Ghidra and follow `main` to `check_license`.
2. The eight-byte input is XORed byte-by-byte with `license_mask` and compared with `expected`.
3. XOR the two arrays to recover the accepted key: `ceimocer`.
4. The success path calls `reveal`, which XOR-decodes the flag with `0x5a`.

The strings printed by the other key branches are decoys.
