package app.urboard;

import android.content.Intent;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "BoardWidgets")
public class BoardWidgets extends Plugin {
    @PluginMethod public void shareDraft(PluginCall call) {
        String text = call.getString("text");
        if (text == null || text.trim().isEmpty() || text.length() > 6000) {
            call.reject("Invalid draft");
            return;
        }
        getActivity().runOnUiThread(() -> {
            try {
                Intent share = new Intent(Intent.ACTION_SEND)
                    .setType("text/plain").putExtra(Intent.EXTRA_TEXT, text);
                getActivity().startActivity(Intent.createChooser(share, null));
                call.resolve();
            } catch (RuntimeException e) {
                call.reject("Share unavailable");
            }
        });
    }

    @Override protected void handleOnResume() {
        if (!WidgetTap.pending.isEmpty()) notifyListeners("tap", new JSObject());
    }

    @PluginMethod public void actions(PluginCall call) {
        JSArray actions = new JSArray();
        Intent intent;
        while ((intent = WidgetTap.pending.poll()) != null) {
            JSObject action = new JSObject();
            action.put("type", intent.getAction());
            action.put("id", intent.getStringExtra("id"));
            action.put("day", intent.getStringExtra("day"));
            actions.put(action);
        }
        JSObject result = new JSObject();
        result.put("actions", actions);
        call.resolve(result);
    }

    @PluginMethod public void update(PluginCall call) {
        BoardWidget.publish(getContext(), call.getData());
        call.resolve();
    }
}
