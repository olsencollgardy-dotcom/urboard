create extension if not exists pg_cron;
insert into public.board_docs(coll,id,data,dev,updated_at) values ('meta','prefs90','{"mode":"auto"}'::jsonb,'setup90',now()) on conflict(coll,id) do nothing;
select cron.schedule('urboard_day90',(select string_agg(((extract(minute from now())::int+2)%15+15*j)::text,',' order by j)||' * * * *' from generate_series(0,3) j),'select private.ub_tick90()');