// UrBoard. Only authenticated board members can start a routine.
// New questions use a dedicated, future-only routine. Never fall back to the legacy chat queue.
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
  if (!body || typeof body !== "object" || Array.isArray(body)) return out({ code: "bad_request" }, 400);
  const calendar = body.kind === "events";
  const tok = Deno.env.get(calendar ? "ROUTINE_FIRE_TOKEN" : "URBOARD_ANDROID_TOKEN")?.trim() || "";
  const endpoint = calendar ? Deno.env.get("ROUTINE_FIRE_URL") || "" :
    "https://api.anthropic.com/v1/claude_code/routines/trig_01CtfkrBH8zrYbdyxEiL4fhK/fire";
  if (!tok || !/^https:\/\/api\.anthropic\.com\/v1\/claude_code\/routines\/[\w-]+\/fire$/.test(endpoint)) {
    return out({ code: "not_set" }, 503);
  }
  if (body.probe === true) return out({ ok: true });
  if (calendar) {
    // The old Calendar routine also reads pending questions. Safeguard any waiting turns.
    const { data: waiting, error: failed } = await sb.from("board_docs").select("id")
      .eq("coll", "chat").contains("data", { turns: [["wait"]] }).limit(1);
    if (failed || !waiting || waiting.length) return out({ code: "queue_protected" }, 409);
  }
  const r = await fetch(endpoint, {
    method: "POST", redirect: "error",
    headers: { Authorization: "Bearer " + tok, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "content-type": "application/json" },
    body: JSON.stringify({ text: calendar ? "An event in UrBoard waits to be added to Google Calendar." : "Check the new-only queue using the saved instructions." }),
  });
  if (!r.ok) return out({ code: r.status === 429 ? "rate_limited" : "upstream_error" }, 502);
  return out({ ok: true });
});
