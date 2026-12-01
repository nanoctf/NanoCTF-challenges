package com.nanoctf.obscuranotes;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Typeface;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

public class MainActivity extends Activity {
    private static final String ARCHIVE_ID = "NX-04-771";
    private static final String[] DECOY_LABELS = {
        "local cache", "archive mirror", "legacy verifier", "nightly export"
    };

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setBackgroundColor(0xFF0B0B0F);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(28, 64, 28, 28);
        root.setGravity(Gravity.CENTER_VERTICAL);

        TextView eyebrow = new TextView(this);
        eyebrow.setText("NANOCTF  /  MOBILE FORENSICS");
        eyebrow.setTextColor(0xFF8C9AFF);
        eyebrow.setTextSize(12);
        root.addView(eyebrow);

        TextView title = new TextView(this);
        title.setText("Obscura Notes");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(30);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        title.setPadding(0, 12, 0, 8);
        root.addView(title);

        TextView description = new TextView(this);
        description.setText("An archived field notebook is locked. The original operator left a local recovery phrase, but the documentation was lost.");
        description.setTextColor(0xFFB8B8C5);
        description.setTextSize(15);
        description.setPadding(0, 0, 0, 22);
        root.addView(description);

        TextView archive = new TextView(this);
        archive.setText("ARCHIVE  " + ARCHIVE_ID);
        archive.setTextColor(0xFF777785);
        archive.setTextSize(12);
        root.addView(archive);

        EditText phrase = new EditText(this);
        phrase.setSingleLine(true);
        phrase.setHint("Recovery phrase");
        phrase.setHintTextColor(0xFF777785);
        phrase.setTextColor(0xFFFFFFFF);
        phrase.setPadding(14, 10, 14, 10);
        phrase.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xFF5267C9));
        root.addView(phrase);

        Button unlock = new Button(this);
        unlock.setText("Unlock archive");
        root.addView(unlock);

        TextView result = new TextView(this);
        result.setTextColor(0xFF8FE0B0);
        result.setTextSize(14);
        result.setPadding(0, 20, 0, 0);
        root.addView(result);

        TextView footer = new TextView(this);
        footer.setText("OFFLINE ARCHIVE  •  BUILD 1.0.4");
        footer.setTextColor(0xFF555561);
        footer.setTextSize(10);
        footer.setPadding(0, 40, 0, 0);
        root.addView(footer);

        unlock.setOnClickListener(v -> {
            String candidate = phrase.getText().toString();
            if (matches(candidate)) {
                result.setText("Archive unlocked.\n\n" + Vault.open());
                result.setTextColor(0xFF8FE0B0);
            } else {
                result.setText("Recovery phrase rejected.");
                result.setTextColor(0xFFFF7777);
            }
        });

        setContentView(root);
    }

    private boolean matches(String value) {
        try {
            byte[] expected = hex("d3affa28e603d83c4f569541bb16750c828ca047f985d8cc354a2294ebadd232");
            byte[] actual = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            return MessageDigest.isEqual(expected, actual);
        } catch (Exception ignored) {
            return false;
        }
    }

    private static byte[] hex(String value) {
        byte[] out = new byte[value.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = (byte) Integer.parseInt(value.substring(i * 2, i * 2 + 2), 16);
        }
        return out;
    }

    @SuppressWarnings("unused")
    private String legacyDiagnostic(int index) {
        return DECOY_LABELS[Math.floorMod(index, DECOY_LABELS.length)] + ":" + (index * 17 + 9);
    }
}
