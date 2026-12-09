// UrBoard: fetch a linked calendar for the apps (see core.ts). verify_jwt is off on purpose: it checks the caller is a board member itself.
import { createClient } from "npm:@supabase/supabase-js@2.120.0";
import { makeIcs } from "./core.ts";

const URL0 = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_ANON_KEY")!;
Deno.serve(makeIcs({
  async member(token) {
    const sb = createClient(URL0, KEY, { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer ${token}` } } });
    const { data, error } = await sb.rpc("board_is_member");
    return !error && data === true;
  },
  fetch: (u, i) => fetch(u, i),
}));
