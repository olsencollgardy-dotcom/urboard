# UrBoard v82

## v82 · Your assistant

Tap the companion to ask a question or dictate one. Review the text and press Ask to submit it. On Windows, use Windows + H if the microphone button cannot start speech recognition. The assistant can also help you choose a priority, break it into steps, or make a time-boxed plan. Drafts are prepared on the device when a task is available. You can save the result to Notes.

On a synced board with a configured cloud routine, sending a question or choosing Send to Claude uses the owner's existing allowance. Replies appear in the bubble. Follow-ups include short context from the same conversation. New chat starts over. Retrying targets the existing pending message. Incoming text never runs commands. The app does not send emails. Keep the app open until your message is accepted. Your PC can be off when asking from the Android app.

Run tests/quick82.py with Python, Playwright and Chromium and tests/test_engine82.js with Node. The Android speech and relay checks use mocks.

## v81 · Your next step

In the mobile and desktop apps, Now shows one recommended task when eligible. Keep the existing detailed view with Full day. Choose One thing to switch back. A scheduled block, pinned priority, due date, available time and energy guide the suggestion. Use More for planning tools and the progress diary. With the optional diary on, help can learn from steps followed by edits or completion. Clearing the diary clears those preferences.

In Autopilot open Keep my day on track. Choose whether to prepare the next draft locally, move a missed flexible block once, or request a cloud review. Only open flexible slots created by this release of Autopilot can move. Rescheduling respects meetings, stays within four hours and ends by 22:00. Review or undo the last change from the same panel. Automation runs while the app is open.

Cloud review is separate and off by default. It requires a synced board with a configured API routine. Enabling it allows one automatic draft request per day on this device using your plan. Review the reply before using it. Use a fresh conversation or draft for new questions.

Run tests/quick81.py with Python, Playwright and Chromium and tests/test_engine81.js with Node.

## v80 · One thing at a time

In Now choose One thing to hide later sections. Full day restores them. Inside a draft, opt into a timed reminder on return. A break pauses that timer. The optional local diary can suggest a small start after repeated sessions without an edit or finish. Time away never identifies which other app was used.

In Autopilot choose an area and Prepare drafts from tasks. Run once or turn on automatic preparation on this device while UrBoard is open. Tasks with enough material can yield shopping checklists, draft emails, study cards, extracts from writing notes or a brief from lines marked Source or Źródło. Existing drafts and older mail drafts are skipped. Remove untouched output in the same panel. Nothing is sent and no tasks are marked done.

Improve with Claude supports a local review copy of a matching synced reply. Cloud replies require a working routine and board connection. The Android share sheet also lets you choose an app to receive a draft and paste a reply for review. Review before sharing. Neither workflow requires a PC. No API key is bundled.

Run tests/quick80.py with Python, Playwright and Chromium and tests/test_engine80.js with Node. Device testing is still needed for the native share sheet.

## v79 · Return to the next step

Work here and the task email editor share a version-checked local draft. If older versions disagree, compare them before continuing. Opening Gmail still requires review. Autopilot protects a useful priority slice. Review missed appointments individually. Quick plan recognizes more conversational English and Polish commands.

In Habits choose a routine and add the return shortcut. In Now tap I got distracted. The Android Habits widget also offers it. Choose a break or continue the current task. My progress offers an optional four-week diary. Its first and second fortnights measure use of this release on this device. Completing a timer alone earns no recovery. Clear the diary to remove its records and preferences.

Run tests/quick79.py with Python, Playwright and Chromium. Run tests/test_engine79.js with Node. The Android smoke test in tests/test_widgets.py uses a simulated native bridge.

Start from the latest main commit. Read CLAUDE.md for project conventions. Use synthetic data for tests. The source checkout contains no live board or chat history.

## Autopilot

- Now → Autopilot previews up to three tasks in the next three hours, respecting fixed blocks and calendar events. Choose a group. The optional switch runs once per day on this device when the app is open. If nothing fits it can try again while open. Leave it off on the second device. Review your last plan under Autopilot. Undo is unavailable after relevant edits.
- Turn notes into work separates tasks, decisions and open questions using local rules. Try one action per line, starting with TODO or an unchecked box. Preview the summary, then save. Up to eight new actions can be added. Times are approximate. Verify dates in text. This saves to the board. Task drafts stay on this device.
- On a signed-in Android app, Work here → Improve with Claude → Check cloud connection checks the board-wake setup. It does not start a job. Ask Claude in the cloud explicitly shares the request in your synced chat and uses the existing cloud routine, which may process other waiting chat and calendar requests too. The request starts after sync confirms it. Keep the app open until accepted. After acceptance the PC and app can be off. Look for answers on Now or in the task on this phone. Acceptance is not a guarantee of a reply. Unavailable service, usage limits and late answers have separate states. Check the synced chat before retrying. You can also paste a reply for review. Newer edits are protected.
- Local tests use fictional tasks, mocked sync and no real triggers. Run node tests/test_automation78.js, python tests/quick78.py and python tests/phone78.py from repository root with Playwright and Chromium.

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
