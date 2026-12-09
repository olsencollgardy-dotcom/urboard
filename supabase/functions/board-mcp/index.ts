// UrBoard connector for Claude (remote MCP). Add it in Claude: Settings › Connectors › Add custom connector,
// URL https://<project>.supabase.co/functions/v1/board-mcp. Sign-in goes through Supabase Auth's OAuth 2.1 server
// (Authentication › OAuth Server), whose consent page is pages/oauth/consent.html on GitHub Pages.
// verify_jwt is off on purpose: without a token this answers 401 with the sign-in details, as MCP expects;
// with one, it checks the token with Supabase Auth and runs every query as that user (row-level security).
import { createClient } from "npm:@supabase/supabase-js@2.120.0";
import { type Db, makeHandler } from "./core.ts";

const env = Deno.env.get("SUPABASE_URL") ?? "";
const PUB = env.startsWith("https://") ? env.replace(/\/+$/, "") : "https://uvevyzrievrevwnlbnws.supabase.co";
const URL0 = env || PUB, KEY = Deno.env.get("SUPABASE_ANON_KEY")!;
const opts = { auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false } };
const anon = createClient(URL0, KEY, opts);

const db = (token: string): Db => {
  const sb = createClient(URL0, KEY, { ...opts, global: { headers: { Authorization: `Bearer ${token}` } } });
  const T = "board_docs";
  return {
    async member() {
      const { data, error } = await sb.rpc("board_is_member");
      return !error && data === true;
    },
    async rows(coll) {
      const { data, error } = await sb.from(T).select("id,data").eq("coll", coll).limit(5000);
      if (error) throw new Error(error.message);
      return data ?? [];
    },
    async row(coll, id) {
      const { data, error } = await sb.from(T).select("id,data").eq("coll", coll).eq("id", id).maybeSingle();
      if (error) throw new Error(error.message);
      return data;
    },
    async put(coll, id, data) {
      const { error } = await sb.from(T).upsert({ coll, id, data, dev: "claude" }, { onConflict: "coll,id" });
      if (error) throw new Error(error.message);
    },
  };
};

Deno.serve(makeHandler({
  base: `${PUB}/functions/v1/board-mcp`,
  issuer: `${PUB}/auth/v1`,
  async user(token) {
    const { data, error } = await anon.auth.getUser(token);
    if (error || !data?.user) return null;
    return { id: data.user.id, email: data.user.email ?? "" };
  },
  db,
  tz: Deno.env.get("BOARD_TZ") ?? "Europe/Warsaw",
}));
