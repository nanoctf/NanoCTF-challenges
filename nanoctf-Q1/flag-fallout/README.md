# Flag Fallout

NanoCTF Android reverse-engineering challenge built around extracting candidate flags from an APK and testing them against the CTFd challenge.

## Player brief

An archived Android package contains nine flag records. Eight are decoys. Find the genuine flag and submit it on the NanoCTF challenge page.

## Build

The GitHub Actions workflow at `.github/workflows/build-flag-fallout.yml` builds a minified APK on pushes to this challenge directory and supports manual dispatch. The artifact is named `flag-fallout-apk`.

## Author notes — do not publish with the player attachment

- Application ID: `com.nanoctf.flagfallout`
- Correct flag: `nanoCTF{one_true_flag_eight_false_trails}`
- The APK contains exactly eight decoy flag strings and one genuine flag string.
- The app has no flag verifier and no attempt counter. Players submit candidates through CTFd.
- Configure the CTFd challenge's **Max Attempts** to **10** with **Lockout** behavior. CTFd enforces this server-side.
- R8 minification is enabled. No network permission is requested.
