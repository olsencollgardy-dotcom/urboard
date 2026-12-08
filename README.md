# UrBoard

A day planner: tasks, rhythms, goals, habits, notes and voice notes, all in one place. It works on the web, on Android, on Windows and inside Claude, and every copy stays in sync.

**Use it:** https://urboard.netlify.app

**Download:**

- Android: [UrBoard.apk](https://github.com/olsencollgardy-dotcom/urboard/releases/download/android-latest/UrBoard.apk)
- Windows: [UrBoard-Setup.exe](https://github.com/olsencollgardy-dotcom/urboard/releases/download/windows-latest/UrBoard-Setup.exe), or [the portable version](https://github.com/olsencollgardy-dotcom/urboard/releases/download/windows-latest/UrBoard-portable.exe)

You only install the apps once. When they start, they load the newest version from the website.

## How it's built

The whole app is one HTML file, `board.html`, written in plain JavaScript. Everything else is made from it.

| Where | What | How it updates |
|---|---|---|
| Website | `site/`, built by `build.py` | Netlify publishes `site/` from the `live` branch |
| Android | `native/android` (Capacitor) | GitHub Actions builds the APK. At start, the app loads the newest board from the website |
| Windows | `native/windows` (Electron) | GitHub Actions builds the .exe. At start, the app loads the newest board from the website |
| Claude | the board as a Claude artifact, on the owner's account | republished from `board.html` |

- **Your data is never in this repo.** It stays on your device, and if you sign in (Settings → Sync), it syncs through Supabase. Only allowed emails can read it.
- **Only the public Supabase key is in the code.** Row-level security protects the data, and no secret keys belong here.
- **To work on it:** see `CLAUDE.md`. Run the tests with `python3 tests/test_board.py`; they use made-up data.
