# UrBoard v75

Start from the latest main commit. Read CLAUDE.md for project conventions. Use synthetic data for tests. The source checkout contains no live board or chat history.

## Try it

- Now → I have… → select a task group → Plan the next two hours. Compare one, two or three hours. Review suggested blocks before adding them to Today. The optional preparation step creates local checklists and email drafts. No mail is sent.
- Use Break it down → Save steps to task to share the checklist with people and devices on the same synced board. Drafts, working notes and timing history stay local. An unsynced device needs to sync before the checklist appears elsewhere.
- Time estimates can grow after four comparable sessions, using up to 12 recent samples. Turn off or clear learning from the Now screen.
- Android widgets require the native app. Open the app after installing an update. Check real-device refresh after midnight and reminder icons.

## Build and verification

Edit board.html. Run python build.py before packaging. The updater requires a SHA-256 digest for the exact UTF-8 bytes of site/urboard.html. Keep LF line endings. A digest covers integrity only. The compatible APK still uses the existing test signing key and needs a migration before production distribution.

Use Python, Node and Playwright Chromium with synthetic data. Run tests/test_schedule75.py, tests/test_update75.py, tests/quick75.py, tests/test_widgets.py and tests/test_board.py. Test native updates and multi-device conflicts on physical devices before calling them fully verified. Request approval before a new public release.
