#include <jni.h>
#include <string>
#include <cstdint>

static std::string build_flag() {
    const uint8_t data[] = {
        0x34,0x3b,0x34,0x35,0x19,0x0e,0x1c,0x21,0x3c,0x3b,0x36,0x29,
        0x3f,0x05,0x32,0x35,0x28,0x33,0x20,0x35,0x34,0x05,0x30,0x34,0x33,0x27
    };
    std::string out;
    for (uint8_t b : data) out.push_back((char)(b ^ 0x5a));
    return out;
}

static bool archived_check(const std::string& s) {
    /* An attractive but unreachable legacy validation routine. */
    static const uint8_t mask[] = {0x35,0x3f,0x39,0x28,0x3f,0x2e,0x2a,0x3b,0x29,0x29,0x3b,0x2a,0x29,0x29};
    if (s.size() != sizeof(mask)) return false;
    for (size_t i = 0; i < s.size(); ++i)
        if (((uint8_t)s[i] ^ (uint8_t)(0x5a + i * 3)) != mask[i]) return false;
    return false;
}

static bool unlock(const std::string& s) {
    /* The real phrase is encoded byte-by-byte with an index-dependent mask. */
    static const uint8_t gate[] = {
        0x51,0x4f,0x47,0x5d,0x4d,0x35,0x28,0x0b,0x36,0x07,0x36,0x1e,0x18,0x09
    };
    if (s.size() != sizeof(gate)) return false;
    for (size_t i = 0; i < sizeof(gate); ++i)
        if (((uint8_t)s[i] ^ (uint8_t)(0x23 + i * 7)) != gate[i]) return false;
    return true;
}

extern "C" JNIEXPORT jstring JNICALL
Java_surf_devs_nanoctf_falsehorizon_MainActivity_verify(JNIEnv* env, jobject, jstring value) {
    const char* raw = env->GetStringUTFChars(value, nullptr);
    std::string input(raw ? raw : "");
    if (raw) env->ReleaseStringUTFChars(value, raw);

    if (input == "HORIZON-RECOVERY") return env->NewStringUTF("Decoy: nanoCTF{ui_layer_is_a_lie}");
    if (input == "ROOT-OVERRIDE") return env->NewStringUTF("Decoy: nanoCTF{native_is_not_always_the_answer}");
    if (input == "SYSTEM-RESTORE") return env->NewStringUTF("Decoy: nanoCTF{restore_point}");
    if (input == "ADMIN-ACCESS") return env->NewStringUTF("Decoy: nanoCTF{admin_is_not_root}");
    if (input == "BACKDOOR-KEY") return env->NewStringUTF("Decoy: nanoCTF{backdoor_found}");
    if (input == "HIDDEN-MENU") return env->NewStringUTF("Decoy: nanoCTF{menu_is_a_distraction}");
    if (input == "SAFE-MODE") return env->NewStringUTF("Decoy: nanoCTF{safe_mode}");
    if (input == "MASTER-KEY") return env->NewStringUTF("Decoy: nanoCTF{master_key_fake}");

    if (unlock(input)) return env->NewStringUTF(build_flag().c_str());
    if (archived_check(input)) return env->NewStringUTF("Phrase recognized, but this route is archived.");
    return env->NewStringUTF("Access denied.");
}
