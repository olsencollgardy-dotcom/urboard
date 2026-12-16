-- v95: share one list by link (Frank said yes on 16 Dec 2026). Additive: it changes no existing table, policy or function.
-- A board member makes a link for one shared list (items whose data.sh95 is that list's id) with a role: edit or view.
-- Only the SHA-256 of the link's token is kept. Guests need no account: share95_open / share95_do check the token and
-- read or change only that list's tasks (tick, untick, add, comment), at most 200 changes an hour per link.
-- Member e-mails never leave: names are shortened to the part before @. The link table lives in private (not exposed).

create table if not exists private.share95 (
  id uuid primary key default gen_random_uuid(),
  list text not null check (list ~ '^[A-Za-z0-9_-]{1,40}$'),
  name text not null default '' check (length(name) <= 80),
  role text not null check (role in ('edit', 'view')),
  hash bytea not null unique,
  by text not null,
  at timestamptz not null default now(),
  until timestamptz,
  stopped timestamptz,
  seen timestamptz,
  win timestamptz not null default now(),
  ops int not null default 0
);
alter table private.share95 enable row level security;
revoke all on table private.share95 from public, anon, authenticated;

-- a member's e-mail → a first name; 'me' → the owner
create or replace function private.share95_nm(x text) returns text language sql immutable set search_path = '' as $$
  select case when x is null or btrim(x) = '' then null when x = 'me' then '~owner'
    when position('@' in x) > 0 then initcap(regexp_replace(split_part(x, '@', 1), '[._+-]+', ' ', 'g')) else left(x, 40) end
$$;

create or replace function private.share95_links() returns json language sql stable security definer set search_path = '' as $$
  select case when private.is_board_member() then coalesce((
    select json_agg(json_build_object('id', s.id, 'list', s.list, 'name', s.name, 'role', s.role, 'by', s.by, 'at', s.at,
      'until', s.until, 'stopped', s.stopped, 'seen', s.seen) order by s.at desc)
    from private.share95 s where s.stopped is null or s.stopped > now() - interval '30 days'), '[]'::json) end
$$;

create or replace function private.share95_make(p_list text, p_name text, p_role text, p_days int) returns json
language plpgsql security definer set search_path = '' as $$
declare tok text; me text := lower(coalesce(auth.jwt() ->> 'email', '')); n int;
begin
  if not private.is_board_member() then raise exception 'Only board members can share a list.' using errcode = '42501'; end if;
  if coalesce(p_list, '') !~ '^[A-Za-z0-9_-]{1,40}$' or coalesce(p_role, '') not in ('edit', 'view') then
    raise exception 'That list or role isn''t right.' using errcode = '22023'; end if;
  select count(*) into n from private.share95 s where s.stopped is null and (s.until is null or s.until > now());
  if n >= 50 then raise exception 'Too many open links. Stop some first.' using errcode = '54000'; end if;
  tok := translate(encode(extensions.gen_random_bytes(24), 'base64'), '+/=', '-_');
  insert into private.share95 (list, name, role, hash, by, until)
  values (p_list, left(btrim(coalesce(p_name, '')), 80), p_role, extensions.digest(tok, 'sha256'), me,
    case when p_days between 1 and 365 then now() + make_interval(days => p_days) end);
  return json_build_object('token', tok, 'links', private.share95_links());
end $$;

create or replace function private.share95_stop(p_id uuid) returns json language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_board_member() then raise exception 'Only board members can stop a link.' using errcode = '42501'; end if;
  update private.share95 set stopped = now() where id = p_id and stopped is null;
  return private.share95_links();
end $$;

create or replace function private.share95_items(p_list text) returns json language sql stable security definer set search_path = '' as $$
  select coalesce(json_agg(x.j order by (x.j ->> 'done') = 'true', x.j ->> 'd' nulls last, x.j ->> 't'), '[]'::json) from (
    select jsonb_build_object(
      'id', d.id, 't', left(coalesce(d.data ->> 't', ''), 300), 'done', coalesce(d.data ->> 'lane', '') = 'done',
      'd', case when coalesce(d.data ->> 'd', '') ~ '^\d{4}-\d{2}-\d{2}$' then d.data ->> 'd' end,
      'at', case when coalesce(d.data ->> 'at79', d.data ->> 'at', '') ~ '^\d{2}:\d{2}$' then coalesce(d.data ->> 'at79', d.data ->> 'at') end,
      'min', case when jsonb_typeof(d.data -> 'min') = 'number' then d.data -> 'min' end,
      'star', d.data -> 'star' = 'true'::jsonb, 'who', private.share95_nm(d.data ->> 'who93'),
      'cm', (select coalesce(jsonb_agg(jsonb_build_object('by', private.share95_nm(c ->> 'by'), 'g', c -> 'g95' = 'true'::jsonb,
               'at', c ->> 'at', 'x', left(coalesce(c ->> 'x', ''), 1000)) order by c ->> 'at'), '[]'::jsonb)
             from jsonb_array_elements(case when jsonb_typeof(d.data -> 'cm93') = 'array' then d.data -> 'cm93' else '[]'::jsonb end) c
             where jsonb_typeof(c) = 'object')) j
    from public.board_docs d
    where d.coll = 'items' and d.data is not null and d.data ->> 'sh95' = p_list
      and (coalesce(d.data ->> 'lane', '') <> 'done' or coalesce(d.data ->> 'done', '') >= to_char(now() - interval '14 days', 'YYYY-MM-DD'))
    limit 500) x
$$;

create or replace function private.share95_open(p_token text) returns json language plpgsql security definer set search_path = '' as $$
declare s private.share95; cfg jsonb; l jsonb;
begin
  select * into s from private.share95 x where length(coalesce(p_token, '')) between 20 and 80
    and x.hash = extensions.digest(p_token, 'sha256') and x.stopped is null and (x.until is null or x.until > now());
  if not found then return json_build_object('ok', false, 'why', 'gone'); end if;
  if s.seen is null or s.seen < now() - interval '5 minutes' then update private.share95 set seen = now() where id = s.id; end if;
  select d.data into cfg from public.board_docs d where d.coll = 'meta' and d.id = 'settings';
  select e into l from jsonb_array_elements(case when jsonb_typeof(cfg -> 'lists95') = 'array' then cfg -> 'lists95' else '[]'::jsonb end) e
    where jsonb_typeof(e) = 'object' and e ->> 'id' = s.list limit 1;
  return json_build_object('ok', true, 'role', s.role, 'until', s.until,
    'list', json_build_object('id', s.list, 'n', coalesce(nullif(left(l ->> 'n', 80), ''), nullif(s.name, ''), 'List'), 'col', left(coalesce(l ->> 'col', ''), 20)),
    'items', private.share95_items(s.list), 'now', now());
end $$;

create or replace function private.share95_do(p_token text, p_name text, p_op jsonb) returns json language plpgsql security definer set search_path = '' as $$
declare s private.share95; nm text := left(btrim(regexp_replace(coalesce(p_name, ''), '[[:cntrl:]]', '', 'g')), 40);
  op text; iid text; cur jsonb; tx text; ev jsonb; n int; arr jsonb;
  td text := to_char(now() at time zone 'Europe/Warsaw', 'YYYY-MM-DD');
begin
  select * into s from private.share95 x where length(coalesce(p_token, '')) between 20 and 80
    and x.hash = extensions.digest(p_token, 'sha256') and x.stopped is null and (x.until is null or x.until > now()) for update;
  if not found then return json_build_object('ok', false, 'why', 'gone'); end if;
  if s.role <> 'edit' then return json_build_object('ok', false, 'why', 'view'); end if;
  if nm = '' then return json_build_object('ok', false, 'why', 'name'); end if;
  if jsonb_typeof(p_op) is distinct from 'object' then return json_build_object('ok', false, 'why', 'op'); end if;
  op := p_op ->> 'op'; iid := p_op ->> 'id';
  if coalesce(op, '') not in ('add', 'done', 'undone', 'note') then return json_build_object('ok', false, 'why', 'op'); end if;
  if s.win < now() - interval '1 hour' then update private.share95 set win = now(), ops = 1, seen = now() where id = s.id;
  elsif s.ops >= 200 then return json_build_object('ok', false, 'why', 'busy');
  else update private.share95 set ops = ops + 1, seen = now() where id = s.id; end if;
  ev := jsonb_build_object('by', nm, 'at', to_char(now() at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'), 'op', op);
  if op = 'add' then
    tx := left(btrim(regexp_replace(coalesce(p_op ->> 't', ''), '[[:cntrl:]]', ' ', 'g')), 300);
    if tx = '' then return json_build_object('ok', false, 'why', 'text'); end if;
    select count(*) into n from public.board_docs d where d.coll = 'items' and d.data ->> 'sh95' = s.list and coalesce(d.data ->> 'lane', '') <> 'done';
    if n >= 300 then return json_build_object('ok', false, 'why', 'full'); end if;
    iid := 'g' || encode(extensions.gen_random_bytes(8), 'hex');
    insert into public.board_docs (coll, id, data, dev) values ('items', iid, jsonb_build_object('t', tx, 'k', left(tx, 40), 'kind', '',
      'cat', 'home', 'ubGroup', 'self', 'sub', '', 'lane', 'next', 'sh95', s.list, 'gl95', jsonb_build_array(ev || jsonb_build_object('x', left(tx, 80)))), 'share95');
  else
    select d.data into cur from public.board_docs d where d.coll = 'items' and d.id = coalesce(iid, '') and d.data ->> 'sh95' = s.list for update;
    if cur is null then return json_build_object('ok', false, 'why', 'missing'); end if;
    if op = 'done' then cur := cur || jsonb_build_object('lane', 'done', 'done', td);
    elsif op = 'undone' then cur := cur || jsonb_build_object('lane', 'next', 'done', '');
    else
      tx := left(btrim(coalesce(p_op ->> 'x', '')), 1000);
      if tx = '' then return json_build_object('ok', false, 'why', 'text'); end if;
      arr := case when jsonb_typeof(cur -> 'cm93') = 'array' then cur -> 'cm93' else '[]'::jsonb end;
      if jsonb_array_length(arr) >= 100 then return json_build_object('ok', false, 'why', 'full'); end if;
      cur := jsonb_set(cur, '{cm93}', arr || jsonb_build_array(jsonb_build_object('by', nm, 'g95', true, 'at', ev ->> 'at', 'x', tx, 'm', '[]'::jsonb)));
      ev := ev || jsonb_build_object('x', left(tx, 80));
    end if;
    arr := (case when jsonb_typeof(cur -> 'gl95') = 'array' then cur -> 'gl95' else '[]'::jsonb end) || jsonb_build_array(ev);
    cur := jsonb_set(cur, '{gl95}', (select coalesce(jsonb_agg(e order by o), '[]'::jsonb) from jsonb_array_elements(arr) with ordinality a(e, o) where o > jsonb_array_length(arr) - 20));
    update public.board_docs set data = cur, dev = 'share95' where coll = 'items' and id = iid;
  end if;
  return private.share95_open(p_token);
end $$;

-- the API sees only these wrappers
create or replace function public.share95_make(p_list text, p_name text, p_role text, p_days int) returns json language sql set search_path = '' as $$ select private.share95_make(p_list, p_name, p_role, p_days) $$;
create or replace function public.share95_links() returns json language sql stable set search_path = '' as $$ select private.share95_links() $$;
create or replace function public.share95_stop(p_id uuid) returns json language sql set search_path = '' as $$ select private.share95_stop(p_id) $$;
create or replace function public.share95_open(p_token text) returns json language sql set search_path = '' as $$ select private.share95_open(p_token) $$;
create or replace function public.share95_do(p_token text, p_name text, p_op jsonb) returns json language sql set search_path = '' as $$ select private.share95_do(p_token, p_name, p_op) $$;

revoke all on function private.share95_nm(text), private.share95_links(), private.share95_make(text, text, text, int), private.share95_stop(uuid),
  private.share95_items(text), private.share95_open(text), private.share95_do(text, text, jsonb) from public, anon, authenticated;
revoke all on function public.share95_make(text, text, text, int), public.share95_links(), public.share95_stop(uuid),
  public.share95_open(text), public.share95_do(text, text, jsonb) from public, anon, authenticated;
grant execute on function private.share95_links(), private.share95_make(text, text, text, int), private.share95_stop(uuid) to authenticated;
grant execute on function public.share95_links(), public.share95_make(text, text, text, int), public.share95_stop(uuid) to authenticated;
grant execute on function private.share95_open(text), private.share95_do(text, text, jsonb) to anon, authenticated;
grant execute on function public.share95_open(text), public.share95_do(text, text, jsonb) to anon, authenticated;
grant usage on schema private to anon;
