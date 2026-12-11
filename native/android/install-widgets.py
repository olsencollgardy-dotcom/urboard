"""Install the UrBoard widget components into the generated Capacitor project."""
from pathlib import Path
import shutil

main = Path("android/app/src/main")
java = main / "java/app/urboard"
java.mkdir(parents=True, exist_ok=True)
for path in Path("widgets").glob("*.java"):
    shutil.copyfile(path, java / path.name)
xml = main / "res/xml"
xml.mkdir(exist_ok=True)
manifest = main / "AndroidManifest.xml"
source = manifest.read_text()
components = ['<activity android:name=".WidgetTap" android:exported="false" android:theme="@android:style/Theme.NoDisplay" />']
for name, width, height in [("Today", 220, 150), ("Habits", 220, 150),
                            ("QuickAdd", 180, 90), ("Focus", 180, 110)]:
    key = "widget_" + name.lower()
    (xml / (key + ".xml")).write_text(f"""<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="{width}dp" android:minHeight="{height}dp"
    android:minResizeWidth="150dp" android:minResizeHeight="{min(height, 110)}dp"
    android:initialLayout="@layout/widget_board"
    android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen"
    android:updatePeriodMillis="1800000" />
""")
    components.append(f"""<receiver android:name=".BoardWidget${name}" android:exported="false" android:label="@string/{key}">
            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/{key}" />
        </receiver>""")
# Re-running the installer also repairs a partially generated manifest.
missing = [entry for entry in components if entry.split(' android:exported')[0] not in source]
if missing:
    assert source.count("</application>") == 1
    manifest.write_text(source.replace("</application>", "\n        ".join(missing) + "\n    </application>"))
