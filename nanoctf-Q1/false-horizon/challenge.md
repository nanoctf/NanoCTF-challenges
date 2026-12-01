# False Horizon

**Category:** Reverse Engineering  
**Difficulty:** Hard  
**Points:** 400  
**Attachment:** `false-horizon.apk`  
**Flag format:** `nanoCTF{...}`

This offline Android authenticator has several convincing recovery screens. The Java layer is only a front end: the meaningful decision is made by a native library. Recover the real flag by tracing the Java-to-native boundary and understanding the native transformation.

The APK includes native libraries for ARM64 and x86-64 emulators. No account, network access, or backend is required.

**Suggested tools:** JADX, apktool, Ghidra, adb.
