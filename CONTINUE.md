# UrBoard v77

Start from the latest main commit. Read CLAUDE.md for project conventions. Use synthetic data for tests. The source checkout contains no live board or chat history.

## Work inside a task

- Choose Work here on Now or expand an item under Tasks. For example, try “Buy oats, apples and tea”. Tick items, resume work, finish the whole task or undo. Focus can reopen the same draft. A saved draft stays local. Save to Notes adds its text to the board.
- On a study or research task choose a saved note as source material. For study you can quiz yourself directly. Research uses supplied evidence. Verify conclusions and sources.
- Improve with Claude is an explicit action. On Windows the updated app can invoke Claude Code from its standard local executable with desktop permission and a first-party Pro login. It uses plan allowance. There is no API fallback for this feature. Review the title and draft before sending to Claude. The adapter returns proposed text only. Application and undo are separate user decisions.
- The mobile fallback shares the request as a synced chat when signed in. Board members can see it. Receiving replies requires a configured responder. Leaving the view does not cancel a request. Gmail opens a draft only.
- Suggested session length considers open time, energy, due dates, saved work and prior sessions. The learning switch and reset govern history. Drafts have their own clear action.
- Run tests/quick77.py and node tests/test_draft77.js with mocks before publishing. Exercise the desktop adapter with synthetic content only. Physical phone and microphone validation remain separate.

## Quick plan and progress

- In Now choose Quick plan, or use Make tasks in Notes. Separate actions with a new line, a semicolon, “next task” or “następne zadanie”. Review up to eight actions before adding them. Edit the text to adjust durations and relative dates. Today's time suggestions use the next two hours. Tasks for later stay in the queue.
- Automation can prepare new checklists and unsent drafts on this device. Enable ongoing preparation under Quick plan → Automation. It runs while the app is open. The app does not send mail.
- My progress compares two consecutive periods of seven complete days, ending yesterday. A separate count includes today. Totals reflect current saved history and change if you reopen or remove an item. Practice and shopping items are excluded. Completing part of a task adds a block, while the task itself stays open.
- In Notes try a term and its definition on one line, then choose Test yourself. Missed answers return tomorrow. Successful reviews move out to two, four and seven days. The intervals are a simple default. Review history stays on this device.
- Voice availability depends on the platform and permissions. If needed, use keyboard dictation. Test a real microphone in addition to the synthetic callbacks in tests/quick76.py.

## Try it

- Now → I have… → select a task group → Plan the next two hours. Compare one, two or three hours. Review suggested blocks before adding them to Today. The optional preparation step creates local checklists and email drafts. No mail is sent.
- Use Break it down → Save steps to task to share the checklist with people and devices on the same synced board. Drafts, working notes and timing history stay local. An unsynced device needs to sync before the checklist appears elsewhere.
- Time estimates can grow after four comparable sessions, using up to 12 recent samples. Turn off or clear learning from the Now screen.
- Android widgets require the native app. Open the app after installing an update. Check real-device refresh after midnight and reminder icons.

## Build and verification

Edit board.html. Run python build.py before packaging. The updater requires a SHA-256 digest for the exact UTF-8 bytes of site/urboard.html. Keep LF line endings. A digest covers integrity only. The compatible APK still uses the existing test signing key and needs a migration before production distribution.

Use Python, Node and Playwright Chromium with synthetic data. Run tests/test_schedule75.py, tests/test_update75.py, tests/quick75.py, tests/quick76.py, tests/test_widgets.py and tests/test_board.py. Test native updates and multi-device conflicts on physical devices before calling them fully verified. Request approval before a new public release.
