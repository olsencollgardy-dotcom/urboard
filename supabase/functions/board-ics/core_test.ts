// deno test supabase/functions/board-ics/core_test.ts  (made-up data only)
import { makeIcs, toUrl } from "./core.ts";
const ok = (c: unknown, m: string) => { if (!c) throw new Error("FAILED: " + m); };
const CAL = "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:a1\r\nDTSTART:20261207T090000\r\nSUMMARY:Lecture\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n";
function h(routes: Record<string, () => Response>, member = true) {
  const seen: string[] = [];
  const f = makeIcs({ member: (t) => Promise.resolve(member && t === "good"), fetch: (u) => { seen.push(u); const r = routes[u]; return r ? Promise.resolve(r()) : Promise.reject(new Error("no route")); } });
  const call = (url: unknown, tok = "good") => f(new Request("https://x/board-ics", { method: "POST", headers: { authorization: "Bearer " + tok, "content-type": "application/json" }, body: JSON.stringify({ url }) }));
  return { call, seen };
}
Deno.test("only board members", async () => {
  const { call } = h({}, false);
  ok((await call("https://cal.example.com/a.ics")).status === 403, "not a member → 403");
  ok((await h({}).call("https://cal.example.com/a.ics", "bad")).status === 403, "bad token → 403");
});
Deno.test("only https calendar addresses, never internal ones", () => {
  for (const bad of ["http://cal.example.com/a.ics", "https://localhost/a.ics", "https://127.0.0.1/a.ics", "https://10.0.0.5/x", "https://[::1]/x", "https://uvevyzrievrevwnlbnws.supabase.co/rest/v1/x", "https://intranet/x", "https://a.internal/x", "https://user:pw@cal.example.com/x", "https://cal.example.com:8443/x", "ftp://cal.example.com/x", "", "not a url"]) ok(!toUrl(bad), "refused: " + bad);
  ok(toUrl("webcal://cal.example.com/a.ics")?.href === "https://cal.example.com/a.ics", "webcal becomes https");
  ok(!!toUrl("https://calendar.google.com/calendar/ical/abc%40group.calendar.google.com/private-x/basic.ics"), "a Google private link is fine");
});
Deno.test("returns the calendar text", async () => {
  const { call, seen } = h({ "https://cal.example.com/a.ics": () => new Response(CAL, { headers: { "content-type": "text/calendar" } }) });
  const r = await call("webcal://cal.example.com/a.ics"), j = await r.json();
  ok(r.status === 200 && j.ok && j.ics.includes("SUMMARY:Lecture") && seen[0] === "https://cal.example.com/a.ics", "ok: " + JSON.stringify(j).slice(0, 80));
});
Deno.test("redirects are followed only to safe addresses", async () => {
  const good = h({ "https://cal.example.com/old.ics": () => new Response(null, { status: 302, headers: { location: "/new.ics" } }), "https://cal.example.com/new.ics": () => new Response(CAL) });
  ok((await (await good.call("https://cal.example.com/old.ics")).json()).ok, "a redirect on the same site is followed");
  const bad = h({ "https://cal.example.com/a.ics": () => new Response(null, { status: 301, headers: { location: "https://169.254.169.254/latest" } }) });
  const r = await bad.call("https://cal.example.com/a.ics");
  ok(r.status === 400 && bad.seen.length === 1, "a redirect to an internal address is refused");
  const loop = h({ "https://cal.example.com/a.ics": () => new Response(null, { status: 302, headers: { location: "https://cal.example.com/a.ics" } }) });
  ok((await loop.call("https://cal.example.com/a.ics")).status === 502, "redirect loops stop");
});
Deno.test("not a calendar, too big, errors", async () => {
  const { call } = h({
    "https://cal.example.com/page": () => new Response("<html>login</html>"),
    "https://cal.example.com/big.ics": () => new Response("BEGIN:VCALENDAR\r\n" + "X".repeat(3 * 1024 * 1024 + 10)),
    "https://cal.example.com/gone.ics": () => new Response("no", { status: 404 }),
  });
  ok((await call("https://cal.example.com/page")).status === 422, "a web page isn't a calendar");
  ok((await call("https://cal.example.com/big.ics")).status === 413, "over 3 MB is refused");
  const g = await call("https://cal.example.com/gone.ics");
  ok(g.status === 502 && (await g.json()).status === 404, "the calendar's own error is passed on");
  ok((await call("https://cal.example.com/nothing")).status === 502, "unreachable");
});
