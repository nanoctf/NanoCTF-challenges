package com.nanoctf.flagfallout;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Typeface;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setBackgroundColor(0xFF0B0B0F);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(28, 48, 28, 28);
        root.setGravity(Gravity.CENTER_VERTICAL);

        TextView eyebrow = new TextView(this);
        eyebrow.setText("NANOCTF  /  ANDROID REVERSE ENGINEERING");
        eyebrow.setTextColor(0xFF8C9AFF);
        eyebrow.setTextSize(11);
        root.addView(eyebrow);

        TextView title = new TextView(this);
        title.setText("Flag Fallout");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(30);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        title.setPadding(0, 12, 0, 8);
        root.addView(title);

        TextView brief = new TextView(this);
        brief.setText("An archived package contains nine flag records. Eight are decoys. Find the genuine flag and submit it on the NanoCTF challenge page. The package does not verify flags or track attempts.");
        brief.setTextColor(0xFFB8B8C5);
        brief.setTextSize(15);
        brief.setPadding(0, 0, 0, 22);
        root.addView(brief);

        TextView records = new TextView(this);
        records.setText("ARCHIVED FLAG RECORDS  /  " + DecoyArchive.recordCount());
        records.setTextColor(0xFF8C9AFF);
        records.setTextSize(13);
        root.addView(records);

        TextView footer = new TextView(this);
        footer.setText("INSPECT THE APK  •  SUBMIT THROUGH CTFD");
        footer.setTextColor(0xFF777785);
        footer.setTextSize(10);
        footer.setPadding(0, 34, 0, 0);
        root.addView(footer);

        setContentView(root);
    }
}
