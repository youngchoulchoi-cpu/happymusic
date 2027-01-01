-- 도파민 팡팡 단체 대결: 나 + 친구 1~100명, 스테이지 투표 (라이브 마이그레이션 pang_group_battle)
create schema if not exists pang_priv;
revoke all on schema pang_priv from public, anon, authenticated;
create table pang_priv.rooms(id uuid primary key default gen_random_uuid(), code text not null unique, seed int not null, stage int, host uuid not null, status text not null default 'wait' check (status in ('wait','play','done')), start_at timestamptz, inf boolean not null default false, at timestamptz not null default now());
create table pang_priv.players(room uuid not null references pang_priv.rooms(id) on delete cascade, uid uuid not null references public.hm_profiles(id) on delete cascade, vote int check (vote between 1 and 10000), score int not null default 0, done boolean not null default false, gone boolean not null default false, inf boolean not null default false, at timestamptz not null default now(), seen timestamptz not null default now(), primary key(room, uid));
create index on pang_priv.players(uid);
create table pang_priv.inv(a uuid not null references public.hm_profiles(id) on delete cascade, b uuid not null references public.hm_profiles(id) on delete cascade, room uuid not null references pang_priv.rooms(id) on delete cascade, at timestamptz not null default now(), primary key(a, b));
create index on pang_priv.inv(b); create index on pang_priv.inv(room);
alter table pang_priv.rooms enable row level security; alter table pang_priv.players enable row level security; alter table pang_priv.inv enable row level security;

create function pang_priv.u() returns uuid language plpgsql stable set search_path='' as $$ begin
  if not exists(select 1 from public.hm_profiles where id = auth.uid() and status = 'active') then raise exception 'not_member'; end if; return auth.uid(); end $$;
create function pang_priv.view(p_room uuid, p_u uuid) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('g', true, 'id', r.id, 'code', r.code, 'seed', r.seed, 'stage', r.stage, 'status', r.status, 'start_at', r.start_at, 'now', clock_timestamp(), 'host', r.host = p_u,
    'host_nick', (select nick from public.hm_profiles where id = r.host), 'vote', me.vote, 'score', me.score, 'inf', r.inf or me.inf, 'inf_all', r.inf,
    'n', (select count(*) from pang_priv.players where room = r.id and not gone), 'rank', (select 1 + count(*) from pang_priv.players where room = r.id and score > me.score),
    'votes', case when r.status = 'wait' then (select coalesce(jsonb_agg(jsonb_build_array(vote, c) order by c desc, vote), '[]') from (select vote, count(*) c from pang_priv.players where room = r.id and vote is not null group by vote order by 2 desc, 1 limit 8) v) end,
    'players', (select coalesce(jsonb_agg(jsonb_build_object('id', x.uid, 'nick', x.nick, 'score', x.score, 'me', x.uid = p_u, 'host', x.uid = r.host, 'vote', x.vote, 'gone', x.gone, 'inf', r.inf or x.inf) order by x.o), '[]')
      from (select p.*, h.nick, row_number() over (order by case when r.status = 'wait' then 0 else -p.score end, p.at, p.uid) o from pang_priv.players p join public.hm_profiles h on h.id = p.uid where p.room = r.id) x where r.status <> 'play' or x.o <= 5))
  from pang_priv.rooms r join pang_priv.players me on me.room = r.id and me.uid = p_u where r.id = p_room $$;
create function pang_priv.fin(p_room uuid) returns void language sql set search_path='' as $$
  update pang_priv.rooms r set status = 'done' where r.id = p_room and r.status = 'play' and (now() > r.start_at + interval '80 seconds' or not exists(select 1 from pang_priv.players p where p.room = r.id and not p.done)) $$;
create function pang_priv.out(p_u uuid, p_keep uuid default null) returns void language plpgsql set search_path='' as $$ begin
  delete from pang_priv.players p using pang_priv.rooms r where p.uid = p_u and r.id = p.room and r.status <> 'play' and r.id is distinct from p_keep;
  update pang_priv.players p set done = true, gone = true from pang_priv.rooms r where p.uid = p_u and r.id = p.room and r.status = 'play';
  delete from pang_priv.rooms r where (r.status = 'wait' and not exists(select 1 from pang_priv.players where room = r.id)) or r.at < now() - interval '3 hours';
  delete from pang_priv.inv where at < now() - interval '10 minutes'; end $$;
create function pang_priv.enter(p_room uuid, p_u uuid) returns jsonb language plpgsql set search_path='' as $$
declare r pang_priv.rooms; begin
  select * into r from pang_priv.rooms where id = p_room for update;
  if r.id is null then raise exception 'no_room'; end if;
  if exists(select 1 from pang_priv.players where room = r.id and uid = p_u and not gone) and r.status <> 'done' then return pang_priv.view(r.id, p_u); end if;
  if r.status = 'play' then raise exception 'playing'; end if;
  if r.status = 'done' then
    delete from pang_priv.players where room = r.id;
    update pang_priv.rooms set status = 'wait', host = p_u, start_at = null, stage = null, inf = false, seed = floor(random()*2000000000)::int, at = now() where id = r.id;
  elsif (select count(*) from pang_priv.players where room = r.id) >= 101 then raise exception 'full'; end if;
  insert into pang_priv.players(room, uid) values (r.id, p_u); perform pang_priv.out(p_u, r.id); delete from pang_priv.inv where b = p_u and room = r.id;
  return pang_priv.view(r.id, p_u); end $$;

create function public.pang_gb_create() returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); c text; i uuid; begin
  perform pg_advisory_xact_lock(616161); perform pang_priv.out(u);
  loop c := lpad(floor(random()*1000000)::int::text, 6, '0'); exit when not exists(select 1 from pang_priv.rooms where code = c); end loop;
  insert into pang_priv.rooms(code, seed, host) values (c, floor(random()*2000000000)::int, u) returning id into i;
  insert into pang_priv.players(room, uid) values (i, u); return pang_priv.view(i, u); end $$;
create function public.pang_gb_join(p_code text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); i uuid; begin
  select id into i from pang_priv.rooms where code = btrim(p_code) and status <> 'done'; if i is null then raise exception 'no_room'; end if; return pang_priv.enter(i, u); end $$;
create function public.pang_gb_go(p_id uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin
  perform pang_priv.fin(p_id);
  if not (exists(select 1 from pang_priv.players where room = p_id and uid = u) or exists(select 1 from pang_priv.inv where room = p_id and b = u)
    or exists(select 1 from pang_priv.players p join public.hm_friends f on f.owner = u and f.friend = p.uid where p.room = p_id)) then raise exception 'no_room'; end if;
  return pang_priv.enter(p_id, u); end $$;
create function public.pang_gb_get(p_id uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); r pang_priv.rooms; begin
  update pang_priv.players set seen = now() where room = p_id and uid = u; if not found then raise exception 'no_room'; end if;
  perform pang_priv.fin(p_id); select * into r from pang_priv.rooms where id = p_id;
  if r.status = 'wait' then
    delete from pang_priv.players where room = p_id and seen < now() - interval '2 minutes';
    update pang_priv.rooms x set host = (select uid from pang_priv.players where room = p_id order by at, uid limit 1) where x.id = p_id and not exists(select 1 from pang_priv.players where room = p_id and uid = x.host);
  end if;
  return pang_priv.view(p_id, u); end $$;
create function public.pang_gb_vote(p_id uuid, p_stage int) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin
  update pang_priv.players p set vote = case when p_stage between 1 and 10000 then p_stage end, seen = now() from pang_priv.rooms r where p.room = p_id and p.uid = u and r.id = p.room and r.status = 'wait';
  return public.pang_gb_get(p_id); end $$;
create function public.pang_gb_start(p_id uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); r pang_priv.rooms; s int; begin
  select * into r from pang_priv.rooms where id = p_id for update; if r.id is null then raise exception 'no_room'; end if;
  if r.status = 'wait' then
    if r.host <> u then raise exception 'not_host'; end if;
    if (select count(*) from pang_priv.players where room = p_id) < 2 then raise exception 'alone'; end if;
    select vote into s from pang_priv.players where room = p_id and vote is not null group by vote order by count(*) desc, random() limit 1;
    update pang_priv.rooms set status = 'play', stage = coalesce(s, 1 + floor(random()*100)::int), start_at = now() + interval '7 seconds', at = now() where id = p_id;
  end if; return public.pang_gb_get(p_id); end $$;
create function public.pang_gb_push(p_id uuid, p_score int, p_done boolean default false) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin
  update pang_priv.players p set score = greatest(p.score, least(10000000, greatest(0, coalesce(p_score, 0)))), done = p.done or coalesce(p_done, false), seen = now() from pang_priv.rooms r where p.room = p_id and p.uid = u and r.id = p.room and r.status = 'play' and not p.gone;
  return public.pang_gb_get(p_id); end $$;
-- 관리자 이벤트: 같은 방에 있는 관리자만 아이템 무한을 켜고 끔. p_user 가 null 이면 모두
create function public.pang_gb_event(p_id uuid, p_user uuid, p_on boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin
  if not exists(select 1 from public.hm_profiles where id = u and role = 'admin') or not exists(select 1 from pang_priv.players where room = p_id and uid = u and not gone) then raise exception 'not_admin'; end if;
  if p_user is null then update pang_priv.rooms set inf = p_on where id = p_id; update pang_priv.players set inf = p_on where room = p_id;
  else
    if not p_on and exists(select 1 from pang_priv.rooms where id = p_id and inf) then update pang_priv.players set inf = true where room = p_id; update pang_priv.rooms set inf = false where id = p_id; end if;
    update pang_priv.players set inf = p_on where room = p_id and uid = p_user; end if;
  return public.pang_gb_get(p_id); end $$;
create function public.pang_gb_leave(p_id uuid) returns void language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin if exists(select 1 from pang_priv.players where room = p_id and uid = u) then perform pang_priv.out(u); perform pang_priv.fin(p_id); end if; end $$;
create function public.pang_gb_invite(p_id uuid, p_user uuid) returns boolean language plpgsql security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin
  if not exists(select 1 from pang_priv.players p join pang_priv.rooms r on r.id = p.room and r.status = 'wait' where p.room = p_id and p.uid = u) or not exists(select 1 from public.hm_friends where owner = u and friend = p_user)
    or exists(select 1 from public.hm_blocks where (owner = u and target = p_user) or (owner = p_user and target = u)) then return false; end if;
  insert into pang_priv.inv(a, b, room) values (u, p_user, p_id) on conflict (a, b) do update set room = excluded.room, at = now(); return true; end $$;
create function public.pang_gb_home() returns jsonb language plpgsql stable security definer set search_path='' as $$
declare u uuid := pang_priv.u(); begin return jsonb_build_object(
  'friends', (select coalesce(jsonb_agg(jsonb_build_object('id', h.id, 'nick', h.nick, 'room', (select r.id from pang_priv.players p join pang_priv.rooms r on r.id = p.room where p.uid = h.id and r.status = 'wait' limit 1)) order by h.nick), '[]') from public.hm_friends f join public.hm_profiles h on h.id = f.friend and h.status = 'active' where f.owner = u and not exists(select 1 from public.hm_blocks b where (b.owner = u and b.target = h.id) or (b.owner = h.id and b.target = u))),
  'inv', (select coalesce(jsonb_agg(jsonb_build_object('room', i.room, 'nick', h.nick, 'at', extract(epoch from i.at)::bigint) order by i.at desc), '[]') from pang_priv.inv i join public.hm_profiles h on h.id = i.a and h.status = 'active' join pang_priv.rooms r on r.id = i.room and r.status = 'wait' where i.b = u and i.at > now() - interval '10 minutes' and not exists(select 1 from public.hm_blocks b where b.owner = u and b.target = i.a))); end $$;
revoke all on all functions in schema pang_priv from public, anon, authenticated;
revoke all on function public.pang_gb_create(), public.pang_gb_join(text), public.pang_gb_go(uuid), public.pang_gb_get(uuid), public.pang_gb_vote(uuid,int), public.pang_gb_start(uuid), public.pang_gb_push(uuid,int,boolean), public.pang_gb_event(uuid,uuid,boolean), public.pang_gb_leave(uuid), public.pang_gb_invite(uuid,uuid), public.pang_gb_home() from public, anon;
grant execute on function public.pang_gb_create(), public.pang_gb_join(text), public.pang_gb_go(uuid), public.pang_gb_get(uuid), public.pang_gb_vote(uuid,int), public.pang_gb_start(uuid), public.pang_gb_push(uuid,int,boolean), public.pang_gb_event(uuid,uuid,boolean), public.pang_gb_leave(uuid), public.pang_gb_invite(uuid,uuid), public.pang_gb_home() to authenticated;
