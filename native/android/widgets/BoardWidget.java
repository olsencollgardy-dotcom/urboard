package app.urboard;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public abstract class BoardWidget extends AppWidgetProvider {
    public static class Today extends BoardWidget {}
    public static class Habits extends BoardWidget {}
    public static class QuickAdd extends BoardWidget {}
    public static class Focus extends BoardWidget {}

    private static final String STORE = "widget_snapshot";

    static void publish(Context context, JSONObject data) {
        context.getSharedPreferences(STORE, 0).edit().putString("board", data.toString()).apply();
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        for (BoardWidget provider : new BoardWidget[]{new Today(), new Habits(), new QuickAdd(), new Focus()}) {
            int[] ids = manager.getAppWidgetIds(new ComponentName(context, provider.getClass()));
            for (int id : ids) provider.draw(context, manager, id, data);
        }
    }

    @Override public void onUpdate(Context context, AppWidgetManager manager, int[] ids) {
        JSONObject data;
        try {
            data = new JSONObject(context.getSharedPreferences(STORE, 0).getString("board", "{}"));
        } catch (JSONException invalid) {
            data = new JSONObject();
        }
        for (int id : ids) draw(context, manager, id, data);
    }

    @Override public void onAppWidgetOptionsChanged(Context context, AppWidgetManager manager, int id, Bundle options) {
        onUpdate(context, manager, new int[]{id});
    }

    private static PendingIntent tap(Context context, String type, String id, String day) {
        Uri key = new Uri.Builder().scheme("urboard").authority("widget").appendPath(type)
            .appendPath(day).appendPath(id).build();
        Intent intent = new Intent(context, WidgetTap.class).setAction(type).setData(key)
            .putExtra("id", id).putExtra("day", day);
        return PendingIntent.getActivity(context, 0, intent, PendingIntent.FLAG_IMMUTABLE);
    }

    private static Bitmap ring(int accent, double progress) {
        Bitmap image = Bitmap.createBitmap(72, 72, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(image);
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(8);
        paint.setStrokeCap(Paint.Cap.ROUND);
        paint.setColor(accent);
        paint.setAlpha(55);
        canvas.drawCircle(36, 36, 30, paint);
        paint.setAlpha(255);
        canvas.drawArc(6, 6, 66, 66, -90, (float)Math.min(1, progress) * 360, false, paint);
        if (progress >= 1) {
            canvas.drawLine(23, 36, 32, 45, paint);
            canvas.drawLine(32, 45, 50, 26, paint);
        }
        return image;
    }

    private static void row(Context c, RemoteViews board, String text, int color, PendingIntent action) {
        board.addView(R.id.widget_rows, makeRow(c, text, color, action));
    }

    private static RemoteViews makeRow(Context c, String text, int color, PendingIntent action) {
        RemoteViews item = new RemoteViews(c.getPackageName(), R.layout.widget_row);
        item.setTextViewText(R.id.widget_text, text);
        item.setTextColor(R.id.widget_text, color);
        item.setOnClickPendingIntent(R.id.widget_row, action);
        return item;
    }

    private void draw(Context c, AppWidgetManager manager, int id, JSONObject data) {
        RemoteViews board = new RemoteViews(c.getPackageName(), R.layout.widget_board);
        int ink = data.optInt("ink", Color.BLACK);
        int accent = data.optInt("accent", 0xff2354bf);
        board.setInt(R.id.widget_back, "setColorFilter", data.optInt("card", Color.WHITE));
        board.setTextColor(R.id.widget_title, accent);
        board.removeAllViews(R.id.widget_rows);
        board.setViewVisibility(R.id.widget_timer, View.GONE);
        String day = data.optString("day");
        String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
        String type = this instanceof Habits ? "habits" : this instanceof QuickAdd ? "task"
            : this instanceof Focus ? "focus" : "today";
        int label = this instanceof Habits ? R.string.widget_habits : this instanceof QuickAdd ? R.string.widget_quickadd
            : this instanceof Focus ? R.string.widget_focus : R.string.widget_today;
        board.setTextViewText(R.id.widget_title, c.getString(label));
        PendingIntent open = tap(c, type, "", "");
        board.setOnClickPendingIntent(R.id.widget_root, open);
        Bundle size = manager.getAppWidgetOptions(id);
        int height = size.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 150);
        int capacity = Math.max(1, Math.min(7, (height - 40) / (this instanceof Habits ? 40 : 30)));
        if (this instanceof QuickAdd) {
            board.setViewVisibility(R.id.widget_rows, View.GONE);
            board.setViewVisibility(R.id.widget_quick, View.VISIBLE);
            board.setTextViewText(R.id.widget_task, "＋ " + c.getString(R.string.widget_task));
            board.setTextViewText(R.id.widget_idea, "＋ " + c.getString(R.string.widget_idea));
            board.setTextColor(R.id.widget_task, ink);
            board.setTextColor(R.id.widget_idea, ink);
            board.setOnClickPendingIntent(R.id.widget_task, open);
            board.setOnClickPendingIntent(R.id.widget_idea, tap(c, "idea", "", ""));
        } else if (!today.equals(day)) {
            row(c, board, c.getString(R.string.widget_open), ink, open);
        } else if (this instanceof Focus) {
            JSONObject focus = data.optJSONObject("focus");
            if (focus == null) {
                row(c, board, c.getString(R.string.widget_empty), ink, open);
            } else if (focus.has("start")) {
                if (capacity > 1 && !data.optString("resume79").isEmpty())
                    row(c, board, data.optString("resume79"), accent, tap(c, "resume79", focus.optString("start"), day));
                row(c, board, "▶ " + c.getString(R.string.widget_start) + " · " + focus.optString("name"),
                    ink, tap(c, "start", focus.optString("start"), day));
            } else {
                row(c, board, focus.optString("name"), ink, open);
                board.setViewVisibility(R.id.widget_timer, View.VISIBLE);
                board.setTextColor(R.id.widget_timer, ink);
                long remaining = focus.optLong("remaining");
                boolean running = focus.has("end");
                if (running) remaining = focus.optLong("end") - System.currentTimeMillis();
                boolean countdown = Build.VERSION.SDK_INT >= 24;
                if (countdown) board.setChronometerCountDown(R.id.widget_timer, true);
                long offset = countdown ? remaining : remaining - focus.optLong("duration");
                String format = running ? null : c.getString(R.string.widget_paused) + " · %s";
                board.setChronometer(R.id.widget_timer, SystemClock.elapsedRealtime() + offset, format, running);
            }
        } else if (this instanceof Habits) {
            String shortcut = data.optString("return79");
            if (!shortcut.isEmpty()) {
                row(c, board, shortcut, accent, tap(c, "return79", "", day));
                capacity--;
            }
            JSONArray habits = data.optJSONArray("habits");
            if (habits == null || habits.length() == 0) {
                if (shortcut.isEmpty()) row(c, board, c.getString(R.string.widget_open), ink, open);
            }
            else for (int i = 0; i < Math.min(capacity, habits.length()); i++) {
                JSONObject habit = habits.optJSONObject(i);
                if (habit == null) continue;
                double progress = habit.optDouble("progress", 0);
                PendingIntent action = progress >= 1 ? open : tap(c, "complete", habit.optString("id"), day);
                RemoteViews item = makeRow(c, habit.optString("name"), ink, action);
                item.setViewVisibility(R.id.widget_ring, View.VISIBLE);
                item.setImageViewBitmap(R.id.widget_ring, ring(accent, progress));
                item.setContentDescription(R.id.widget_ring, Math.round(progress * 100) + "%");
                board.addView(R.id.widget_rows, item);
            }
        } else {
            JSONArray tasks = data.optJSONArray("tasks");
            JSONArray events = data.optJSONArray("events");
            int count = 0;
            if (events != null) for (int i = 0; i < events.length(); i++) {
                JSONObject event = events.optJSONObject(i);
                if (event == null || event.optLong("until") < System.currentTimeMillis()) continue;
                row(c, board, event.optString("text"), accent, tap(c, "calendar", event.optString("date"), day));
                count++;
                break;
            }
            if (tasks != null) for (int i = 0; i < tasks.length() && count < capacity; i++, count++)
                row(c, board, "•  " + tasks.optString(i), ink, open);
            if (count == 0) row(c, board, c.getString(R.string.widget_empty), ink, open);
        }
        manager.updateAppWidget(id, board);
    }
}
