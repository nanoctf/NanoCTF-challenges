package surf.devs.nanoctf.falsehorizon;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Typeface;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    static { System.loadLibrary("horizon"); }
    private native String verify(String input);

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(32, 64, 32, 32);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        TextView title = new TextView(this);
        title.setText("FALSE HORIZON // recovery console");
        title.setTextSize(20);
        title.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        root.addView(title);
        EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setHint("Recovery phrase");
        root.addView(input);
        Button button = new Button(this);
        button.setText("VERIFY");
        root.addView(button);
        TextView result = new TextView(this);
        result.setText("Offline verification enabled.");
        root.addView(result);
        button.setOnClickListener(v -> result.setText(verify(input.getText().toString())));
        setContentView(root);
    }
}
