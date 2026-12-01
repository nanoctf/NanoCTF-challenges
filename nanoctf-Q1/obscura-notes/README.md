# Obscura Notes

NanoCTF Android reverse-engineering / application-obfuscation challenge.

## Player brief
An archived field notebook is locked behind a local recovery phrase. Recover the phrase and inspect the app's implementation to reveal the flag.

## Build
The GitHub Actions workflow at `.github/workflows/build-obscura-notes.yml` builds a minified, R8-obfuscated debug APK on pushes to this challenge directory and supports manual dispatch.

The APK is uploaded as the workflow artifact `obscura-notes-apk`. It is debug-signed for easy installation and has no network permissions.

## Author notes
- App ID: `com.nanoctf.obscuranotes`
- Recovery phrase: `m0b1l3_r3v3rs3`
- Flag: `nanoCTF{r8_is_not_a_security_boundary}`
- R8 minification is enabled for both debug and release builds.
- The flag is XOR-encoded in `Vault.java`; the verifier uses a SHA-256 digest.
