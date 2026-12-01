package com.nanoctf.obscuranotes;

final class Vault {
    private Vault() {}

    static String open() {
        final byte[] payload = {
            52, 0, 6, 0, 53, 41, -62, -16, -32, -95, -1, -50,
            -35, -22, -46, -84, -66, -114, -71, -128, -107, -120,
            -105, -114, 112, 96, 100, 110, 65, 71, 67, 70, 84, 37,
            41, 61, 47, 32
        };
        final StringBuilder out = new StringBuilder(payload.length);
        for (int i = 0; i < payload.length; i++) {
            int mask = (0x5A + (i * 7)) & 0xFF;
            out.append((char) ((payload[i] & 0xFF) ^ mask));
        }
        return out.toString();
    }
}
