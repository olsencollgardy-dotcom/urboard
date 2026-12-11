# UrBoard • improvement plan from v88
15 December 2026 · Windows and Android · Baseline 7d08620

Prioritize starting real work, recovering a missed day and making progress visible. Preserve the two-minute start, personal themes, language choice, manually scheduled times, calendar events and undo. Baseline scores reproduce the earlier judgement out of ten. They are hypotheses, not a usability study. A passing test does not increase a score automatically.

## 1 • Get to the right task
|Metric|v88|Best prior rating|Why the gap exists|Change and acceptance test|
|---|---:|---|---|---|
|Aesthetics|8.3|Things 9.8|Multiple groups of equally prominent buttons compete with the action.|Give secondary actions less visual weight. Check 320 and 390 px, light and dark, no overflow or hidden results.|
|Simplicity|7.6|Things 9.7|The task board asks users to understand categories before finding work.|One filter entry and a compact summary. Preserve active selections and clear in one tap.|
|Organization|8.4|Todoist 9.6|Area and context alone cannot isolate urgent or short actions.|Combine time, deadlines and context. Save a view and reopen it without changing tasks.|
|Ease of starting|9.1|UrBoard 9.1|A running timer alone cannot prove work began.|Preserve one-tap start. Give a clear action for short tasks and easy return to the exact workspace. Verify no background launch.|
|Personalization|9.6|UrBoard 9.6|More persistent controls would erode simplicity.|Make useful choices personal to this board and device. Check account isolation and no forced theme change.|

## 2 • Recover a missed plan
|Metric|v88|Best prior rating|Why the gap exists|Change and acceptance test|
|---|---:|---|---|---|
|Calendar|8.2|TickTick 9.5|A selected day hides the rest of the week's workload.|Show several days and real available slots. Verify blocked times, Google sources, week boundaries and tap-through.|
|Automatic replanning|7.4|Motion 9.6|Today's automatic search ends after four hours or at 22:00. Tomorrow is invisible.|Find alternative slots beyond today with deadlines, meetings and existing plans protected. Require preview for changes of day. Check new conflicts at commit, duplicate prevention and undo.|
|Task automation|7.2|Todoist 9.1|Manually recreating a plan after a disruption repeats decisions.|Generate a batch of safe changes from current state. Test running twice. Leave nothing scheduled over a fixed commitment. Separate cloud rules require actual server tests.|
|AI assistance|8.5|Motion 9.3|Generic suggestions lack evidence of actual capacity.|Give the user an actionable recommendation with the reason and deadline risk. Use local facts before any model request. Never send context automatically.|

## 3 • Capture once and act
|Metric|v88|Best prior rating|Why the gap exists|Change and acceptance test|
|---|---:|---|---|---|
|Voice capture|7.7|Todoist 9.4|Multi-intent dictation often leaves a transcript to sort.|Review multiple tasks from one transcript. Edit or remove each, preserve uncertain text, reject repeats. Test Polish and English separately from microphone quality.|
|Notes and research|8.6|Motion 9.0|A note can become a separate backlog.|Reuse the same review from a note. Keep the original with its source. Verify no silent truncation or stray task.|
|Collaboration|4.0|Todoist 9.6|Personal notes are unsuitable to send as-is and there is no verified team permissions model.|Start with a minimal editable handoff that the user previews and copies. Test exclusion of private details. Shared roles, assignments and revocation require server authorization tests before inviting real people.|
|Innovation|9.0|Motion 9.3|A suggestion without action adds friction.|Connect the capture, task and recovery workflows. Check an end-to-end example from a rough idea to a concrete next step.|

## 4 • Measure what helped
|Metric|v88|Best prior rating|Why the gap exists|Change and acceptance test|
|---|---:|---|---|---|
|Habit building|8.1|TickTick 9.5|A streak hides when a routine repeatedly fails.|Compare recent eligible days and offer a smaller action after missed days. Do not mark anything complete automatically.|
|Focus tools|9.0|TickTick 9.3|Time spent is a weak proxy for useful work.|Separate completed work, sessions and carryovers. Verify empty and incomplete history never fabricates productivity.|
|Product maturity|6.5|Things 9.7|Automated previews cannot establish sync reliability, battery use or native behavior.|Run browser regressions, Polish, keyboard, small-screen, stale-data and undo checks. Keep v88 rollback. Physical Android, notification delivery, accessibility, offline sync conflicts and PC-off operation remain separate gates.|

## How to decide if it helped
Over ten comparable days, alternate the old and new flow. Choose three meaningful tasks each morning. Record time to first real edit, completion rate, overdue work recovered within a day and minutes spent planning. Do not count opening the timer as an edit. Prefer the simpler flow if results tie. Check costs before any cloud work. Keep live data out of tests.

## Benchmarks
[Things • Today and Upcoming](https://culturedcode.com/things/support/articles/4001304/) · [Structured • platform limits](https://help.structured.app/en/articles/324674) · [TickTick • calendar, habits and focus](https://ticktick.com/features) · [Todoist • voice](https://www.todoist.com/help/todoist/todoist-and-ai/dictate-to-add-tasks-with-ramble-P1Raq7vVF) · [Todoist • automation templates](https://www.todoist.com/help/automations/get-started/use-an-idea-to-set-up-an-automation-0WfEL09U7) · [Motion • scheduling](https://www.usemotion.com/features/ai-calendar)

## First implementation pass

[Interactive comparison and four previews](tests/out/review-v89.html)

- **Aesthetics** Shorter controls and more room for task titles on narrow screens. Secondary views still need a separate design pass.
- **Simplicity** Filters open on demand. One tap clears the selection. Six main tabs remain.
- **Organization** Combine deadline, time, group and area. One saved view per account on this device. More saved views and project-level filters remain open.
- **Ease of starting** Start directly in task details. A linked workspace is launched only on deliberate start if previously configured for focus. Physical file launches need retesting.
- **Personalization** Saved view preferences are scoped locally. Existing themes are preserved.
- **Calendar** Compare seven days of events and timed blocks, then open a date. Drag-to-reschedule and full multi-week planning are still missing.
- **Automatic replanning** Find later days for missed flexible blocks and confirm in a batch. No automatic changes across dates. Same-day automation still requires the app to be open.
- **Task automation** Checks capacity and deadlines, rejects a changed proposal and offers guarded undo. Cross-service automation and atomic multi-device changes remain open.
- **AI assistance** The local assistant explains time before the next meeting and deadline pressure. No new cloud model or broader access to your data.
- **Voice capture** Dictate within Quick Plan and edit each line in review. Simulated speech passed. Real microphone accuracy is unknown.
- **Notes and research** New tasks can link back to the original note. Research citations and source quality still need deeper support.
- **Collaboration** Preview and copy a task brief with title and deadline. Check the title for sensitive information yourself. No messages are sent. Team accounts and live roles remain open.
- **Innovation** The linked capture, start and recovery path exists. Real usefulness depends on whether you use it.
- **Habit building** Compare checked routine blocks across two weeks. Two recent unchecked blocks can prompt a short practice.
- **Focus tools** Practice does not mark the scheduled routine done. Confirming that a session produced useful work needs real feedback.
- **Product maturity** Tested on simulated devices. Physical Android, real sync failures, battery, long-term use, accessibility and full historical regression remain unverified.

### What remains to test before a broader rollout
- Confirm event visibility outside the imported Google range. Future planning currently uses events available on the board, includes all calendars and treats all-day events as busy. Suggestions use 09:00–17:00 local time with a five-minute buffer and the board's daily hours. Fixed, linked, partial and in-progress blocks are excluded.
- Recheck a real sync conflict from two devices. The preview checks locally observed conflicts. A batch uses separate existing document writes and is not an atomic server transaction. Undo is for the latest move on that day and device. Avoid treating this as unattended cloud scheduling.
- Test direct dictation with real microphones, permissions and interruptions on Android and Windows. The recognition stub verifies transcript processing only. Workspaces must be configured locally.
- Run the full historical suite in addition to the v89 test file. Keep live tasks and old private requests out of fixtures. Unverified next steps include background sync, phone notifications, screen reader navigation and real usage over multiple days.

Local installation and public feed remain v88. The developer source is v89. Do not overwrite it with origin/main when continuing from another account.
