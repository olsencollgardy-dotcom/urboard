// UrBoard: wakes Claude for a question asked in the phone/PC app while no board is open in Claude,
// or for a new event that waits for Claude to add it to Google Calendar ({kind: 'events'}).
// Only allowed logins (board_members) can use it. The scheduled task's Fire URL and token stay here
// as secrets (ROUTINE_FIRE_URL, ROUTINE_FIRE_TOKEN) and never reach the app. The question itself is not
// sent from here: the woken Claude session reads the waiting turn from board_docs.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const out = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return out({ code: "bad_request" }, 405);
  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_ANON_KEY")!, {
    global: { headers: { Authorization: req.headers.get("Authorization") ?? "" } },
  });
  const { data: member, error } = await sb.rpc("board_is_member");
  if (error || member !== true) return out({ code: "not_member", msg: "This login isn't allowed." }, 403);
  let body: { probe?: boolean; thread?: unknown; kind?: unknown } = {};
  try { body = await req.json(); } catch { return out({ code: "bad_request" }, 400); }
  const tok = Deno.env.get("ROUTINE_FIRE_TOKEN") ?? "";
  let url: URL | null = null;
  try { url = new URL(Deno.env.get("ROUTINE_FIRE_URL") ?? ""); } catch { url = null; }
  // the token is only ever sent to the task's own Fire URL at Anthropic
  if (!tok || !url || url.protocol !== "https:" || url.hostname !== "api.anthropic.com" || !/^\/v1\/claude_code\/routines\/[\w-]+\/fire$/.test(url.pathname)) {
    return out({ code: "not_set", msg: "Add ROUTINE_FIRE_URL and ROUTINE_FIRE_TOKEN in Supabase: Edge Functions, Secrets." }, 503);
  }
  if (body.probe) return out({ ok: true });
  const thread = String(body.thread ?? "").replace(/[^\w-]/g, "").slice(0, 60);
  const r = await fetch(url, {
    method: "POST",
    headers: { Authorization: "Bearer " + tok, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "content-type": "application/json" },
    body: JSON.stringify({ text: body.kind === "events" ? "An event in UrBoard waits to be added to Google Calendar." : "A question is waiting in UrBoard" + (thread ? " (chat thread " + thread + ")" : "") + ". Answer every waiting turn." }),
  });
  if (!r.ok) return out({ code: r.status === 429 ? "rate_limited" : "upstream_error", msg: String(r.status) }, 502);
  return out({ ok: true });
});
