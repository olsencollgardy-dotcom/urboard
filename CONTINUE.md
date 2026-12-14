# UrBoard v73

Start from the latest main branch. Read CLAUDE.md for project conventions. Use synthetic data for tests. A checkout contains the app source only. Personal boards, chat transcripts and sign-in credentials stay private.

- Android adds Today, Habits, Focus and Quick Add home screen widgets. Install the latest UrBoard.apk over your existing app, open it once, then add a widget from the launcher.
- Settings → Reminders offers shorter titles and four small icon choices on Android. Settings → Look keeps a separate Clean theme. Corner video has a visible minimize control.
- On a real Android phone verify cold start, widget refresh after completing a habit, midnight rollover, icon rendering and short Polish reminders. Check that the signed update keeps existing data.
- For development edit board.html, run python tests/test_widgets.py and python tests/quick73.py with Playwright, Chromium and Node available. Run python build.py before packaging. Request permission before publishing any further version.
- When switching accounts, share this file and the latest commit link. Save unfinished work in a reviewed branch or patch first. Update this note with the next step after testing.

