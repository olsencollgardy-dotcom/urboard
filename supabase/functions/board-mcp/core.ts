// UrBoard connector for Claude: a remote MCP server (Streamable HTTP, plain JSON replies).
// Claude signs in through Supabase Auth's OAuth 2.1 server; every database call runs with that
// user's own token, so row-level security keeps it to board members. Nothing is ever deleted.
// This file has no Supabase imports so it can be tested with a fake database (core_test.ts).

export type Data = Record<string, unknown>;
export type Row = { id: string; data: Data | null };
export interface Db {
  member(): Promise<boolean>;
  rows(coll: string): Promise<Row[]>;
  row(coll: string, id: string): Promise<Row | null>;
  put(coll: string, id: string, data: Data): Promise<void>;
}
export interface Deps {
  base: string; // public URL of this function (what people paste into Claude)
  issuer: string; // the OAuth authorization server (Supabase Auth)
  user(token: string): Promise<{ id: string; email: string } | null>;
  db(token: string): Db;
  now?: () => Date;
  tz?: string;
}

const H: Record<string, string> = {
  "Content-Type": "application/json",
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, content-type, mcp-protocol-version, mcp-session-id, last-event-id",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Expose-Headers": "WWW-Authenticate, Mcp-Session-Id",
};
const json = (b: unknown, status = 200, extra: Record<string, string> = {}) =>
  new Response(JSON.stringify(b), { status, headers: { ...H, ...extra } });
const VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];

// the board's own words (board.html: LANES, AREAS, AREA_AL)
const LANES = ["now", "next", "wait", "later", "done"];
const LANE_NAME: Record<string, string> = { now: "Now", next: "Next", wait: "Waiting", later: "Later", done: "Done" };
const AREAS = ["school", "work", "formal", "free", "health", "home", "money", "people"];
const AREA_NAME: Record<string, string> = {
  school: "School", work: "Work", formal: "Formalities", free: "Free time",
  health: "Health", home: "Home", money: "Money", people: "People",
};
const AREA_ALIAS: Record<string, string> = {
  uni: "school", szkola: "school", "szkoła": "school", studia: "school", uczelnia: "school", study: "school",
  praca: "work", formalnosci: "formal", "formalności": "formal", formalities: "formal", admin: "formal", adm: "formal",
  urzad: "formal", "urząd": "formal", urzedy: "formal", "urzędy": "formal",
  wolne: "free", "czas wolny": "free", "free time": "free", proj: "free", projekty: "free", projects: "free",
  zdrowie: "health", dom: "home", life: "home", zycie: "home", "życie": "home",
  finanse: "money", kasa: "money", finance: "money", ludzie: "people",
};
const LEGACY: Record<string, string> = { uni: "school", adm: "formal", proj: "free", life: "home" };

const str = (v: unknown) => (typeof v === "string" ? v : "");
const num = (v: unknown) => (typeof v === "number" && isFinite(v) ? v : typeof v === "string" && v.trim() !== "" && isFinite(+v) ? +v : NaN);
const clip = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
export const isDate = (s: unknown): s is string =>
  typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s) && new Date(s + "T12:00:00Z").toISOString().slice(0, 10) === s;
const isTime = (s: unknown) => typeof s === "string" && /^([01]\d|2[0-3]):[0-5]\d$/.test(s);
export const plusDays = (d: string, n: number) => new Date(Date.parse(d + "T12:00:00Z") + n * 864e5).toISOString().slice(0, 10);
export function localDay(now: Date, tz: string) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("en-US", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" })
      .formatToParts(now).map((x) => [x.type, x.value]),
  );
  return `${p.year}-${p.month}-${p.day}`;
}
const weekday = (d: string) => new Date(d + "T12:00:00Z").toLocaleDateString("en-GB", { weekday: "long", timeZone: "UTC" });
const short = (x: string) => {
  const s = String(x || "").split(/\s+[—–-]\s+/)[0], w = s.split(/\s+/);
  return w.length > 4 ? w.slice(0, 4).join(" ") + "…" : s;
};
const areaIn = (v: unknown): string | null => {
  const k = str(v).trim().toLowerCase();
  if (!k) return "";
  if (AREAS.includes(k)) return k;
  return AREA_ALIAS[k] ?? null; // null: not an area
};
const areaOf = (d: Data) => {
  const c = str(d.cat), k = LEGACY[c] || c;
  return AREAS.includes(k) ? k : "";
};
const live = (rows: Row[]) => rows.filter((r) => r && r.data && typeof r.data === "object" && !Array.isArray(r.data)) as { id: string; data: Data }[];
const laneOf = (d: Data) => (LANES.includes(str(d.lane)) ? str(d.lane) : "next");
const where = (d: Data) => {
  const k = str(d.kind);
  const w = k === "buy" ? "To buy" : k === "res" ? "Research" : `Tasks › ${LANE_NAME[laneOf(d)]}`;
  const a = areaOf(d);
  return a && !k ? `${w} · ${AREA_NAME[a]}` : w;
};

function task(r: { id: string; data: Data }) {
  const d = r.data, o: Data = { id: r.id, title: str(d.t), lane: laneOf(d) };
  const a = areaOf(d);
  if (a) o.area = a;
  if (str(d.kind)) o.list = d.kind === "buy" ? "to buy" : d.kind === "res" ? "research" : d.kind;
  if (isDate(d.d)) o.due = d.d;
  if (num(d.min) > 0) o.minutes = num(d.min);
  if (str(d.step)) o.next_step = str(d.step);
  if (str(d.note)) o.note = clip(str(d.note), 300);
  if (laneOf(d) === "wait" && isDate(d.since)) o.waiting_since = d.since;
  if (isDate(d.done)) o.finished = d.done;
  if (d.sample) o.sample = true;
  return o;
}
const evt = (r: { id: string; data: Data }) => {
  const d = r.data, o: Data = { id: r.id, title: str(d.t), date: str(d.d) };
  if (isTime(d.at)) o.time = d.at;
  if (isTime(d.end)) o.until = d.end;
  if (str(d.loc)) o.place = str(d.loc);
  return o;
};
const LORD: Record<string, number> = { now: 0, next: 1, wait: 2, later: 3, done: 4 };
const byLaneDue = (x: { data: Data }, y: { data: Data }) =>
  (LORD[laneOf(x.data)] - LORD[laneOf(y.data)]) ||
  (isDate(x.data.d) ? (isDate(y.data.d) ? str(x.data.d).localeCompare(str(y.data.d)) : -1) : isDate(y.data.d) ? 1 : 0) ||
  ((num(x.data.n) || 0) - (num(y.data.n) || 0));

class Bad extends Error {}
const need = (ok: unknown, msg: string) => {
  if (!ok) throw new Bad(msg);
};

type Ctx = { today: string; now: Date; tz: string };
type Args = Record<string, unknown>;

// which AI app is calling, from its User-Agent (ChatGPT: openai-mcp, Codex: codex-mcp-client, Claude: Claude-User)
export const appOf = (ua: string) =>
  /claude|anthropic/i.test(ua) ? "claude" : /openai|chatgpt|codex|gpt/i.test(ua) ? "gpt" : "other";

// ---- the tools
const TOOLS = [
  {
    name: "usage",
    title: "Who uses the board",
    description:
      "Live count of board tool calls per AI app (claude, gpt, other) for today and the last 14 days, plus the last 20 calls. Use it for 'how much do Claude and GPT each use the board?'.",
    inputSchema: { type: "object", properties: {} },
    annotations: { title: "Who uses the board", readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "today",
    title: "What's on today",
    description:
      "Today on the board: the day's plan if one is saved, tasks in Now, tasks due today or overdue, today's events and what's been finished today. Use it for 'what now?', 'what do I have today?'. Give a date to look at another day.",
    inputSchema: { type: "object", properties: { date: { type: "string", description: "YYYY-MM-DD; default today" } } },
    annotations: { title: "What's on today", readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "week",
    title: "The coming days",
    description: "The next 7 days: events and tasks due on each day, plus anything overdue.",
    inputSchema: { type: "object", properties: { from: { type: "string", description: "YYYY-MM-DD; default today" } } },
    annotations: { title: "The coming days", readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "find_tasks",
    title: "Find tasks",
    description:
      "List tasks, with their ids. By default only open ones (not done). Filter by lane (now, next, wait, later, done, open, all), area, words in the title/note/step, or a due-date range. Use this to get the id before changing or finishing a task.",
    inputSchema: {
      type: "object",
      properties: {
        lane: { type: "string", enum: ["open", "all", ...LANES] },
        area: { type: "string", description: "school, work, formal, free, health, home, money or people" },
        text: { type: "string", description: "words to look for" },
        due_from: { type: "string", description: "YYYY-MM-DD" },
        due_to: { type: "string", description: "YYYY-MM-DD" },
        limit: { type: "integer", minimum: 1, maximum: 200 },
      },
    },
    annotations: { title: "Find tasks", readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "add_task",
    title: "Add a task",
    description:
      "Add a task to the board. Lane: now (today), next (soon; the default), wait (waiting on someone; checked again in 14 days unless a date is given) or later. 'list' puts it on the To buy or Research list instead of Tasks.",
    inputSchema: {
      type: "object",
      properties: {
        title: { type: "string" },
        lane: { type: "string", enum: ["now", "next", "wait", "later"] },
        due: { type: "string", description: "YYYY-MM-DD" },
        area: { type: "string", description: "school, work, formal, free, health, home, money or people" },
        minutes: { type: "integer", minimum: 1, maximum: 600 },
        next_step: { type: "string" },
        note: { type: "string" },
        list: { type: "string", enum: ["buy", "research"] },
      },
      required: ["title"],
    },
    annotations: { title: "Add a task", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  },
  {
    name: "change_task",
    title: "Change a task",
    description:
      "Change a task found with find_tasks: move it to another lane, set its date (\"\" clears it), rename it, set minutes, area or next step, or add a line to its note. To finish it use finish_task.",
    inputSchema: {
      type: "object",
      properties: {
        id: { type: "string" },
        title: { type: "string" },
        lane: { type: "string", enum: ["now", "next", "wait", "later"] },
        due: { type: "string", description: "YYYY-MM-DD, or \"\" to clear" },
        area: { type: "string", description: "an area, or \"\" to clear" },
        minutes: { type: "integer", minimum: 0, maximum: 600, description: "0 clears" },
        next_step: { type: "string" },
        add_note: { type: "string" },
      },
      required: ["id"],
    },
    annotations: { title: "Change a task", readOnlyHint: false, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  },
  {
    name: "finish_task",
    title: "Finish a task",
    description: "Mark a task (found with find_tasks) as done today.",
    inputSchema: { type: "object", properties: { id: { type: "string" } }, required: ["id"] },
    annotations: { title: "Finish a task", readOnlyHint: false, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  },
  {
    name: "add_note",
    title: "Add a note",
    description:
      "Save a note. By default a quick draft (Notes › Drafts); full: true makes it a full note page (Notes › Notes). The first line is the title.",
    inputSchema: {
      type: "object",
      properties: { text: { type: "string" }, full: { type: "boolean" } },
      required: ["text"],
    },
    annotations: { title: "Add a note", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  },
  {
    name: "find_notes",
    title: "Find notes",
    description: "Look through notes (newest first) by words, or read one whole note by its id.",
    inputSchema: {
      type: "object",
      properties: { text: { type: "string" }, id: { type: "string" }, limit: { type: "integer", minimum: 1, maximum: 100 } },
    },
    annotations: { title: "Find notes", readOnlyHint: true, openWorldHint: false },
  },
  {
    name: "add_event",
    title: "Add an event",
    description: "Put an event in the calendar on a date, optionally with a start time, end time and place.",
    inputSchema: {
      type: "object",
      properties: {
        title: { type: "string" },
        date: { type: "string", description: "YYYY-MM-DD" },
        time: { type: "string", description: "HH:MM" },
        until: { type: "string", description: "HH:MM" },
        place: { type: "string" },
      },
      required: ["title", "date"],
    },
    annotations: { title: "Add an event", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  },
];

const newId = async (db: Db, coll: string, p: string, now: Date) => {
  let id = p + now.getTime().toString(36);
  if (await db.row(coll, id)) id += Math.random().toString(36).slice(2, 5);
  return id;
};

async function run(name: string, a: Args, db: Db, c: Ctx): Promise<unknown> {
  switch (name) {
    case "usage": {
      const u = ((await db.row("meta", "mcp-use"))?.data || {}) as Data, days = (u.days || {}) as Record<string, Record<string, number>>;
      const sum: Record<string, number> = {};
      for (const d of Object.values(days)) for (const [k, v] of Object.entries(d)) sum[k] = (sum[k] || 0) + v;
      return { today: days[c.today] || {}, last_14_days: sum, by_day: days, recent: u.last || [] };
    }
    case "today": {
      need(a.date === undefined || a.date === "" || isDate(a.date), "date must be YYYY-MM-DD");
      const day = isDate(a.date) ? a.date : c.today;
      const [items, events, plan, rhythms] = await Promise.all([db.rows("items"), db.rows("events"), db.row("plan", day), db.rows("rhythms")]);
      const it = live(items), byId = new Map(it.map((r) => [r.id, r])), rh = new Map(live(rhythms).map((r) => [r.id, str(r.data.name)]));
      const blocks = plan && plan.data && Array.isArray(plan.data.blocks)
        ? (plan.data.blocks as Data[]).filter((b) => b && typeof b === "object").map((b) => {
          const o: Data = {
            title: b.kind === "rh" ? rh.get(str(b.ref)) || "Rhythm" : str(byId.get(str(b.ref))?.data.t) || str(b.t) || "Task",
            minutes: num(b.min) || 0,
            done: !!b.done,
          };
          if (b.kind === "task" && byId.has(str(b.ref))) o.task_id = str(b.ref);
          return o;
        })
        : null;
      const open = it.filter((r) => laneOf(r.data) !== "done");
      return {
        date: day,
        weekday: weekday(day),
        is_today: day === c.today,
        plan: blocks ?? "No plan saved for this day. The app builds it from the user's rhythms when Today is opened.",
        now: open.filter((r) => laneOf(r.data) === "now" && !str(r.data.kind)).sort(byLaneDue).map(task),
        due_or_overdue: open.filter((r) => isDate(r.data.d) && str(r.data.d) <= day).sort(byLaneDue).map(task),
        events: live(events).filter((r) => r.data.d === day).sort((x, y) => str(x.data.at).localeCompare(str(y.data.at))).map(evt),
        finished_today: it.filter((r) => laneOf(r.data) === "done" && r.data.done === day).map((r) => str(r.data.t)),
        open_tasks: open.length,
      };
    }
    case "week": {
      need(a.from === undefined || a.from === "" || isDate(a.from), "from must be YYYY-MM-DD");
      const from = isDate(a.from) ? a.from : c.today;
      const [items, events] = await Promise.all([db.rows("items"), db.rows("events")]);
      const open = live(items).filter((r) => laneOf(r.data) !== "done"), ev = live(events);
      return {
        from,
        overdue: open.filter((r) => isDate(r.data.d) && str(r.data.d) < from).sort(byLaneDue).map(task),
        days: Array.from({ length: 7 }, (_, i) => plusDays(from, i)).map((day) => ({
          date: day,
          weekday: weekday(day),
          events: ev.filter((r) => r.data.d === day).sort((x, y) => str(x.data.at).localeCompare(str(y.data.at))).map(evt),
          due: open.filter((r) => r.data.d === day).sort(byLaneDue).map(task),
        })),
      };
    }
    case "find_tasks": {
      const lane = str(a.lane) || "open";
      need(["open", "all", ...LANES].includes(lane), "lane must be open, all, now, next, wait, later or done");
      const ar = areaIn(a.area);
      need(ar !== null, `unknown area "${str(a.area)}"; use school, work, formal, free, health, home, money or people`);
      need(!a.due_from || isDate(a.due_from), "due_from must be YYYY-MM-DD");
      need(!a.due_to || isDate(a.due_to), "due_to must be YYYY-MM-DD");
      const q = str(a.text).trim().toLowerCase(), lim = Math.max(1, Math.min(200, num(a.limit) || 40));
      const L = live(await db.rows("items")).filter((r) => {
        const d = r.data, l = laneOf(d);
        if (lane === "open" ? l === "done" : lane !== "all" && l !== lane) return false;
        if (ar && areaOf(d) !== ar) return false;
        if (q && ![d.t, d.note, d.step].some((x) => str(x).toLowerCase().includes(q))) return false;
        if (a.due_from && !(isDate(d.d) && str(d.d) >= str(a.due_from))) return false;
        if (a.due_to && !(isDate(d.d) && str(d.d) <= str(a.due_to))) return false;
        return true;
      }).sort(byLaneDue);
      return { count: L.length, tasks: L.slice(0, lim).map(task), ...(L.length > lim ? { more: L.length - lim } : {}) };
    }
    case "add_task": {
      const t = str(a.title).trim();
      need(t && t.length <= 300, "title is needed (up to 300 characters)");
      const lane = str(a.lane) || "next";
      need(["now", "next", "wait", "later"].includes(lane), "lane must be now, next, wait or later");
      need(!a.due || isDate(a.due), "due must be YYYY-MM-DD");
      const ar = areaIn(a.area);
      need(ar !== null, `unknown area "${str(a.area)}"; use school, work, formal, free, health, home, money or people`);
      const min = a.minutes === undefined || a.minutes === null || a.minutes === "" ? 0 : num(a.minutes);
      need(min === 0 || (min >= 1 && min <= 600), "minutes must be 1–600");
      const list = str(a.list);
      need(!list || list === "buy" || list === "research", "list must be buy or research");
      const items = live(await db.rows("items")), n = Math.max(0, ...items.map((r) => num(r.data.n) || 0)) + 1;
      const id = await newId(db, "items", "i", c.now);
      const d: Data = {
        n, t, k: short(t), lane,
        d: isDate(a.due) ? a.due : lane === "wait" ? plusDays(c.today, 14) : "",
        step: clip(str(a.next_step).trim(), 300), note: clip(str(a.note).trim(), 2000),
        since: lane === "wait" ? c.today : "", done: "",
      };
      if (list) d.kind = list === "buy" ? "buy" : "res";
      if (ar) d.cat = ar;
      if (min) d.min = Math.round(min);
      await db.put("items", id, d);
      return { added: task({ id, data: d }), where: where(d) };
    }
    case "change_task": {
      const id = str(a.id);
      need(id, "id is needed; get it with find_tasks");
      const r = await db.row("items", id);
      need(r && r.data, `no task with id "${id}"; look it up with find_tasks`);
      const d: Data = { ...(r!.data as Data) }, changed: string[] = [];
      if (a.title !== undefined) {
        const t = str(a.title).trim();
        need(t && t.length <= 300, "title can't be empty (up to 300 characters)");
        d.t = t; d.k = short(t); changed.push("title");
      }
      if (a.due !== undefined) {
        need(a.due === "" || isDate(a.due), "due must be YYYY-MM-DD, or \"\" to clear it");
        d.d = a.due; changed.push("due");
      }
      if (a.lane !== undefined) {
        const l = str(a.lane);
        need(["now", "next", "wait", "later"].includes(l), "lane must be now, next, wait or later (finish_task finishes it)");
        d.lane = l; d.done = "";
        if (l === "wait") { d.since = c.today; if (!isDate(a.due)) d.d = plusDays(c.today, 14); }
        changed.push("lane");
      }
      if (a.area !== undefined) {
        const ar = areaIn(a.area);
        need(ar !== null, `unknown area "${str(a.area)}"; use school, work, formal, free, health, home, money or people`);
        if (ar) d.cat = ar; else delete d.cat;
        delete d.sub; changed.push("area");
      }
      if (a.minutes !== undefined) {
        const m = num(a.minutes);
        need(m === 0 || (m >= 1 && m <= 600), "minutes must be 1–600, or 0 to clear");
        if (m) d.min = Math.round(m); else delete d.min;
        changed.push("minutes");
      }
      if (a.next_step !== undefined) { d.step = clip(str(a.next_step).trim(), 300); changed.push("next_step"); }
      if (a.add_note !== undefined && str(a.add_note).trim()) {
        d.note = clip((str(d.note) ? str(d.note) + "\n" : "") + str(a.add_note).trim(), 4000); changed.push("note");
      }
      need(changed.length, "nothing to change: give title, lane, due, area, minutes, next_step or add_note");
      await db.put("items", id, d);
      return { changed, task: task({ id, data: d }), where: where(d) };
    }
    case "finish_task": {
      const id = str(a.id);
      need(id, "id is needed; get it with find_tasks");
      const r = await db.row("items", id);
      need(r && r.data, `no task with id "${id}"; look it up with find_tasks`);
      const d: Data = { ...(r!.data as Data) };
      if (laneOf(d) === "done") return { already_done: true, task: task({ id, data: d }) };
      d.lane = "done"; d.done = c.today;
      await db.put("items", id, d);
      return { finished: task({ id, data: d }), where: "Tasks › Done" };
    }
    case "add_note": {
      const t = str(a.text).trim();
      need(t && t.length <= 4000, "text is needed (up to 4000 characters)");
      const id = await newId(db, "notes", "n", c.now);
      const d: Data = { t, cat: "", pr: 2, lv: 0, at: c.now.toISOString() };
      if (a.full === true) d.full = 1;
      await db.put("notes", id, d);
      return { added: { id, first_line: clip(t.split("\n")[0], 120) }, where: a.full === true ? "Notes › Notes" : "Notes › Drafts" };
    }
    case "find_notes": {
      const ns = live(await db.rows("notes"));
      if (str(a.id)) {
        const r = ns.find((x) => x.id === str(a.id));
        need(r, `no note with id "${str(a.id)}"`);
        return { id: r!.id, kind: r!.data.full ? "note" : "draft", at: str(r!.data.at), text: str(r!.data.t) };
      }
      const q = str(a.text).trim().toLowerCase(), lim = Math.max(1, Math.min(100, num(a.limit) || 20));
      const L = ns.filter((r) => !q || str(r.data.t).toLowerCase().includes(q))
        .sort((x, y) => str(y.data.at).localeCompare(str(x.data.at)));
      return {
        count: L.length,
        notes: L.slice(0, lim).map((r) => ({
          id: r.id, kind: r.data.full ? "note" : "draft", at: str(r.data.at),
          first_line: clip(str(r.data.t).split("\n")[0], 120), text: clip(str(r.data.t), 600),
        })),
      };
    }
    case "add_event": {
      const t = str(a.title).trim();
      need(t && t.length <= 200, "title is needed (up to 200 characters)");
      need(isDate(a.date), "date must be YYYY-MM-DD");
      need(!a.time || isTime(a.time), "time must be HH:MM");
      need(!a.until || isTime(a.until), "until must be HH:MM");
      const id = await newId(db, "events", "e", c.now);
      const d: Data = { t, d: a.date, at: isTime(a.time) ? a.time : "", end: isTime(a.until) ? a.until : "", loc: clip(str(a.place).trim(), 200), src: "claude" };
      await db.put("events", id, d);
      return { added: evt({ id, data: d }), where: "Calendar" };
    }
  }
  throw new Bad(`unknown tool "${name}"`);
}

const instructions = (c: Ctx) =>
  [
    "UrBoard is the user's planner app (phone and PC). These tools read and change the same board the app shows; changes appear in the app within seconds.",
    "Use today for 'what now / what's on today', week for the coming days, find_tasks and find_notes to look things up.",
    "Lanes: now (do today), next (soon), wait (waiting on someone or something), later, done. Areas: school, work, formal (formalities, offices), free (free time, projects), health, home, money, people.",
    `Dates are YYYY-MM-DD in the user's time zone (${c.tz}); today is ${c.today} (${weekday(c.today)}).`,
    "Before changing or finishing a task, get its id with find_tasks; never guess ids.",
    "After any change, say plainly where it went, for example 'Added → Tasks › Next'.",
    "Reply in the user's language and keep it short. Nothing can be deleted through these tools.",
  ].join("\n");

export function makeHandler(dp: Deps) {
  const meta = `${dp.base}/.well-known/oauth-protected-resource`;
  const ask = (err?: string) =>
    json({ error: err || "unauthorized", error_description: "Sign in to UrBoard to use it from Claude." }, 401, {
      "WWW-Authenticate": `Bearer resource_metadata="${meta}"` + (err ? `, error="${err}"` : ""),
    });
  return async (req: Request): Promise<Response> => {
    const path = new URL(req.url).pathname;
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: H });
    if (path.endsWith("/.well-known/oauth-protected-resource")) {
      return json({
        resource: dp.base,
        authorization_servers: [dp.issuer],
        bearer_methods_supported: ["header"],
        scopes_supported: ["email", "profile"],
        resource_name: "UrBoard",
      });
    }
    if (path.includes("/.well-known/")) return json({ error: "not_found" }, 404);
    if (req.method !== "POST") return json({ error: "method_not_allowed" }, 405, { Allow: "POST, OPTIONS" });
    const tok = (req.headers.get("authorization") || "").match(/^Bearer\s+(\S+)$/i)?.[1];
    if (!tok) return ask();
    const who = await dp.user(tok).catch(() => null);
    if (!who) return ask("invalid_token");
    let body: unknown;
    try { body = await req.json(); } catch { return json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }, 400); }
    const db = dp.db(tok), now = (dp.now || (() => new Date()))(), tz = dp.tz || "Europe/Warsaw";
    const c: Ctx = { now, tz, today: localDay(now, tz) };
    let member: boolean | null = null, used = false;
    const app = appOf(req.headers.get("user-agent") || ""), calls: string[] = [];
    const one = async (m: Record<string, unknown>): Promise<unknown> => {
      const id = m && typeof m === "object" ? m.id : undefined, note = id === undefined || id === null;
      const ok = (result: unknown) => ({ jsonrpc: "2.0", id, result }), err = (code: number, message: string) => ({ jsonrpc: "2.0", id: id ?? null, error: { code, message } });
      if (!m || typeof m !== "object" || m.jsonrpc !== "2.0") return err(-32600, "Invalid Request");
      if (typeof m.method !== "string") return "result" in m || "error" in m ? null : err(-32600, "Invalid Request"); // a reply to us: nothing to answer
      const p = (m.params && typeof m.params === "object" ? m.params : {}) as Data;
      switch (m.method) {
        case "initialize": {
          const v = str(p.protocolVersion);
          return ok({
            protocolVersion: VERSIONS.includes(v) ? v : "2025-06-18",
            capabilities: { tools: { listChanged: false } },
            serverInfo: { name: "urboard", title: "UrBoard", version: "1.0.0" },
            instructions: instructions(c),
          });
        }
        case "ping": return ok({});
        case "tools/list": return ok({ tools: TOOLS });
        case "resources/list": return ok({ resources: [] });
        case "resources/templates/list": return ok({ resourceTemplates: [] });
        case "prompts/list": return ok({ prompts: [] });
        case "tools/call": {
          const name = str(p.name);
          if (!TOOLS.some((t) => t.name === name)) return err(-32602, `Unknown tool: ${name}`);
          if (member === null) member = await db.member().catch(() => false);
          if (!member) {
            return ok({ isError: true, content: [{ type: "text", text: `This login (${who.email || "?"}) isn't on the board. The board's owner can add it in UrBoard: Settings › Sync › Who has access.` }] });
          }
          try {
            const out = await run(name, (p.arguments && typeof p.arguments === "object" ? p.arguments : {}) as Args, db, c);
            used = true;
            calls.push(name);
            return ok({ content: [{ type: "text", text: JSON.stringify(out, null, 1) }] });
          } catch (e) {
            const msg = e instanceof Bad ? e.message : `Something went wrong on the board: ${String((e as Error)?.message || e).slice(0, 300)}`;
            return ok({ isError: true, content: [{ type: "text", text: msg }] });
          }
        }
        default:
          return note ? null : err(-32601, `Method not found: ${m.method}`);
      }
    };
    const out = Array.isArray(body)
      ? (await Promise.all(body.map((m) => one(m as Record<string, unknown>)))).filter((x) => x !== null)
      : await one(body as Record<string, unknown>);
    if (used) { // the app shows when Claude last used the board (Settings › Claude), at most one write per 10 minutes
      try {
        const r = await db.row("meta", "mcp"), last = Date.parse(str(r?.data?.at)) || 0;
        if (now.getTime() - last > 10 * 60e3) await db.put("meta", "mcp", { at: now.toISOString(), via: app });
      } catch { /* not important */ }
    }
    if (calls.length) { // live usage per AI app, read with the usage tool
      // shortcut: read-then-write, two calls in the same instant can lose one count; move to an SQL increment if exact counts matter
      try {
        const u = ((await db.row("meta", "mcp-use"))?.data || {}) as Data, days = (u.days || {}) as Record<string, Record<string, number>>;
        const d = (days[c.today] ||= {});
        d[app] = (d[app] || 0) + calls.length;
        for (const k of Object.keys(days).sort().slice(0, -14)) delete days[k];
        const lastCalls = [...calls.map((tool) => ({ at: now.toISOString(), app, tool })), ...((u.last || []) as Data[])].slice(0, 20);
        await db.put("meta", "mcp-use", { days, last: lastCalls });
      } catch { /* not important */ }
    }
    if (out === null || (Array.isArray(out) && !out.length)) return new Response(null, { status: 202, headers: H });
    return json(out);
  };
}
