-- 해피 블록 월드: 방, 친구 요청, 초대, 실시간 권한 (라이브 마이그레이션 happy_block_world)
create schema if not exists blk_priv;
revoke all on schema blk_priv from public, anon, authenticated;
create table blk_priv.rooms(id uuid primary key default gen_random_uuid(), code text not null, world text not null, pub boolean not null, owner uuid not null, host uuid not null, at timestamptz not null default now());
create table blk_priv.members(uid uuid primary key references public.hm_profiles(id) on delete cascade, room uuid not null references blk_priv.rooms(id) on delete cascade, look jsonb, relay boolean not null default false, at timestamptz not null default now(), seen timestamptz not null default now());
create index on blk_priv.members(room);
create table blk_priv.msgs(id bigint generated always as identity primary key, room uuid not null references blk_priv.rooms(id) on delete cascade, uid uuid not null, m jsonb not null, at timestamptz not null default now());
create index on blk_priv.msgs(room, id);
create table blk_priv.freq(a uuid references public.hm_profiles(id) on delete cascade, b uuid references public.hm_profiles(id) on delete cascade, at timestamptz not null default now(), primary key(a, b));
create table blk_priv.inv(a uuid references public.hm_profiles(id) on delete cascade, b uuid references public.hm_profiles(id) on delete cascade, room uuid references blk_priv.rooms(id) on delete cascade, at timestamptz not null default now(), told timestamptz, primary key(a, b));

create function blk_priv.blocked(x uuid, y uuid) returns boolean language sql stable set search_path='' as $$ select exists(select 1 from public.hm_blocks where (owner = x and target = y) or (owner = y and target = x)) $$;
create function blk_priv.clean() returns void language plpgsql set search_path='' as $$ begin
  delete from blk_priv.members where seen < now() - interval '30 seconds';
  delete from blk_priv.rooms r where at < now() - interval '30 seconds' and not exists(select 1 from blk_priv.members m where m.room = r.id);
  delete from blk_priv.msgs where at < now() - interval '20 seconds'; delete from blk_priv.inv where at < now() - interval '10 minutes'; end $$;
create function blk_priv.inbox(u uuid) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('reqs', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'nick', p.nick)), '[]') from blk_priv.freq f join public.hm_profiles p on p.id = f.a and p.status = 'active' where f.b = u and not blk_priv.blocked(f.a, u)),
    'inv', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'nick', p.nick, 'room', r.id, 'world', r.world, 'at', extract(epoch from i.at)::bigint)), '[]') from blk_priv.inv i join public.hm_profiles p on p.id = i.a and p.status = 'active' join blk_priv.rooms r on r.id = i.room where i.b = u and i.at > now() - interval '5 minutes' and exists(select 1 from blk_priv.members m where m.room = r.id and m.seen > now() - interval '25 seconds'))) $$;
create function blk_priv.view(p_room uuid, u uuid) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('ok', true, 'id', r.id, 'code', r.code, 'world', r.world, 'pub', r.pub, 'host', r.host, 'owner', r.owner, 'now', (extract(epoch from clock_timestamp())*1000)::bigint,
    'relay', (select coalesce(bool_or(relay), false) from blk_priv.members where room = r.id),
    'members', (select jsonb_agg(jsonb_build_object('id', m.uid, 'nick', p.nick, 'look', m.look, 'friend', exists(select 1 from public.hm_friends where owner = u and friend = m.uid), 'mute', blk_priv.blocked(u, m.uid)) order by m.at, m.uid) from blk_priv.members m join public.hm_profiles p on p.id = m.uid where m.room = r.id)) || blk_priv.inbox(u)
  from blk_priv.rooms r where r.id = p_room $$;

create function public.blk_in(p_topic text) returns boolean language sql stable security definer set search_path='' as $$
  select exists(select 1 from blk_priv.members m join public.hm_profiles p on p.id = m.uid and p.status = 'active' where m.uid = auth.uid() and p_topic = 'blk:' || m.room) $$;
create function public.blk_home() returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); begin
  if not public.hm_is_active() then raise exception 'not_member'; end if; perform blk_priv.clean();
  return jsonb_build_object('ok', true, 'code', public.hm_my_code(false),
    'friends', (select coalesce(jsonb_agg(jsonb_build_object('id', p.id, 'nick', p.nick, 'room', r.id, 'world', r.world, 'n', (select count(*) from blk_priv.members where room = r.id)) order by (r.id is null), p.nick), '[]') from public.hm_friends f join public.hm_profiles p on p.id = f.friend and p.status = 'active' left join blk_priv.members m on m.uid = p.id left join blk_priv.rooms r on r.id = m.room where f.owner = u),
    'rooms', (select coalesce(jsonb_object_agg(world, n), '{}') from (select r.world, count(*) n from blk_priv.members m join blk_priv.rooms r on r.id = m.room where r.pub group by 1) x)) || blk_priv.inbox(u); end $$;
create function public.blk_enter(p_mode text, p_world text default null, p_code text default null, p_room uuid default null, p_look jsonb default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); r blk_priv.rooms; c text; begin
  if not public.hm_is_active() then raise exception 'not_member'; end if; perform blk_priv.clean();
  if length(p_look::text) > 400 then p_look := null; end if;
  delete from blk_priv.members where uid = u;
  if p_mode = 'code' then select * into r from blk_priv.rooms where code = btrim(p_code) for update;
  elsif p_mode = 'room' then select * into r from blk_priv.rooms x where id = p_room and (exists(select 1 from blk_priv.members m join public.hm_friends f on f.owner = u and f.friend = m.uid where m.room = x.id) or exists(select 1 from blk_priv.inv i where i.b = u and i.room = x.id)) for update;
  elsif p_world is null or p_world not in ('tower', 'coin', 'tag', 'build') then return '{"ok":false,"err":"bad"}';
  elsif p_mode = 'pub' then select * into r from blk_priv.rooms x where pub and world = p_world and (select count(*) from blk_priv.members m where m.room = x.id) between 1 and 7
      and not exists(select 1 from blk_priv.members m where m.room = x.id and blk_priv.blocked(u, m.uid)) order by (select count(*) from blk_priv.members m where m.room = x.id) desc limit 1 for update;
  end if;
  if r.id is null then
    if p_mode in ('code', 'room') then return '{"ok":false,"err":"no_room"}'; end if;
    perform pg_advisory_xact_lock(424243);
    loop c := lpad(floor(random()*10000)::int::text, 4, '0'); exit when not exists(select 1 from blk_priv.rooms where code = c); end loop;
    insert into blk_priv.rooms(code, world, pub, owner, host) values (c, p_world, p_mode = 'pub', u, u) returning * into r;
  elsif (select count(*) from blk_priv.members where room = r.id) >= 8 then return '{"ok":false,"err":"full"}'; end if;
  insert into blk_priv.members(uid, room, look) values (u, r.id, p_look); delete from blk_priv.inv where b = u and room = r.id;
  if not exists(select 1 from blk_priv.members where room = r.id and uid = r.host) then update blk_priv.rooms set host = u where id = r.id; end if;
  return blk_priv.view(r.id, u); end $$;
create function public.blk_beat(p_room uuid, p_look jsonb default null, p_relay boolean default false) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); begin
  update blk_priv.members set seen = now(), relay = coalesce(p_relay, false), look = case when p_look is null or length(p_look::text) > 400 then look else p_look end where uid = u and room = p_room;
  if not found or not public.hm_is_active() then return '{"ok":false,"err":"out"}'; end if;
  perform blk_priv.clean();
  update blk_priv.rooms r set host = (select uid from blk_priv.members where room = r.id order by at, uid limit 1) where id = p_room and not exists(select 1 from blk_priv.members where room = r.id and uid = r.host);
  return blk_priv.view(p_room, u); end $$;
create function public.blk_world(p_room uuid, p_world text) returns jsonb language plpgsql security definer set search_path='' as $$ begin
  if p_world not in ('tower', 'coin', 'tag', 'build') then return '{"ok":false,"err":"bad"}'; end if;
  update blk_priv.rooms set world = p_world where id = p_room and host = auth.uid() and exists(select 1 from blk_priv.members where room = p_room and uid = auth.uid());
  if not found then return '{"ok":false,"err":"host"}'; end if; return blk_priv.view(p_room, auth.uid()); end $$;
create function public.blk_leave() returns void language sql security definer set search_path='' as $$ delete from blk_priv.members where uid = auth.uid() $$;
create function public.blk_relay(p_room uuid, p_since bigint, p_msgs jsonb default '[]') returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); top bigint; begin
  if not public.blk_in('blk:' || p_room) then return '{"ok":false,"err":"out"}'; end if;
  if jsonb_typeof(p_msgs) = 'array' and jsonb_array_length(p_msgs) between 1 and 40 and length(p_msgs::text) < 60000 then insert into blk_priv.msgs(room, uid, m) select p_room, u, x from jsonb_array_elements(p_msgs) x; end if;
  select coalesce(max(id), 0) into top from blk_priv.msgs;
  if p_since < 0 then return jsonb_build_object('ok', true, 'since', top, 'msgs', '[]'::jsonb); end if;
  return jsonb_build_object('ok', true, 'since', greatest(top, p_since), 'msgs', (select coalesce(jsonb_agg(m || jsonb_build_object('id', uid) order by id), '[]') from blk_priv.msgs where room = p_room and id > p_since and id <= top and uid <> u)); end $$;
create function public.blk_invite(p_user uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); r blk_priv.rooms; d uuid; t timestamptz; w text; begin
  if not public.hm_is_active() or not public.hm_is_friend(p_user) or blk_priv.blocked(u, p_user) then return '{"ok":false,"err":"friend"}'; end if;
  select x.* into r from blk_priv.rooms x join blk_priv.members m on m.room = x.id where m.uid = u; if r.id is null then return '{"ok":false,"err":"out"}'; end if;
  select told into t from blk_priv.inv where a = u and b = p_user;
  insert into blk_priv.inv(a, b, room) values (u, p_user, r.id) on conflict (a, b) do update set room = excluded.room, at = now();
  if t is null or t < now() - interval '2 minutes' then
    w := case r.world when 'tower' then '점프 타워' when 'coin' then '코인 섬' when 'tag' then '술래잡기' else '블록 마을' end;
    d := public.hm_dm(p_user); if not public.hm_can_send(d) then return '{"ok":false,"err":"friend"}'; end if;
    insert into public.hm_messages(room_id, sender, body) values (d, u, '🧱 해피 블록 월드에서 같이 놀자! ' || w || ' · 방 번호 ' || r.code || E'\n해피뮤직 → 게임 → 해피 블록 월드');
    update blk_priv.inv set told = now() where a = u and b = p_user; end if;
  return '{"ok":true}'; end $$;
create function public.blk_req(p_user uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); begin
  if not public.hm_is_active() or p_user = u then return '{"ok":false,"err":"bad"}'; end if;
  if public.hm_is_friend(p_user) then return '{"ok":true,"st":"friend"}'; end if;
  if not exists(select 1 from blk_priv.members x join blk_priv.members y on y.room = x.room where x.uid = u and y.uid = p_user) then return '{"ok":false,"err":"far"}'; end if;
  if blk_priv.blocked(u, p_user) then return '{"ok":true,"st":"sent"}'; end if;
  if exists(select 1 from blk_priv.freq where a = p_user and b = u) then perform public.hm_link(u, p_user); delete from blk_priv.freq where (a = u and b = p_user) or (a = p_user and b = u); return '{"ok":true,"st":"friend"}'; end if;
  insert into blk_priv.freq(a, b) values (u, p_user) on conflict do nothing; return '{"ok":true,"st":"sent"}'; end $$;
create function public.blk_ans(p_user uuid, p_yes boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid := auth.uid(); begin
  if not public.hm_is_active() then return '{"ok":false,"err":"bad"}'; end if;
  delete from blk_priv.freq where a = p_user and b = u; if not found then return '{"ok":false,"err":"old"}'; end if;
  if p_yes and not blk_priv.blocked(u, p_user) then perform public.hm_link(u, p_user); delete from blk_priv.freq where a = u and b = p_user; end if; return '{"ok":true}'; end $$;
revoke all on all functions in schema blk_priv from public, anon, authenticated;
do $$ declare f text; begin foreach f in array array['blk_in(text)','blk_home()','blk_enter(text,text,text,uuid,jsonb)','blk_beat(uuid,jsonb,boolean)','blk_world(uuid,text)','blk_leave()','blk_relay(uuid,bigint,jsonb)','blk_invite(uuid)','blk_req(uuid)','blk_ans(uuid,boolean)'] loop
  execute 'revoke all on function public.'||f||' from public, anon'; execute 'grant execute on function public.'||f||' to authenticated'; end loop; end $$;
create policy blk_rt_read on realtime.messages for select to authenticated using (extension = 'broadcast' and public.blk_in((select realtime.topic())));
create policy blk_rt_send on realtime.messages for insert to authenticated with check (extension = 'broadcast' and public.blk_in((select realtime.topic())));
