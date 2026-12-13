// deno test supabase/functions/board-mcp/core_test.ts  (made-up data only)
import { type Data, type Db, makeHandler, type Row } from "./core.ts";

const ok = (c: unknown, msg: string) => {
  if (!c) throw new Error("FAILED: " + msg);
};
const BASE = "https://example.supabase.co/functions/v1/board-mcp";
const NOW = new Date("2026-12-09T10:00:00Z"); // a Wednesday, 11:00 in Warsaw

function fake(member = true) {
  const store = new Map<string, Data | null>(), writes: string[] = [];
  const k = (c: string, id: string) => c + "/" + id;
  const db: Db = {
    member: () => Promise.resolve(member),
    rows: (coll) => Promise.resolve([...store].filter(([kk]) => kk.startsWith(coll + "/")).map(([kk, data]) => ({ id: kk.slice(coll.length + 1), data } as Row))),
    row: (coll, id) => Promise.resolve(store.has(k(coll, id)) ? { id, data: store.get(k(coll, id))! } : null),
    put: (coll, id, data) => {
      store.set(k(coll, id), structuredClone(data));
      writes.push(k(coll, id));
      return Promise.resolve();
    },
  };
  const h = makeHandler({
    base: BASE,
    issuer: "https://example.supabase.co/auth/v1",
    user: (t) => Promise.resolve(t === "good" ? { id: "u1", email: "test@example.com" } : null),
    db: () => db,
    now: () => NOW,
    tz: "Europe/Warsaw",
  });
  const seed = (coll: string, id: string, data: Data | null) => store.set(k(coll, id), data);
  return { h, store, writes, seed, get: (coll: string, id: string) => store.get(k(coll, id)) };
}
const post = (h: (r: Request) => Promise<Response>, body: unknown, tok: string | null = "good") =>
  h(new Request(BASE, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(tok ? { authorization: "Bearer " + tok } : {}) }, body: JSON.stringify(body) }));
let n = 0;
async function call(h: (r: Request) => Promise<Response>, name: string, args: Data = {}) {
  const r = await post(h, { jsonrpc: "2.0", id: ++n, method: "tools/call", params: { name, arguments: args } });
  const j = await r.json();
  const res = j.result;
  return { err: !!res?.isError, text: res?.content?.[0]?.text as string, data: res?.isError ? null : JSON.parse(res.content[0].text), raw: j };
}

Deno.test("no token: 401 that points Claude to the sign-in details", async () => {
  const { h } = fake();
  const r = await post(h, { jsonrpc: "2.0", id: 1, method: "initialize", params: {} }, null);
  ok(r.status === 401, "status 401");
  ok((r.headers.get("www-authenticate") || "").includes(`resource_metadata="${BASE}/.well-known/oauth-protected-resource"`), "WWW-Authenticate points at the metadata");
  const bad = await post(h, { jsonrpc: "2.0", id: 1, method: "initialize", params: {} }, "nope");
  ok(bad.status === 401 && (bad.headers.get("www-authenticate") || "").includes('error="invalid_token"'), "bad token → invalid_token");
});

Deno.test("protected resource metadata names this URL and Supabase Auth", async () => {
  const { h } = fake();
  const r = await h(new Request("https://x.supabase.co/board-mcp/.well-known/oauth-protected-resource"));
  const j = await r.json();
  ok(r.status === 200 && j.resource === BASE && j.authorization_servers[0] === "https://example.supabase.co/auth/v1", "metadata");
  ok((await h(new Request(BASE, { method: "GET" }))).status === 405, "GET on the endpoint: 405 (no event stream)");
  ok((await h(new Request(BASE, { method: "OPTIONS" }))).status === 204, "OPTIONS: 204");
});

Deno.test("handshake: initialize, initialized notification, tools/list, ping, errors", async () => {
  const { h } = fake();
  const r = await (await post(h, { jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "claude", version: "1" } } })).json();
  ok(r.result.protocolVersion === "2025-06-18" && r.result.serverInfo.name === "urboard" && r.result.capabilities.tools, "initialize result");
  ok(r.result.instructions.includes("today is 2026-12-09 (Wednesday)") && r.result.instructions.includes("Europe/Warsaw"), "instructions carry today's date in the user's zone");
  const odd = await (await post(h, { jsonrpc: "2.0", id: 2, method: "initialize", params: { protocolVersion: "1999-01-01" } })).json();
  ok(odd.result.protocolVersion === "2025-06-18", "unknown version → our default");
  const nt = await post(h, { jsonrpc: "2.0", method: "notifications/initialized" });
  ok(nt.status === 202, "notification → 202 with no body");
  const tl = await (await post(h, { jsonrpc: "2.0", id: 3, method: "tools/list" })).json();
  const names = tl.result.tools.map((t: Data) => t.name).join(",");
  ok(names === "usage,today,week,find_tasks,add_task,change_task,finish_task,add_note,find_notes,add_event", "tool list: " + names);
  ok(tl.result.tools.every((t: Data) => (t.inputSchema as Data).type === "object" && typeof t.description === "string"), "every tool has a schema and a description");
  ok((await (await post(h, { jsonrpc: "2.0", id: 4, method: "ping" })).json()).result !== undefined, "ping");
  ok((await (await post(h, { jsonrpc: "2.0", id: 5, method: "nope/x" })).json()).error.code === -32601, "unknown method → -32601");
  ok((await (await post(h, { jsonrpc: "2.0", id: 6, method: "tools/call", params: { name: "drop_all" } })).json()).error.code === -32602, "unknown tool → -32602");
  const pe = await h(new Request(BASE, { method: "POST", headers: { authorization: "Bearer good" }, body: "{oops" }));
  ok(pe.status === 400 && (await pe.json()).error.code === -32700, "bad JSON → -32700");
  const batch = await (await post(h, [{ jsonrpc: "2.0", id: 7, method: "ping" }, { jsonrpc: "2.0", method: "notifications/initialized" }])).json();
  ok(Array.isArray(batch) && batch.length === 1 && batch[0].id === 7, "a batch answers the requests only");
});

Deno.test("add, find, change, finish a task, the way the app stores it", async () => {
  const { h, get, seed, writes } = fake();
  seed("items", "iold", { n: 4, t: "Old thing", k: "Old thing", lane: "later", d: "", step: "", note: "", since: "", done: "" });
  const a = await call(h, "add_task", { title: "Kolos z fizyki — powtórka rozdziałów 1-3", lane: "now", due: "2026-12-11", area: "szkoła", minutes: 45, next_step: "przejrzeć notatki" });
  ok(!a.err && a.data.where === "Tasks › Now · School", "where it went: " + a.text);
  const id = a.data.added.id, d = get("items", id)!;
  ok(id.startsWith("i") && d.n === 5 && d.k === "Kolos z fizyki" && d.cat === "school" && d.min === 45 && d.d === "2026-12-11" && d.lane === "now" && d.done === "" && d.step === "przejrzeć notatki", "stored like the app: " + JSON.stringify(d));
  const w = await call(h, "add_task", { title: "Odpisać w sprawie mieszkania", lane: "wait" });
  ok(get("items", w.data.added.id)!.d === "2026-12-23" && get("items", w.data.added.id)!.since === "2026-12-09", "wait: since today, check again in 14 days");
  const b = await call(h, "add_task", { title: "Mleko", list: "buy" });
  ok(b.data.where === "To buy" && get("items", b.data.added.id)!.kind === "buy", "to-buy list");
  const f = await call(h, "find_tasks", { text: "kolos" });
  ok(f.data.count === 1 && f.data.tasks[0].id === id && f.data.tasks[0].area === "school", "find by words");
  ok((await call(h, "find_tasks", {})).data.count === 4, "open tasks by default");
  ok((await call(h, "find_tasks", { lane: "later" })).data.tasks[0].id === "iold", "by lane");
  ok((await call(h, "find_tasks", { area: "nonsense" })).err, "unknown area is an error, not a guess");
  const c1 = await call(h, "change_task", { id, due: "", area: "praca", add_note: "sala 204" });
  const d2 = get("items", id)!;
  ok(!c1.err && d2.d === "" && d2.cat === "work" && d2.note === "sala 204", "change: clear date, area alias, note line");
  const c2 = await call(h, "change_task", { id, lane: "wait", due: "2026-12-15" });
  ok(get("items", id)!.lane === "wait" && get("items", id)!.d === "2026-12-15" && get("items", id)!.since === "2026-12-09", "wait with a given date keeps it");
  ok(c2.data.where === "Tasks › Waiting · Work", "where after the change");
  ok((await call(h, "change_task", { id })).err, "nothing to change is an error");
  ok((await call(h, "change_task", { id: "i-not-there", lane: "now" })).err, "unknown id is an error");
  ok((await call(h, "change_task", { id, lane: "done" })).err, "done goes through finish_task");
  const fin = await call(h, "finish_task", { id });
  ok(!fin.err && get("items", id)!.lane === "done" && get("items", id)!.done === "2026-12-09", "finished today");
  ok((await call(h, "finish_task", { id })).data.already_done === true, "finishing twice says so");
  ok((await call(h, "find_tasks", { lane: "done" })).data.count === 1, "done lane");
  ok(!writes.some((x) => x.startsWith("items/") && get("items", x.slice(6)) === null), "nothing deleted");
});

Deno.test("today and week read the plan, rhythms, events and dates", async () => {
  const { h, seed } = fake();
  seed("items", "i1", { n: 1, t: "Lab report", lane: "now", d: "2026-12-08", done: "" });
  seed("items", "i2", { n: 2, t: "Call the office", lane: "next", d: "2026-12-09", cat: "adm", done: "" });
  seed("items", "i3", { n: 3, t: "Read chapter 3", lane: "now", d: "", done: "" });
  seed("items", "i4", { n: 4, t: "Old done", lane: "done", d: "", done: "2026-12-09" });
  seed("items", "i5", { n: 5, t: "Friday thing", lane: "next", d: "2026-12-11", done: "" });
  seed("items", "gone", null);
  seed("rhythms", "r1", { name: "Gym", per: 60 });
  seed("plan", "2026-12-09", { date: "2026-12-09", hours: 8, blocks: [{ id: "i3", ref: "i3", kind: "task", t: "Read chapter 3", min: 30, done: false }, { id: "r1.x", ref: "r1", kind: "rh", min: 45, done: true }] });
  seed("events", "e1", { t: "Lecture", d: "2026-12-09", at: "14:00", end: "15:30", loc: "A1" });
  seed("events", "e2", { t: "Breakfast", d: "2026-12-09", at: "08:00", end: "", loc: "" });
  seed("events", "e3", { t: "Party", d: "2026-12-12", at: "", end: "", loc: "" });
  const t = (await call(h, "today")).data;
  ok(t.date === "2026-12-09" && t.weekday === "Wednesday" && t.is_today, "today's date in Warsaw");
  ok(t.plan.length === 2 && t.plan[0].title === "Read chapter 3" && t.plan[0].task_id === "i3" && t.plan[1].title === "Gym" && t.plan[1].done === true, "plan blocks with names: " + JSON.stringify(t.plan));
  ok(t.now.map((x: Data) => x.id).join() === "i1,i3", "Now lane");
  ok(t.due_or_overdue.map((x: Data) => x.id).join() === "i1,i2" && t.due_or_overdue[1].area === "formal", "due today and overdue (legacy area mapped)");
  ok(t.events.map((x: Data) => x.title).join() === "Breakfast,Lecture" && t.events[1].until === "15:30" && t.events[1].place === "A1", "events in time order");
  ok(t.finished_today.join() === "Old done" && t.open_tasks === 4, "finished today, open count (deleted rows ignored)");
  const other = (await call(h, "today", { date: "2026-12-10" })).data;
  ok(typeof other.plan === "string" && !other.is_today, "a day without a saved plan says so");
  ok((await call(h, "today", { date: "10.12" })).err, "bad date is an error");
  const w = (await call(h, "week")).data;
  ok(w.days.length === 7 && w.days[0].date === "2026-12-09" && w.days[6].date === "2026-12-15", "seven days");
  ok(w.overdue.map((x: Data) => x.id).join() === "i1", "overdue before today");
  ok(w.days[2].due.map((x: Data) => x.id).join() === "i5" && w.days[3].events[0].title === "Party", "due and events on their days");
});

Deno.test("notes and events", async () => {
  const { h, get } = fake();
  const a = await call(h, "add_note", { text: "Pomysł na projekt\n\n• szybkie dodawanie\n• widżet" });
  ok(a.data.where === "Notes › Drafts" && get("notes", a.data.added.id)!.full === undefined && get("notes", a.data.added.id)!.at === NOW.toISOString(), "a draft");
  const b = await call(h, "add_note", { text: "Plan kolokwium\n[ ] lista 3", full: true });
  ok(b.data.where === "Notes › Notes" && get("notes", b.data.added.id)!.full === 1, "a full note");
  const f = await call(h, "find_notes", { text: "widżet" });
  ok(f.data.count === 1 && f.data.notes[0].first_line === "Pomysł na projekt" && f.data.notes[0].kind === "draft", "find a note");
  ok((await call(h, "find_notes", { id: b.data.added.id })).data.text.includes("[ ] lista 3"), "read a whole note");
  ok((await call(h, "add_note", { text: "  " })).err, "empty note is an error");
  const e = await call(h, "add_event", { title: "Dentysta", date: "2026-12-14", time: "09:30", place: "ul. Prosta 1" });
  const d = get("events", e.data.added.id)!;
  ok(e.data.where === "Calendar" && d.t === "Dentysta" && d.at === "09:30" && d.end === "" && d.loc === "ul. Prosta 1" && d.src === "claude", "event stored like the app");
  ok((await call(h, "add_event", { title: "X", date: "2026-12-14", time: "25:00" })).err, "bad time is an error");
});

Deno.test("only board members; usage noted at most every 10 minutes", async () => {
  const outsider = fake(false);
  const r = await call(outsider.h, "today");
  ok(r.err && r.text.includes("isn't on the board"), "a login that isn't a member gets a clear message");
  ok(outsider.writes.length === 0, "and nothing is written");
  const { h, get, writes } = fake();
  await call(h, "today");
  ok(get("meta", "mcp")?.at === NOW.toISOString(), "first use is noted");
  await call(h, "today");
  ok(writes.filter((x) => x === "meta/mcp").length === 1, "not noted again within 10 minutes");
  await post(h, { jsonrpc: "2.0", id: 99, method: "tools/list" });
  ok(writes.filter((x) => x === "meta/mcp").length === 1, "listing tools isn't 'use'");
});

Deno.test("usage: counts tool calls per AI app, live", async () => {
  const { h, get } = fake();
  const as = (ua: string, name: string) =>
    h(new Request(BASE, { method: "POST", headers: { "content-type": "application/json", authorization: "Bearer good", "user-agent": ua }, body: JSON.stringify({ jsonrpc: "2.0", id: ++n, method: "tools/call", params: { name, arguments: {} } }) }));
  await as("Claude-User", "today");
  await as("openai-mcp/1.0.0", "today");
  await as("codex-mcp-client/0.177.4", "week");
  await as("Python/3.14 aiohttp", "today");
  await post(h, { jsonrpc: "2.0", id: ++n, method: "tools/list" });
  const d = (get("meta", "mcp-use")!.days as Record<string, Record<string, number>>)["2026-12-09"];
  ok(d.claude === 1 && d.gpt === 2 && d.other === 1, "per app: " + JSON.stringify(d));
  ok(get("meta", "mcp")?.via === "claude", "last-used note names the app");
  const u = await call(h, "usage");
  ok(u.data.today.gpt === 2 && u.data.recent[0].app === "other" && u.data.recent.length === 4, "usage tool reads it back");
});
