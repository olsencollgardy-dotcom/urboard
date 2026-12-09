// UrBoard: fetch a linked calendar (a private iCal link: Google Calendar, Outlook, a university timetable) for the apps.
// Phones and browsers can't fetch these feeds themselves (no CORS), so this does, for board members only, and returns the text;
// the app reads it with its own icsParse and updates its events. https only; no internal hosts, also after redirects; 3 MB, 12 s.
export interface Deps {
  member(token: string): Promise<boolean>;
  fetch(url: string, init: RequestInit): Promise<Response>;
}
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const out = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const MAX = 3 * 1024 * 1024;

export function okHost(u: URL) {
  const h = u.hostname.toLowerCase();
  if (u.protocol !== "https:" || u.username || u.password || (u.port && u.port !== "443")) return false;
  if (!h.includes(".") || h.startsWith("[") || /^[\d.]+$/.test(h)) return false; // a name, not an IP address
  if (/(^|\.)(localhost|local|internal|localdomain|home\.arpa)$/.test(h) || h.endsWith(".supabase.co") || h.endsWith(".supabase.in")) return false;
  return true;
}
export function toUrl(s: unknown): URL | null {
  try {
    const u = new URL(String(s ?? "").trim().replace(/^webcals?:\/\//i, "https://"));
    return okHost(u) ? u : null;
  } catch { return null; }
}

export function makeIcs(d: Deps) {
  return async (req: Request): Promise<Response> => {
    if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
    if (req.method !== "POST") return out({ code: "bad_request" }, 405);
    const tok = (req.headers.get("authorization") || "").match(/^Bearer\s+(\S+)$/i)?.[1];
    if (!tok || !(await d.member(tok).catch(() => false))) return out({ code: "not_member", msg: "This login isn't on the board." }, 403);
    let body: { url?: unknown } = {};
    try { body = await req.json(); } catch { return out({ code: "bad_request" }, 400); }
    const u0 = toUrl(body.url);
    if (!u0) return out({ code: "bad_url", msg: "Use the calendar's https (or webcal) link." }, 400);
    let u: URL = u0;
    const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 12000);
    try {
      let r: Response | null = null;
      for (let hop = 0; hop < 4; hop++) { // follow redirects by hand, checking every address
        r = await d.fetch(u.href, { signal: ctl.signal, redirect: "manual", headers: { accept: "text/calendar, text/plain;q=0.9, */*;q=0.5", "user-agent": "UrBoard calendar link" } });
        if (r.status < 300 || r.status >= 400) break;
        const nx = r.headers.get("location");
        const v: URL | null = nx ? toUrl(new URL(nx, u).href) : null;
        if (!v) return out({ code: "bad_url", msg: "The link redirects somewhere it can't follow." }, 400);
        u = v; r = null;
      }
      if (!r) return out({ code: "unreachable", msg: "Too many redirects." }, 502);
      if (!r.ok) return out({ code: "http", status: r.status, msg: `The calendar answered ${r.status}.` }, 502);
      const rd = r.body?.getReader(), parts: Uint8Array[] = [];
      let n = 0;
      if (rd) {
        for (;;) {
          const { done, value } = await rd.read();
          if (done) break;
          n += value.length;
          if (n > MAX) { try { await rd.cancel(); } catch { /* */ } return out({ code: "too_big", msg: "The calendar is bigger than 3 MB." }, 413); }
          parts.push(value);
        }
      }
      const buf = new Uint8Array(n);
      let o = 0;
      for (const p of parts) { buf.set(p, o); o += p.length; }
      const ics = new TextDecoder().decode(buf);
      if (!/BEGIN:VCALENDAR/i.test(ics.slice(0, 4000))) return out({ code: "not_calendar", msg: "That link isn't a calendar (iCal) feed." }, 422);
      return out({ ok: true, ics });
    } catch (e) {
      return out({ code: "unreachable", msg: (e as Error)?.name === "AbortError" ? "The calendar took too long to answer." : "Couldn't reach the calendar." }, 502);
    } finally { clearTimeout(tm); }
  };
}
