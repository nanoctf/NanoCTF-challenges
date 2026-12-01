# False Horizon — maintainer write-up

**Flag:** `nanoCTF{false_horizon_jni}`

1. Open the APK in JADX and locate `MainActivity.verify`'s native declaration and JNI call.
2. Inspect `libhorizon.so` in Ghidra. Eight hard-coded input branches return decoy flags.
3. The archived validation routine is a dead end.
4. In `unlock`, each input byte is XORed with `(0x23 + 7*i)` and compared to the corresponding encoded byte. Decoding the 14 bytes yields `reverse_me_now`.
5. Submitting that phrase reaches `build_flag`, which XORs the output bytes with `0x5a`.

No network traffic or server interaction is involved.
