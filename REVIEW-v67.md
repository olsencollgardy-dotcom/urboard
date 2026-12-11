# UrBoard review · Windows 1797191444
13 December 2026 · Source and synthetic test evidence. No private task history used.

## Verdict
8.8/10 as a planner. Unproven as a way to overcome avoidance. A score above 9 should depend on more actual starts and less planning overhead. No new in-app feature installed during this review.

| Area | Judgment /10 | Reason |
|---|---:|---|
| Organization | 9 | Energy, free time, protected priorities, calendar and review support many real situations. |
| Visual and interaction design | 9 | Calm primary action, seasonal detail, verified pointer tracking. No fresh physical phone test. |
| Workspace and resuming | 9 | Explicit project and reference opening, opt-out, saved steps and a seven-day return path. Synthetic launch checks only in this review. |
| Starting when stuck | 7.5 | Short starts exist. An early saved stop teaches the app more than leaving without starting. The move counter mainly covers day-end carryover. |
| Coaching | 7 | Three locally ranked tactics respond to ratings. Their effect on follow-through remains unknown. |
| Garden | 8 | Fruit rewards task completion and flowers reward time. Neither tells us if the important task was advanced. |

## Ordered experiments
1. Measure the first decision privately. Small. No immediate rating gain. Only when opted in, record active time on Now until Start and whether a start reached two active minutes or completion. Count an eligible visit once, exclude background time, blank plans and non-Now visits. Track full timer, one-minute, two-minute and resume routes separately. Use bounded daily counts, no names or browsing activity, with reset. Record missed starts as an unknown outcome, never infer intent.
2. One optional Windows shortcut to the last useful step. Medium. Largest potential gain if opening the planner itself is the barrier. A hotkey or pinned shortcut shows task, next action, and Start. Only the explicit Start may open an opted-in workspace. No background launches. Respect active timers, fixed events and manual priorities. If missing, offer Now. Keep off by default.
3. Replace generic advice in the existing Not feeling it panel with one optional choice. Small to medium. If unclear, show the next concrete action. If too big, offer a one-minute version. If waiting on someone, offer to draft a follow-up or park until a chosen date. Never send or move anything without a click. Compare useful starts after each intervention. Keep learning local and clearable.
4. Save the next physical action when leaving work. Small. Reuse the existing next-step field and show it on the shortcut. No mandatory form, no new notifications. Test only if interrupted tasks are the problem.

## Test of value
Compare matched weekdays before and after one change. Record useful starts per eligible day and active time to first start. Ask once a week whether the most important task moved forward. Example target for a 9+ reassessment is two more useful workdays per fortnight or 25% less time to start with no drop in priority completion. These are decision thresholds, not predictions. If starts rise but important work falls, remove the intervention. For a small sample repeat the comparison.

## Engineering
Use python tests/brief.py for compact read-only status. In the project Playwright environment add --verify --installed for synthetic smoke checks or --focus for the longer focus suite. Preserve full regression testing before installing. Collect Claude CLI job totals from returned JSON in batches, without desktop usage polling. Separate subscription percentages and token counts. Never estimate cost from their ratio.

