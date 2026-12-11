create or replace function public.ub_commit90(changes jsonb,checked_at timestamptz) returns boolean language plpgsql security invoker set search_path=pg_catalog as $fn$
declare q jsonb; old jsonb; expected jsonb; target jsonb;
begin
 if public.board_is_member() is not true or checked_at is null or checked_at>now() or jsonb_typeof(changes) is distinct from 'array' or jsonb_array_length(changes) not between 1 and 16 then return false; end if;
 if exists(select from jsonb_array_elements(changes) j group by j->>'c',j->>'id' having count(*)>1) then return false; end if;
 lock table public.board_docs in share row exclusive mode nowait;
 if exists(select from public.board_docs where coll in ('events','items','plan') and updated_at>checked_at + interval '1 millisecond') then return false; end if;
 for q in select value from jsonb_array_elements(changes) loop
  if coalesce(q->>'c','') not in ('items','plan') or coalesce(q->>'id','')='' or not (q ? 'prev' and q ? 'next') then return false; end if;
  select data into old from public.board_docs where coll=q->>'c' and id=q->>'id';
  expected:=nullif(q->'prev','null'::jsonb)-'id';
  if old is distinct from expected then return false; end if;
  target:=nullif(q->'next','null'::jsonb)-'id';
  if q->>'c'='items' and (target is null or old is null or target-'star'-'lane'<>old-'star'-'lane') then return false; end if;
  if q->>'c'='plan' and (q->>'id' !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' or target is not null and jsonb_typeof(target->'blocks') is distinct from 'array') then return false; end if;
 end loop;
 for q in select value from jsonb_array_elements(changes) loop
  insert into public.board_docs(coll,id,data,dev,updated_at) values(q->>'c',q->>'id',nullif(q->'next','null'::jsonb)-'id','review90',now())
  on conflict(coll,id) do update set data=excluded.data,dev=excluded.dev,updated_at=excluded.updated_at;
 end loop;
 return true;
exception when lock_not_available then return false;
end;
$fn$;
revoke all on function public.ub_commit90(jsonb,timestamptz) from public,anon;
grant execute on function public.ub_commit90(jsonb,timestamptz) to authenticated;