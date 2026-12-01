package com.nanoctf.flagfallout;

final class DecoyArchive {
    private static final String[] EXPORTS = {
        "nanoCTF{strings_are_not_always_truth}",
        "nanoCTF{the_backup_was_a_red_herring}",
        "nanoCTF{debug_builds_tell_stories}",
        "nanoCTF{look_beyond_the_manifest}",
        "nanoCTF{not_every_key_opens_the_vault}",
        "nanoCTF{static_analysis_is_a_start}",
        "nanoCTF{false_positives_live_here}",
        "nanoCTF{eight_records_one_lie}",
        "nanoCTF{one_true_flag_eight_false_trails}"
    };

    private DecoyArchive() {}

    static int recordCount() {
        return EXPORTS.length;
    }

    static String preview(int index) {
        return EXPORTS[Math.floorMod(index, EXPORTS.length)];
    }
}
