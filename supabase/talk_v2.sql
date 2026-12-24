-- 해피톡 2: 카카오톡 방식 (나와의 채팅 · 친구 · 단톡방). schema.sql 다음에 실행. 기존 대화는 지우지 않음
-- 1) 표
create table public.hm_friends(
  owner uuid not null references public.hm_profiles(id) on delete cascade,
  friend uuid not null references public.hm_profiles(id) on delete cascade,
  created_at timestamptz not null default now(), primary key(owner, friend), check (owner <> friend));
create index on public.hm_friends(friend);
create table public.hm_blocks(
  owner uuid not null references public.hm_profiles(id) on delete cascade,
  target uuid not null references public.hm_profiles(id) on delete cascade,
  created_at timestamptz not null default now(), primary key(owner, target), check (owner <> target));
create index on public.hm_blocks(target);
create table public.hm_codes(user_id uuid primary key references public.hm_profiles(id) on delete cascade, code text not null unique);
create table public.hm_tries(user_id uuid not null, at timestamptz not null default now());
create index on public.hm_tries(user_id, at);
alter table public.hm_friends enable row level security;
alter table public.hm_blocks enable row level security;
alter table public.hm_codes enable row level security;
alter table public.hm_tries enable row level security;
revoke all on public.hm_friends, public.hm_blocks, public.hm_codes, public.hm_tries from anon, authenticated;

alter table public.hm_rooms drop constraint hm_rooms_kind_check;
alter table public.hm_rooms add constraint hm_rooms_kind_check check (kind in ('all','dm','self','group'));
alter table public.hm_rooms add column owner uuid references public.hm_profiles(id) on delete set null;
alter table public.hm_room_members add column since bigint not null default 0;   -- 들어오기 전 대화는 안 보임
alter table public.hm_room_members add column hid boolean not null default false; -- 1:1 방 나가기 (새 메시지가 오면 다시 보임)
create index if not exists hm_room_members_user on public.hm_room_members(user_id);
alter table public.hm_messages add column sys boolean not null default false;     -- "○○님이 들어왔어요" 같은 안내

-- 2) 도우미
create or replace function public.hm_is_friend(p uuid) returns boolean language sql stable security definer set search_path = public as $$
  select exists(select 1 from hm_friends where owner = auth.uid() and friend = p) $$;
create or replace function public.hm_can_see(r uuid, m bigint) returns boolean language sql stable security definer set search_path = public as $$
  select hm_is_active() and exists(select 1 from hm_room_members where room_id = r and user_id = auth.uid() and since < m) $$;
-- 보낼 수 있는지: 방에 있고, 1:1 이면 서로 차단하지 않았을 때
create or replace function public.hm_can_send(r uuid) returns boolean language sql stable security definer set search_path = public as $$
  select hm_in_room(r) and exists(select 1 from hm_rooms x where x.id = r and x.kind <> 'all')
   and not exists(select 1 from hm_rooms x join hm_room_members o on o.room_id = x.id and o.user_id <> auth.uid()
      join hm_blocks b on (b.owner = o.user_id and b.target = auth.uid()) or (b.owner = auth.uid() and b.target = o.user_id)
      where x.id = r and x.kind = 'dm') $$;
create or replace function public.hm_link(a uuid, b uuid) returns void language sql security definer set search_path = public as $$
  insert into hm_friends(owner, friend) select a, b where a <> b union all select b, a where a <> b on conflict do nothing $$;
create or replace function public.hm_say(r uuid, p text) returns void language sql security definer set search_path = public as $$
  insert into hm_messages(room_id, sender, body, sys) values (r, auth.uid(), p, true) $$;
create or replace function public.hm_self_of(u uuid) returns uuid language plpgsql security definer set search_path = public as $$
declare r uuid; begin
  insert into hm_rooms(kind, dm_key, owner) values ('self', 'self:' || u, u) on conflict (dm_key) do nothing;
  select id into r from hm_rooms where dm_key = 'self:' || u;
  insert into hm_room_members(room_id, user_id) values (r, u) on conflict do nothing; return r; end $$;

-- 3) 볼 수 있는 사람: 나와 친구뿐 (같은 단톡방 사람은 hm_people 로 이름만)
drop policy hm_profiles_read on public.hm_profiles;
create policy hm_profiles_read on public.hm_profiles for select to authenticated using (public.hm_is_active() and (id = auth.uid() or public.hm_is_friend(id)));
drop policy hm_messages_read on public.hm_messages;
create policy hm_messages_read on public.hm_messages for select to authenticated using (public.hm_can_see(room_id, id));
drop policy hm_messages_send on public.hm_messages;
create policy hm_messages_send on public.hm_messages for insert to authenticated
  with check (sender = auth.uid() and public.hm_can_send(room_id) and deleted = false and sys = false
              and (file_path is null or split_part(file_path, '/', 1) = room_id::text));
drop policy hm_files_upload on storage.objects;
create policy hm_files_upload on storage.objects for insert to authenticated
  with check (bucket_id = 'hm-files' and public.hm_can_send(((storage.foldername(name))[1])::uuid));

-- 새 메시지가 오면 나갔던 1:1 방이 다시 보이게
create or replace function public.hm_unhide() returns trigger language plpgsql security definer set search_path = public as $$
begin update hm_room_members set hid = false where room_id = new.room_id and hid; return null; end $$;
create trigger hm_unhide after insert on public.hm_messages for each row execute function public.hm_unhide();

create or replace function public.hm_people() returns table(id uuid, nick text, friend boolean, last_seen timestamptz, role text, status text)
language sql stable security definer set search_path = public as $$
  with r as (select room_id, since from hm_room_members where user_id = auth.uid()),
  s as (select auth.uid() u union select friend from hm_friends where owner = auth.uid()
        union select m.user_id from hm_room_members m join r using (room_id)
        union select g.sender from hm_messages g join r using (room_id) where g.id > r.since and g.sender is not null)
  select p.id, p.nick, hm_is_friend(p.id), case when p.id = auth.uid() or hm_is_friend(p.id) then p.last_seen end,
         case when p.id = auth.uid() then p.role else 'member' end, case when p.id = auth.uid() or hm_is_friend(p.id) then p.status else 'active' end
  from s join hm_profiles p on p.id = s.u where hm_is_active() $$;

-- 4) 친구
create or replace function public.hm_my_code(p_new boolean default false) returns text language plpgsql security definer set search_path = public as $$
declare c text; begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  if not p_new then select code into c from hm_codes where user_id = auth.uid(); if c is not null then return c; end if; end if;
  loop c := upper(substr(translate(encode(extensions.gen_random_bytes(12), 'base64'), '+/=01OIl', ''), 1, 8));
    exit when char_length(c) = 8 and not exists(select 1 from hm_codes where code = c); end loop;
  insert into hm_codes values (auth.uid(), c) on conflict (user_id) do update set code = excluded.code;
  return c; end $$;
create or replace function public.hm_friend_add(p_code text) returns json language plpgsql security definer set search_path = public as $$
declare o hm_profiles; me uuid := auth.uid(); begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  delete from hm_tries where at < now() - interval '1 day';
  if (select count(*) from hm_tries where user_id = me and at > now() - interval '1 hour') >= 20 then return '{"err":"slow"}'; end if;
  select p.* into o from hm_codes c join hm_profiles p on p.id = c.user_id where c.code = upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')) and p.status = 'active';
  if o.id is null or exists(select 1 from hm_blocks where owner = o.id and target = me) then insert into hm_tries values (me); return '{"err":"none"}'; end if;
  if o.id = me then return '{"err":"self"}'; end if;
  if hm_is_friend(o.id) then return json_build_object('err', 'already', 'id', o.id, 'nick', o.nick); end if;
  delete from hm_blocks where owner = me and target = o.id;
  perform hm_link(me, o.id);
  return json_build_object('id', o.id, 'nick', o.nick); end $$;
create or replace function public.hm_friend_del(p_user uuid) returns void language sql security definer set search_path = public as $$
  delete from hm_friends where (owner = auth.uid() and friend = p_user) or (owner = p_user and friend = auth.uid()) $$;
create or replace function public.hm_block(p_user uuid, p_on boolean default true) returns void language plpgsql security definer set search_path = public as $$
begin
  if not hm_is_active() or p_user = auth.uid() then raise exception 'not_allowed'; end if;
  if p_on then insert into hm_blocks(owner, target) select auth.uid(), id from hm_people() where id = p_user on conflict do nothing; perform hm_friend_del(p_user);
  else delete from hm_blocks where owner = auth.uid() and target = p_user; end if; end $$;
create or replace function public.hm_blocked() returns table(id uuid, nick text) language sql stable security definer set search_path = public as $$
  select p.id, p.nick from hm_blocks b join hm_profiles p on p.id = b.target where b.owner = auth.uid() and hm_is_active() order by p.nick $$;

-- 5) 대화방
create or replace function public.hm_self() returns uuid language plpgsql security definer set search_path = public as $$
begin if not hm_is_active() then raise exception 'not_allowed'; end if; return hm_self_of(auth.uid()); end $$;
create or replace function public.hm_dm(p_other uuid) returns uuid language plpgsql security definer set search_path = public as $$
declare uid uuid := auth.uid(); k text; r uuid; begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  if p_other = uid then return hm_self_of(uid); end if;
  if not exists(select 1 from hm_profiles where id = p_other and status = 'active') then raise exception 'bad_user'; end if;
  k := least(uid::text, p_other::text) || ':' || greatest(uid::text, p_other::text);
  select id into r from hm_rooms where dm_key = k;
  if not hm_is_friend(p_other) then raise exception 'not_friend'; end if;
  if r is null then insert into hm_rooms(kind, dm_key) values ('dm', k) on conflict (dm_key) do nothing;
    select id into r from hm_rooms where dm_key = k; end if;
  insert into hm_room_members(room_id, user_id) values (r, uid), (r, p_other) on conflict do nothing;
  update hm_room_members set hid = false where room_id = r and user_id = uid;
  return r; end $$;
create or replace function public.hm_nicks(p uuid[]) returns text language sql stable security definer set search_path = public as $$
  select string_agg(nick || '님', ', ' order by nick) from hm_profiles where id = any(p) $$;
create or replace function public.hm_group_new(p_name text, p_users uuid[]) returns uuid language plpgsql security definer set search_path = public as $$
declare r uuid; u uuid[]; begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  select array_agg(distinct f.friend) into u from hm_friends f join hm_profiles p on p.id = f.friend and p.status = 'active' where f.owner = auth.uid() and f.friend = any(p_users);
  if coalesce(array_length(u, 1), 0) = 0 then raise exception 'no_users'; end if;
  if array_length(u, 1) > 99 then raise exception 'too_many'; end if;
  if (select count(*) from hm_rooms where owner = auth.uid() and kind = 'group' and created_at > now() - interval '1 hour') >= 20 then raise exception 'rate limit'; end if;
  insert into hm_rooms(kind, name, owner) values ('group', nullif(left(trim(coalesce(p_name, '')), 30), ''), auth.uid()) returning id into r;
  insert into hm_room_members(room_id, user_id) select r, x from unnest(u || auth.uid()) x;
  perform hm_say(r, (select nick from hm_profiles where id = auth.uid()) || '님이 ' || hm_nicks(u) || '을 초대했어요');
  return r; end $$;
create or replace function public.hm_group_invite(p_room uuid, p_users uuid[]) returns int language plpgsql security definer set search_path = public as $$
declare u uuid[]; last bigint; begin
  if not hm_in_room(p_room) then raise exception 'not_allowed'; end if;
  perform 1 from hm_rooms where id = p_room and kind = 'group' for update; if not found then raise exception 'not_allowed'; end if;
  select array_agg(distinct f.friend) into u from hm_friends f join hm_profiles p on p.id = f.friend and p.status = 'active'
    where f.owner = auth.uid() and f.friend = any(p_users) and not exists(select 1 from hm_room_members m where m.room_id = p_room and m.user_id = f.friend);
  if u is null then return 0; end if;
  if (select count(*) from hm_room_members where room_id = p_room) + array_length(u, 1) > 100 then raise exception 'too_many'; end if;
  select coalesce(max(id), 0) into last from hm_messages where room_id = p_room;
  insert into hm_room_members(room_id, user_id, since) select p_room, x, last from unnest(u) x;
  perform hm_say(p_room, (select nick from hm_profiles where id = auth.uid()) || '님이 ' || hm_nicks(u) || '을 초대했어요');
  return array_length(u, 1); end $$;
create or replace function public.hm_group_name(p_room uuid, p_name text) returns void language plpgsql security definer set search_path = public as $$
begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  update hm_rooms set name = nullif(left(trim(coalesce(p_name, '')), 30), '') where id = p_room and kind = 'group' and owner = auth.uid();
  if not found then raise exception 'not_allowed'; end if; end $$;
create or replace function public.hm_group_kick(p_room uuid, p_user uuid) returns void language plpgsql security definer set search_path = public as $$
begin
  if not hm_is_active() or p_user = auth.uid() or not exists(select 1 from hm_rooms where id = p_room and kind = 'group' and owner = auth.uid()) then raise exception 'not_allowed'; end if;
  delete from hm_room_members where room_id = p_room and user_id = p_user;
  if found then perform hm_say(p_room, hm_nicks(array[p_user]) || '을 내보냈어요'); end if; end $$;
create or replace function public.hm_leave(p_room uuid) returns void language plpgsql security definer set search_path = public as $$
declare k text; o uuid; nx uuid; begin
  if not hm_in_room(p_room) then raise exception 'not_allowed'; end if;
  select kind, owner into k, o from hm_rooms where id = p_room for update;
  if k = 'dm' then update hm_room_members set hid = true, since = (select coalesce(max(id), 0) from hm_messages where room_id = p_room) where room_id = p_room and user_id = auth.uid(); return; end if;
  if k <> 'group' then raise exception 'not_allowed'; end if;
  perform hm_say(p_room, hm_nicks(array[auth.uid()]) || '이 나갔어요');
  delete from hm_room_members where room_id = p_room and user_id = auth.uid();
  select user_id into nx from hm_room_members where room_id = p_room order by since, user_id limit 1;
  if nx is null then delete from hm_rooms where id = p_room;
  elsif o is null or o = auth.uid() then update hm_rooms set owner = nx where id = p_room; end if; end $$;

drop function public.hm_rooms();
create function public.hm_rooms() returns table(id uuid, kind text, name text, peer uuid, peer_nick text, last_id bigint, last_body text, last_file text, last_sender uuid, last_at timestamptz, last_sys boolean, owner uuid, n int, users uuid[])
language sql stable security definer set search_path = public as $$
  select r.id, r.kind, r.name, p.id,
         case r.kind when 'group' then coalesce(r.name, g.names, '단톡방') when 'self' then '나와의 채팅' else p.nick end,
         m.id, case when m.deleted then null else m.body end, m.file_name, m.sender, coalesce(m.created_at, r.created_at), coalesce(m.sys, false), r.owner, g.n, g.users
  from hm_rooms r
  join hm_room_members me on me.room_id = r.id and me.user_id = auth.uid() and not me.hid
  left join lateral (select count(*)::int n, (array_agg(q.id order by (q.id = auth.uid()), q.nick)) users, left(string_agg(q.nick, ', ' order by q.nick) filter (where q.id <> auth.uid()), 40) names
     from hm_room_members gm join hm_profiles q on q.id = gm.user_id where gm.room_id = r.id) g on true
  left join lateral (select pm.user_id from hm_room_members pm where pm.room_id = r.id and pm.user_id <> auth.uid() and r.kind = 'dm' limit 1) o on true
  left join hm_profiles p on p.id = o.user_id
  left join lateral (select * from hm_messages mm where mm.room_id = r.id and mm.id > me.since order by mm.id desc limit 1) m on true
  where hm_is_active() and r.kind <> 'all'
  order by (r.kind = 'self') desc, coalesce(m.created_at, r.created_at) desc $$;

-- 6) 기존 함수 손보기: 가입하면 전체 채팅 대신 나와의 채팅, 초대한 사람과 친구
create or replace function public.hm_join(p_nick text, p_code text default null) returns json language plpgsql security definer set search_path = public as $$
declare uid uuid := auth.uid(); inv hm_invites; me hm_profiles; is_first boolean; begin
  if uid is null then raise exception 'not_signed_in'; end if;
  select * into me from hm_profiles where id = uid; if found then return row_to_json(me); end if;
  p_nick := nullif(trim(coalesce(p_nick, '')), '');
  if p_nick is null or char_length(p_nick) > 20 then raise exception 'bad_nick'; end if;
  perform pg_advisory_xact_lock(424242);
  is_first := not exists(select 1 from hm_profiles where role = 'admin');
  if not is_first then
    select * into inv from hm_invites where code = upper(trim(coalesce(p_code, ''))) and not revoked and (expires_at is null or expires_at > now()) and uses < max_uses for update;
    if not found then raise exception 'invalid_invite'; end if;
    update hm_invites set uses = uses + 1 where code = inv.code; end if;
  insert into hm_profiles(id, nick, role, invited_by) values (uid, p_nick, case when is_first then 'admin' else 'member' end, inv.created_by) returning * into me;
  perform hm_self_of(uid);
  if inv.created_by is not null then perform hm_link(uid, inv.created_by); end if;
  return row_to_json(me); end $$;
-- 관리자라도 들어가 있지 않은 방의 메시지는 못 지움
create or replace function public.hm_delete_message(p_id bigint) returns text language plpgsql security definer set search_path = public as $$
declare m hm_messages; begin
  select * into m from hm_messages where id = p_id;
  if not found or not hm_can_see(m.room_id, m.id) or m.sys then raise exception 'not_allowed'; end if;
  if not (m.sender = auth.uid() or hm_is_admin()) then raise exception 'not_allowed'; end if;
  update hm_messages set deleted = true, body = null where id = p_id; return m.file_path; end $$;
drop policy hm_files_delete on storage.objects;
create policy hm_files_delete on storage.objects for delete to authenticated
  using (bucket_id = 'hm-files' and (owner_id = auth.uid()::text or (public.hm_is_admin() and public.hm_in_room(((storage.foldername(name))[1])::uuid))));
create or replace function public.hm_admin_people() returns table(id uuid, nick text, role text, status text, last_seen timestamptz, created_at timestamptz) language plpgsql stable security definer set search_path = public as $$
begin if not hm_is_admin() then raise exception 'not_allowed'; end if;
  return query select p.id, p.nick, p.role, p.status, p.last_seen, p.created_at from hm_profiles p order by p.created_at; end $$;

-- 7) 옮기기: 1:1 방이 있던 사람·초대한 사람은 친구로, 전체 채팅은 모두 나가기(대화는 서버에 남겨 둠), 나와의 채팅 만들기
select public.hm_link(a.user_id, b.user_id) from public.hm_rooms r join public.hm_room_members a on a.room_id = r.id join public.hm_room_members b on b.room_id = r.id and a.user_id < b.user_id where r.kind = 'dm';
select public.hm_link(id, invited_by) from public.hm_profiles p where invited_by is not null and exists(select 1 from public.hm_profiles q where q.id = p.invited_by);
delete from public.hm_room_members where room_id in (select id from public.hm_rooms where kind = 'all');
select public.hm_self_of(id) from public.hm_profiles;

-- 8) 실행 권한: 로그인한 사람만, 안쪽 도우미는 아무도 직접 못 부름
revoke execute on function public.hm_is_friend(uuid), public.hm_can_see(uuid, bigint), public.hm_can_send(uuid), public.hm_link(uuid, uuid), public.hm_say(uuid, text), public.hm_self_of(uuid), public.hm_unhide(), public.hm_people(), public.hm_my_code(boolean), public.hm_friend_add(text), public.hm_friend_del(uuid), public.hm_block(uuid, boolean), public.hm_blocked(), public.hm_self(), public.hm_nicks(uuid[]), public.hm_group_new(text, uuid[]), public.hm_group_invite(uuid, uuid[]), public.hm_group_name(uuid, text), public.hm_group_kick(uuid, uuid), public.hm_leave(uuid), public.hm_rooms(), public.hm_admin_people() from public, anon, authenticated;
grant execute on function public.hm_is_friend(uuid), public.hm_can_see(uuid, bigint), public.hm_can_send(uuid), public.hm_people(), public.hm_my_code(boolean), public.hm_friend_add(text), public.hm_friend_del(uuid), public.hm_block(uuid, boolean), public.hm_blocked(), public.hm_self(), public.hm_group_new(text, uuid[]), public.hm_group_invite(uuid, uuid[]), public.hm_group_name(uuid, text), public.hm_group_kick(uuid, uuid), public.hm_leave(uuid), public.hm_rooms(), public.hm_admin_people() to authenticated;
