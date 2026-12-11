# UrBoard: what the top apps do that we don't, and the plan to catch them
16 December 2026 · baseline v94 (board d8de9d703d5f, pushed as 1b37ef2) · local file, not in git

The scores are my estimates on Astra's scale, not measurements. Where I could, I measured something you can check: the numbers for v94 below come from `tests/out/ui95.py` (phone 390×844, light mode, the tests' made-up board) and from reading `board.html`.

## The gaps

| Metric | v94 | Best app | Gap | Can code alone close it? |
|---|---:|---|---:|---|
| Maturity | 7.7 | Things 9.7 | 2.0 | No. Ceiling about 8.5 (see section 3) |
| Collaboration | 7.8 | Todoist 9.6 | 1.8 | Needs your yes (cloud access rules) |
| Simplicity | 8.6 | Things 9.7 | 1.1 | Yes, but it is a big change |
| Aesthetics | 9.1 | Things 9.8 | 0.7 | Mostly. A big change |
| Voice | 8.8 | Todoist 9.4 | 0.6 | Mostly. An Android shortcut needs a new APK |
| Notes | 9.2 | Gemini Notebook 9.6 | 0.4 | Mostly. PDF import needs a download (your yes) |
| Replanning | 9.2 | Motion 9.6 | 0.4 | Yes |
| Habits | 9.2 | TickTick 9.5 | 0.3 | Yes |
| Calendar | 9.4 | TickTick 9.5 | 0.1 | Yes. Two-way Google sync needs a Google app (your yes) |

---

## 1. Aesthetics (Things 9.8)

**Why Things scores so high**
- Colour means something, every time. One blue for interactive things, yellow only for the Today star, red only for deadlines, grey for everything secondary. Nothing is coloured for decoration.
- One typeface, about four sizes and two weights. A big bold title, regular rows, small grey details.
- Rows have no boxes, borders or shadows. Everything lines up on one left edge, and white space separates groups.
- Controls stay hidden until needed. Adding is one floating + button. A task opens in place, as a card that grows out of its row.
- Every change moves physically: a ticked box fills, waits a moment, and the row slides away. Lists close their gaps smoothly. Nothing jumps.
- One set of icons with the same stroke, and few of them.
- Empty lists show one calm icon and one line.

**UrBoard v94, measured**

| Screen | Controls | Button styles | Font sizes | Font weights |
|---|---:|---:|---:|---:|
| Today | 23 | 19 | 6 | 6 |
| Calendar | 34 | 17 | 7 | 5 |
| Tasks | 55 | 9 | 6 | 4 |
| Habits | 23 | 10 | 6 | 4 |

- On Today, one task sits among grey pills, blue links, a blue button, round icon buttons, a dark night illustration (Focus garden) on a light page, and four separators.
- Blue is used for links, buttons, the "Now" header and the mic. Red is used for "check now" chips, the now line and the Replan button.
- Tasks has a star on every row, and the list header has a filled "Quick plan" button.

**To build (v95 design pass)**
1. A design system written into the CSS as named sizes:
   - Spacing on a 4/8 px grid.
   - Type sizes: 34 title, 20 section, 17 row, 15 detail, 13 small. Weights 400, 600 and 700 only.
   - Three button kinds: filled (one per screen at most), tinted, text. Plus icon buttons.
   - Colour roles: accent, the three ring colours for meaning, red only for late or deleting.
2. Every screen moved onto those parts: Today, Calendar, Tasks, Goals, Habits, Notes, Settings and the sheets.
3. Motion where Things has it:
   - Ticking a task fills the circle, then the row slides away after 0.6 s.
   - When a row leaves or arrives, the rows around it glide into place (FLIP, transform only).
   - A tapped task grows into its card.
4. Rows without stars, borders or chips unless something is due. Details appear on tap or swipe.
5. Empty states: one icon in the board's stroke and one line, on every list.
6. The illustration (Focus garden) follows the light and dark theme, or moves off Today.

**Target, checked by `ui95.py` and screenshots in light and dark at 320, 390 and 1280 px**
- At most 4 button styles on every screen.
- At most 4 font sizes and 3 weights on every screen.
- One filled button per screen at most.
- No contrast below 4.5:1 for text.
- No layout jump when anything re-renders.

Estimated result: 9.5 to 9.6. The last 0.2 to Things comes from many years of tuning by designers. I can get close, but I won't claim I've matched it.

## 2. Simplicity (Things 9.7)

**Why Things scores so high**
- Very few ideas to learn: Inbox, Today, Upcoming, Anytime, Someday, Logbook, projects, areas, tags. Each is one thing.
- One obvious way to do each job. Adding a task is the same everywhere.
- It works with no setup. Its Settings are a handful of pages.
- Today shows tasks and nothing else. No dashboards, no extra tools.

**UrBoard v94**
- Today alone shows 12 separate ideas: Now/Whole day, Replan, energy %, Next move, I have…, Start 2 min, Not feeling it, Lock in, Workspace, One thing, Quick plan, Autopilot, My progress, Focus garden, Plan the day, More for now.
- Planning has 5 entry points that overlap: Plan the day, Quick plan, Autopilot, Plan in parts, Replan.
- Habits, rhythms and goals are three ideas for "doing something regularly".
- The first Settings page has 53 controls.

**To build (v95, together with the design pass)**
1. Subtract first. Nothing gets deleted: everything stays in the command bar and in Settings › Tools.
   - Today = the task, one Start button, one "…" menu (Not feeling it, Workspace, One thing, My progress) and the day prompt.
   - Quick plan, Autopilot and Plan in parts become choices inside one "Plan" sheet. Replan joins them when something was missed.
   - Energy moves into "I have…", one question instead of two.
   - Focus garden moves to My progress.
2. One add flow everywhere: the bar, the + on a phone, voice. Natural-language dates in Polish and English (already there), with the same preview.
3. Settings in at most 7 groups (General, Look, Sync, Reminders, Claude, Tools, About), with search. Power features off by default for a new board.
4. Words: one name per thing (rhythm vs habit). Every label checked in both languages.

**Target**
- Today at most 10 controls (now 23). Calendar at most 18 (now 34).
- The first Settings page at most 12 rows (now 53 controls).
- A new person can add, plan and finish a task in 3 taps with no explanation. That gets a scripted test.

Estimated result: 9.3 to 9.5.

**Why this is the big change.** About 200 of the 1,400 old checks click buttons that would move into menus. Those checks get updated in the same step. Before it starts, v94 is kept (see "Safety").

## 3. Maturity (Things 9.7)

**Why Things scores so high**
- About 15 years of releases. Its sync is known for never losing data. Apps on Mac, iPhone, iPad and Watch, widgets, Siri and Shortcuts, a URL scheme, a full help site, careful accessibility. Millions of users trust it.

**UrBoard v94**
- A few weeks old, one real user, one 1.4 MB file inside wrappers.
- The test suite has 13 known flaky checks, and the full run can crash Chromium from memory after about 865 checks.
- Tests run only on this PC, not on each push.
- The apps aren't signed (that costs money), and there's no tool-based accessibility audit of the app itself.
- On the plus side: there's an error log per device, daily history, undo and export.

**To build (what code can do)**
1. Make the suite reliable:
   - Split it into parts so it never runs out of memory.
   - Fix the 13 flaky checks, so a full run passes on its first try.
   - Run it twice, and both runs must pass.
2. Tests on every push: a GitHub Actions workflow (free for a public repo). *Pushing the workflow needs your yes.*
3. Checks that should never break:
   - Export then import gives back the same data.
   - An old board's data opens in the new version (migration).
   - It works offline, then syncs.
   - Start-up under 0.5 s (1.6 s at 4× slower CPU).
4. An accessibility audit with axe-core across the app, then fixes. *Downloading axe-core needs your yes.*
5. Error log at zero: read the `meta/log-*` rows and fix every repeat.

**Honest ceiling:** about 8.5. The rest is years and users, which code can't speed up. Signed apps would add a little and cost money: Apple's developer account is $99 a year, and Windows signing needs a certificate.

## 4. Collaboration (Todoist 9.6)

**Why Todoist scores so high**
- Shared projects by invite (e-mail or link), assigning, comments with files, @mentions that notify, activity history, roles (admin, member, guest), team workspaces, live sync, and integrations.

**UrBoard v94**
- The whole board is shared with everyone in `board_members`, or nothing is. Owners manage access.
- v93 added assign, comments with @ and activity, but only inside the board. Its own text says nobody is invited or notified.

**To build**
1. Share one list or one goal, not the whole board (row-level security per list).
2. Invite by link: the owner makes a link, and the other person signs in and joins that list only. No e-mail needed, because Supabase's free e-mail reaches only your team, about 2 an hour.
3. Notifications: when someone assigns you or mentions you, it appears in the app (and on Android as a notification).
4. Roles: owner, can edit, can view.

**All of this needs your yes**, because it changes who can read what in the cloud. Without it the ceiling stays about 8.0. With it, about 9.2.

## 5. Voice (Todoist 9.4)

**Why Todoist scores so high**
- You talk freely ("Ramble"). AI turns it into separate tasks with dates, projects, priorities and labels, in many languages. You can correct it by voice ("make that Friday"), and it works from the phone's assistant and the watch.

**UrBoard v94**
- Dictation into Make tasks, split into tasks by fixed rules. Dates in Polish and English. The mic in the add bar.
- No AI structuring, no live preview while you speak, no corrections by voice.

**To build**
1. With AI on: the transcript goes to the model, which returns tasks with date, time, list, length and priority. The rules stay as the fallback, and a test checks they agree on simple cases.
2. A live preview: task chips appear while you speak, and you can tap one to fix it.
3. Corrections by voice: "the second one tomorrow", "delete the last one", "drugie na jutro".
4. Hands-free: it keeps listening until you say "done" or "gotowe".
5. Android: a long-press app shortcut "Add by voice". *That needs a new APK.*

Estimated result: 9.3 to 9.4.

## 6. Notes (Gemini Notebook 9.6)

**Why it scores so high**
- You add sources (PDFs, web pages, documents, recordings). Answers come only from those sources, with clickable citations.
- It makes study guides, summaries, FAQs, flashcards, quizzes and mind maps, and an "audio overview" that reads a summary aloud.

**UrBoard v94**
- Notes, recordings, tags, drafts and a reading view.
- Ask your notes, with citations (new in v94).
- Flashcards exist only as a local draft.

**To build**
1. A study set from chosen notes, which fits School › Study:
   - a summary, key terms, flashcards with spaced review (due cards show in Now), and a quiz that tests you first;
   - with AI on it writes them; without AI it builds cards from headings and bold text.
2. Read aloud: the phone's own voice reads a note or a summary. It's free (`speechSynthesis`).
3. Sources:
   - Text and Markdown files and pasted text work now.
   - PDFs need pdf.js. *Downloading it needs your yes.*
   - Web pages need a small fetch function in Supabase, like `board-ics`. *A cloud change, your yes.*
4. A mind map view of a note's headings.

Estimated result: 9.5, or 9.6 with PDFs and web pages.

## 7. Replanning (Motion 9.6)

**Why Motion scores so high**
- It schedules every task into free time automatically, by deadline, priority, length and working hours. It replans the moment something changes and warns early that a deadline will be missed. It splits big tasks and shows it all on the calendar.

**UrBoard v94**
- Day plan blocks and Plan the day.
- Missed flexible blocks move once, up to 4 hours ahead.
- A Replan sheet, split scheduling, "at risk" on goals, and drag on the timeline.
- Nothing looks past today. No working hours. No warning that a task's deadline won't fit.

**To build**
1. Working hours per weekday (Settings › General).
2. "Plan my week": fits tasks with length and deadline into free time around events and existing blocks. It shows the proposal on the week grid (section 8), and you accept all, accept some, or undo.
3. Deadline warnings: "Essay due Friday: about 3 h left to do, 1 h 30 free before then", with one-tap fixes (move something, split it, push the deadline).
4. Reflow: when you drag a block onto another, or an event lands on it, the later flexible blocks move along. Undo puts them back.

Estimated result: 9.5 to 9.6.

## 8. Calendar (TickTick 9.5)

**Why TickTick scores so high**
- Day, 3-day, week, month, multi-week and agenda views. Tasks and events together.
- Drag tasks from a list into time, drag to move or resize, repeating and multi-day events, two-way Google and Outlook sync, holidays and week numbers.

**UrBoard v94**
- Week strip and month, the day as a list or timeline, drag in the day, tap to add.
- Several linked calendars, read-only, with colours and filters. Events go into Google through its page or through Claude.
- Your own events can't repeat or span days. There's no week time grid, no resize and no tray of unscheduled tasks.

**To build**
1. A week and 3-day time grid (3 days on a phone, 7 on a PC), with drag across days.
2. Resize by dragging an event's bottom edge.
3. A tray of unscheduled tasks: drag one into the grid and it becomes a block at that time.
4. Repeating events (daily, weekly on chosen days, monthly, until a date) and multi-day events.
5. Week numbers, optional.

Two-way Google sync needs Google's own sign-in for an app (a Google Cloud project and its review). *That's a sign-up, so your yes.* Without it: 9.5. With it: 9.6.

## 9. Habits (TickTick 9.5)

**Why TickTick scores so high**
- A habit can have a goal (times, or an amount with a unit, like 8 glasses) and a schedule (daily, X days a week, chosen weekdays, every N days).
- Each habit has its own reminders, sections for morning, afternoon and evening, a check-in log with notes, stats (month calendar, completion rate, totals, streaks), a gallery of ready habits, widgets and an archive.

**UrBoard v94**
- Rhythms count minutes a week. Good and bad habits, the check-in button, and the habit page (month grid, this week and month, best weekday, notes).
- No counts or units, no weekday schedule, no per-habit reminders, no sections, no ready habits, no archive.

**To build**
1. Count goals with units: "8 glasses", "20 pages". The circle fills as you tap +1.
2. Schedules: daily, chosen weekdays, X times a week, every N days.
3. A reminder time per habit, through the same reminders as tasks.
4. Morning, afternoon and evening sections. A habit shows only on its part of the day in Now.
5. A gallery of 12 ready habits, in both languages.
6. A completion rate over 30 and 90 days, and a year map. Still no streaks or missed-day counts (the rule from v58). The rate counts days done, never days missed.
7. Archive.

Estimated result: 9.5 to 9.6.

---

## The order, and why

| Step | What | Metrics | Size | Needs your yes |
|---|---|---|---|---|
| A | Design system + simpler Today, Calendar, Tasks and Settings | Aesthetics, Simplicity | Big | No (local; push when you say) |
| B | Week and 3-day grid, resize, task tray, repeating and multi-day events | Calendar | Big | No |
| C | Working hours, Plan my week, deadline warnings, reflow | Replanning | Medium | No |
| D | Habit counts, schedules, reminders, sections, gallery, rate, archive | Habits | Medium | No |
| E | AI voice structuring, live preview, voice corrections | Voice | Medium | No (APK shortcut later) |
| F | Study sets, read aloud, text sources, mind map | Notes | Medium | PDF and web: yes |
| G | Split and fix the test suite, migration, offline and export tests | Maturity | Medium | CI workflow and axe: yes |
| H | Per-list sharing, invite links, notifications, roles | Collaboration | Big | Yes |

A comes first because every later screen is then built in the new style once, instead of being restyled afterwards. B comes before C because "Plan my week" shows its plan on the week grid.

## Safety for the big changes

- v94 is kept in three places:
  - on GitHub (commit 1b37ef2, which the "Roll back the board" workflow can restore);
  - in `C:\Users\Franek\Documents\UrBoardBackups`;
  - in the installed app's backup folder.
- Each step is one tested candidate copy, frozen before its test run. Each gets screenshots before and after in light and dark, on phone and PC, and you see them.
- If a step makes something worse, that step goes back to the v94 version of it. The rest is kept.
- Nothing is deleted from the app in step A. Features move into menus, and the command bar still finds all of them.
- No install, push, publish, cloud change or download without your yes for that version.

## What would count as winning

Each step ends with:
- the full suite passing (in parts);
- its own new checks;
- the `ui95.py` numbers meeting the targets above;
- the screenshots for you.

After all eight steps, my honest estimate:
- Calendar, Habits, Replanning and Notes reach or pass their references.
- Aesthetics and Voice come within about 0.2.
- Simplicity comes within about 0.3.
- Maturity stays below Things.
- Collaboration depends on your yes for step H.
