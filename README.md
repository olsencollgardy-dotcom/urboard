# UrBoard

Frank's day planner. One HTML file (`board.html`) is the whole app; everything else is built from it.

| Where | What | How it updates |
|---|---|---|
| Claude | the board as a Claude artifact (all features) | republished from `board.html` by Claude |
| Website | https://urboard.netlify.app (`site/`) | Netlify publishes `site/` only for commits whose message contains `[site]` (each publish = 15 of 300 monthly credits) |
| Android | `UrBoard.apk` on the **android-latest** release | GitHub Actions builds it on every push |
| Windows | `UrBoard-Setup.exe` / `UrBoard-portable.exe` on the **windows-latest** release | GitHub Actions builds it on every push |

- After changing `board.html` or `landing.html`, run `python3 build.py` and commit `site/` too.
- Data is not in this repo: it lives in the board's own database (Claude) and Supabase (`frank-board`); the apps sign in by email (Settings → Sync).
- Only the public Supabase key is in the code. Never put secret keys here.
- `native/android/debug.keystore` signs every APK the same way, so updates install over the old app.
