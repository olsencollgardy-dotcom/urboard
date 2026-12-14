package app.urboard;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import java.util.concurrent.ConcurrentLinkedQueue;

// Only immutable widget PendingIntents can reach this private activity.
// Never accept completion commands from the exported launcher activity.
public class WidgetTap extends Activity {
    static final ConcurrentLinkedQueue<Intent> pending = new ConcurrentLinkedQueue<>();

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (state == null) pending.add(getIntent());
        startActivity(new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP));
        finish();
    }
}
