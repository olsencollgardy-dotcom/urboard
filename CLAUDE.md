# UrBoard: how to work on it (from any Claude account)

This repo is the source of truth. `board.html` is the whole app: one HTML file, vanilla JS, no framework. Everything else is built from it.

Frank writes in a mix of Polish and English, informally. Keep answers short and scannable. When something can't be done, or needs a tool or account he hasn't connected, say so plainly and ask him.

## Change → test → ship

1. **Edit** `board.html` (the app) or `landing.html` (the front page).
   - Keep it one file, and keep the structure and style that are already there.
   - Every on-screen text goes through `t('English text')` and needs a Polish entry in the `PL` dictionary. The tests check this.
2. **Test** with `python3 tests/test_board.py`.
   - It runs Playwright with Chromium, takes about 11 minutes and does about 700 checks (give it a 20-minute timeout, or run it in the background).
   - Add a check for anything new.
   - These checks are known to be flaky; rerun them if they are the only failures: "corner clip: unlocked…", "clip: an old light copy…", "clip: View keeps saying…", "v32: a segmented choice slides…", "lyrics: paused → the song clock stops…", "life wheel: hovered wedge lifts out".
3. **Build** with `python3 build.py`. It rebuilds `site/` and `site/version.json`. Commit `site/` along with your change.
4. **Push** to `main`, then publish when the change is finished:
   - **Pushing to `main`** publishes nothing and costs nothing. Use it for work in progress, tests and docs.
   - **Publishing is OFF for now** (Frank's call, 8 Dec 2026: credits were nearly gone, and at 0 Netlify takes the whole site offline until the cycle resets on 6 Jan). `netlify.toml` skips every push. Don't publish or change that until Frank says so; push to `main` only. The Android and Windows apps still get each new board through their GitHub builds.
   - **To publish (only when Frank turns it back on):** put `[site]` in the commit message, push to `main`, then run `git push origin main:live`. Netlify builds a push only when it is on `live` or says `[site]` (see `netlify.toml`), so this works whichever branch Netlify uses for production. Each publish costs 15 of the 300 free credits a month, so publish once per finished change, not after every small fix.
   - **The Android and Windows apps** load the newest board each time they start, from GitHub (`site/` on `main`) or the website, whichever is newer. So a push to `main` reaches them for free, while publishing is off. People only need to install a new APK or .exe when something in `native/` changes. GitHub Actions builds both apps and puts them on the `android-latest` and `windows-latest` releases.
   - **Never upload a zip to Netlify by hand.** Netlify publishes from this repo, so a manual upload doesn't match the repo and is replaced by the next push.
5. **The Claude version.** The artifact "Frank's board" (slug `1c73471b-93ab-4257-8f4e-5d8bd1d0d926`) exists only on Frank's main Claude account, the one that has it in its artifacts.
   - On that account, after a change: run `list_files`, then `publish_files` with `index.html` set to `board.html` and `base_version` set to the live version.
   - From any other account the artifact can't be reached. That is expected: it can't be shared, because it asks for full access to the computer. Leave it, and it gets republished the next time someone works on the main account.
   - **Other accounts:** a copy titled "UrBoard" on another of Frank's Claude accounts is allowed only after Frank says yes for that account. At most one copy per account. It needs the Supabase connector on that account and Cloud sync turned on in the copy. A session on such an account republishes that account's copy (find it with `list_artifacts`) the same way. Never make a copy without his yes. Copies so far: "UrBoard" (slug `64f234f3-055c-4c2f-a78e-1b8de96cb5e1`) on Frank's second account, made 8 Dec 2026 with his yes; it declares db, user, sample, dictation, downloads and mcp (Supabase `execute_sql`). Apps can also set an account up themselves: Settings → Claude accounts → “Set up UrBoard there” opens Claude with a ready message.
   - **How the apps reach Claude without an API key:** a question asked in the phone/PC app waits in its chat (turn marked `wait`). Any board open in Claude picks it up, answers with that account's Claude plan, and the answer syncs back (`relay()` in board.html). Each board open in Claude records itself as `meta/cl-<id>` (`link`, `name`, `at`), and the apps list these under Settings → Claude accounts.

   - **Waking Claude from the apps (proposed 8 Dec 2026, not built, needs Frank's yes):** a cloud scheduled task can have an API trigger: `POST https://api.anthropic.com/v1/claude_code/routines/<id>/fire` with that task's own bearer token starts a session on the account's Claude plan (docs: code.claude.com/docs/en/routines; research preview; 30 fires an hour per task). So the "Full Claude" task the board already fires from inside Claude (`meta/bridge`) could also be fired when a question waits in the phone/PC app. The token must never be in this repo or in `board.html`: Frank makes it at claude.ai/code/routines and pastes it into Supabase secrets, and a small Edge Function that only board members can call sends the fire. Each fire is a new session (answer in 1–3 min) and uses plan usage.

## The front page (`landing.html`)

- One idea: "one task at a time". The hero is a working copy of Today: tick the task, the three rings (the app icon) move, Now / Whole day switches. The rest is "a day with UrBoard": four stops (reminders, notes and recording, assistant, phone and PC sync), each a small mock-up that plays only while it is on screen.
- Colours come from the icon: red leads; green and blue only mean rings 2 and 3. Black background in dark, `#f6f3f2` in light. The button in the top bar switches the theme.
- Texts: static ones carry `data-pl` and `data-en` on a leaf element (no child tags). Mock-up texts are `[Polish, English]` pairs in the script (`tx()`).
- Each mock-up is an entry in `DEMOS` with `run` (one loop) and `still` (its end state). Reduced motion shows `still` and plays nothing. Keep new motion to transform and opacity, 150–300 ms, no backdrop-filter.
- The mock-ups use the app's own words (Teraz, Cały dzień, Więcej na teraz, Szkice, "→ Zadania › Dalej"). When the app changes one, change it here too.
- Tests: the "landing …" checks at the end of `tests/test_board.py`.
- **Looking at it without publishing:** while Netlify is off, publish a copy as a private Claude page (the links to `app/` point at the live site in that copy) and send Frank screenshots. Preview so far: "UrBoard: podgląd strony startowej", slug `6814c15d-ea92-4a2c-8875-523e4a3e9719`, on the account that made it on 8 Dec 2026; republish that one instead of making another.

## How Frank wants it to look and feel

- Phone first, and like the Claude app: clean lists, a big title, Back steps back one screen, swipe to close.
- One thing at a time: Now shows one task, other things fold away. Explanations sit behind a tap on the title, not under every option.
- Motion is short and smooth (150–300 ms), with no flash, blink or jump when something re-renders. Reduced motion turns it off.
- Controls follow the theme. No white phone dropdowns: use the board's own menus and buttons.
- Not generic, and not "AI slop": no glow on everything, no emoji icons, no animation just for show.
- The UI is Polish when the language is Polish, but Claude's own names (Model, Effort, Low, Medium, High…) stay in English.
- Always say plainly where something went and what happened (for example "→ Zadania › Dalej" with a Show button).

## Data (not in this repo)

- The data is in the Supabase project **frank-board** (ref `uvevyzrievrevwnlbnws`), and inside Claude also in the artifact's own database.
- Only the publishable key is in the code. Never ask for or use the service-role key.
- **Tables:**
  - `board_docs`: synced data
  - `board_snaps`: daily history, kept 30 days
  - `board_media`: clips and backgrounds, stored in 256 KB parts
  - `board_members`: `email`, `owner`
- **Functions:** `board_push`, `board_snapshot`, `board_media_*`, `board_ping`, and `board_access` / `board_access_set`. The last two let owners manage who has access, from Settings → Sync → Who has access.
- **Board collections** (in the artifact's database and synced as rows of `board_docs`): items, rhythms, plan, goals, habits, events, ideas, chat, skins, meta, trash, requests, notes, health (sleep log, meals, weekly menu), mail (important Gmail that Claude writes in with its Gmail connector: `subj`, `from`, `why`, `imp` 1–3, `at`, `url`, `done`).
- **Who can read:** only logins listed in `board_members` can read anything (row-level security).
- **Database changes** need the Supabase connector signed in to Frank's Supabase account.
- **Email limits:** Supabase's built-in email only reaches people on Frank's Supabase team, and only about 2 an hour. No custom SMTP is set up yet.

## Rules

- **Ask Frank first** before:
  - security or access changes, or adding people
  - sign-ups, or sending anything
  - spending money or credits beyond a normal publish to `live`
- **No secrets in this repo.** Frank pastes keys into Supabase or Netlify himself.
- **This repo is public.** Never commit personal data: real tasks, emails, names, reference numbers or screenshots of the real board. Tests and examples use made-up data only.
- **Behind a proxy**, `gh` commands that use GraphQL may be blocked. Use `gh api` (REST) for releases and `gh run list` for builds.
