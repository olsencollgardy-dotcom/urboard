create or replace function private.ub_tick90() returns void language plpgsql security invoker set search_path=pg_catalog as $fn$
declare
 z timestamp:=now() at time zone 'Europe/Warsaw'; d date:=z::date; n int:=extract(hour from z)*60+extract(minute from z);
 p jsonb; b jsonb; i jsonb; e jsonb; cfg jsonb; r jsonb:='[]'; a int; f int; m int; j int; x int; y int; h text; src text; t text; changed boolean:=false;
 busy int4multirange:='{}';
begin
 if n<360 or n>=1320 or not pg_try_advisory_xact_lock(901527) then return; end if;
 select data into cfg from public.board_docs where coll='meta' and id='prefs90';
 if coalesce(cfg->>'mode','off') not in ('auto','review') then return; end if;
 lock table public.board_docs in share row exclusive mode nowait;
 select data into p from public.board_docs where coll='plan' and id=d::text;
 if jsonb_typeof(p->'blocks') is distinct from 'array' or jsonb_array_length(p->'blocks')>250 then return; end if;
 for e in select data from public.board_docs where (coll='events' and data->>'d' in (d::text,(d-1)::text)) or (coll='items' and data->>'d'=d::text and coalesce(data->>'at79','')<>'' and data->>'lane'<>'done') loop
  h:=coalesce(nullif(e->>'at79',''),e->>'at'); t:=e->>'end';
  if coalesce(h,'')='' then
   if e->>'d'=d::text then busy:=busy+int4multirange(int4range(0,1440)); end if;
   continue;
  end if;
  x:=extract(epoch from h::time)::int/60;
  y:=case when coalesce(t,'')='' then x+greatest(60,(e->>'min')::int) else extract(epoch from t::time)::int/60 end;
  if y<=x then y:=y+1440; end if;
  if e->>'d'<>d::text then x:=x-1440; y:=y-1440; end if;
  busy:=busy+int4multirange(int4range(x-5,y+5));
 end loop;
 for b in select value from jsonb_array_elements(p->'blocks') loop
  if coalesce(b->>'at','')='' then continue; end if;
  x:=extract(epoch from (b->>'at')::time)::int/60;
  busy:=busy+int4multirange(int4range(x-5,x+greatest(1,coalesce((b->>'min')::int,60))+5));
 end loop;
 for j in 0..jsonb_array_length(p->'blocks')-1 loop
  b:=p->'blocks'->j; src:=b->>'at';
  if b->>'kind' is distinct from 'task' or coalesce(src,'')='' or b->>'flex81' is distinct from src or b->'min' is distinct from b->'flexMin81' or b ? 'series87' or b ? 'moved90' or b ? 'active90' or coalesce(b->>'id','')='' then continue; end if;
  if exists(select from jsonb_each_text(b) where key in ('started','done','inProgress','locked','fixed','slice75') and value not in ('false','0','')) then continue; end if;
  m:=(b->>'min')::int; a:=extract(epoch from src::time)::int/60;
  if m is null or m not between 1 and 240 or a+m>n-5 then continue; end if;
  select data into i from public.board_docs where coll='items' and id=b->>'ref';
  if coalesce(i->>'lane','') not in ('next','now') or coalesce(i->>'kind','')<>'' or coalesce(i->>'d','')<>'' and nullif(i->>'d','')::date<d then continue; end if;
  if exists(select from jsonb_each_text(i) where key in ('go','at79','done','check79','sample','fixed','locked','started','inProgress','snz','hide','hidden','snooze') and value not in ('false','0','')) then continue; end if;
  if (select count(*) from jsonb_array_elements(p->'blocks') k where k->>'ref'=b->>'ref')<>1 then continue; end if;
  select min(v) into f from generate_series(((n+14)/5)*5,least(n+240,1320)-m,5) v where not (int4range(v,v+m) && busy);
  t:=case when f is null then null else to_char(time '00:00'+f*interval '1 minute','HH24:MI') end;
  if f is not null then busy:=busy+int4multirange(int4range(f-5,f+m+5)); end if;
  if f is not null and cfg->>'mode'='auto' and b->>'cloud90'='true' then
   b:=(b-'flex81'-'flexMin81')||jsonb_build_object('at',t,'moved90',src,'slot90',t);
   p:=jsonb_set(p,array['blocks',j::text],b); changed:=true;
  else
   r:=r||jsonb_build_object('id',b->>'id','from',src,'to',t);
  end if;
  exit when jsonb_array_length(r)>=3 or changed;
 end loop;
 if changed then update public.board_docs set data=p,dev='cloud90',updated_at=now() where coll='plan' and id=d::text; end if;
 insert into public.board_docs(coll,id,data,dev,updated_at) values ('meta','pulse90',jsonb_build_object('day',d,'checked',now(),'offers',r),'cloud90',now())
 on conflict(coll,id) do update set data=excluded.data,dev=excluded.dev,updated_at=excluded.updated_at;
exception when lock_not_available then return;
end;
$fn$;
revoke all on function private.ub_tick90() from public,anon,authenticated;