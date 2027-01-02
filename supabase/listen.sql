-- 친구랑 같이 듣기: 방마다 '지금 듣는 곡' 한 줄만 보관. 곡 정보(d)는 앱이 암호화한 글자. 노래 파일은 오가지 않음
create table if not exists public.hm_listen(
  room_id uuid primary key references public.hm_rooms(id) on delete cascade,
  host uuid not null references public.hm_profiles(id) on delete cascade,
  d text not null check (length(d) between 1 and 2500),
  pos real not null default 0,
  playing boolean not null default false,
  at timestamptz not null default now()
);
create table if not exists public.hm_listen_in(
  room_id uuid not null references public.hm_listen(room_id) on delete cascade,
  user_id uuid not null references public.hm_profiles(id) on delete cascade,
  has boolean not null default false,
  seen timestamptz not null default now(),
  primary key(room_id, user_id)
);
create index if not exists hm_listen_host on public.hm_listen(host);
create index if not exists hm_listen_in_user on public.hm_listen_in(user_id);
alter table public.hm_listen enable row level security;
alter table public.hm_listen_in enable row level security;
revoke all on public.hm_listen, public.hm_listen_in from anon, authenticated;

create or replace function public.hm_listen_do(p_room uuid, p_op text, p_d text default null, p_pos real default 0, p_play boolean default false, p_has boolean default false)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare uid uuid := auth.uid(); l hm_listen; begin
  if uid is null or not hm_in_room(p_room) or not hm_can_send(p_room) then raise exception 'not_allowed'; end if;
  if not exists(select 1 from hm_rooms where id = p_room and kind in ('dm', 'group')) then raise exception 'not_allowed'; end if;
  if p_op not in ('start', 'set', 'get', 'end') then raise exception 'bad_op'; end if;
  select * into l from hm_listen where room_id = p_room for update;
  if found and l.at < now() - interval '60 seconds' then delete from hm_listen where room_id = p_room; l := null; end if;

  if p_op = 'end' then
    if l.host = uid then delete from hm_listen where room_id = p_room; else delete from hm_listen_in where room_id = p_room and user_id = uid; end if;
    return jsonb_build_object('on', false);
  elsif p_op in ('start', 'set') then
    if l.host is not null and l.host <> uid then return jsonb_build_object('on', false, 'busy', true); end if;
    if p_op = 'set' and l.host is null then return jsonb_build_object('on', false); end if;
    if p_d is null or length(p_d) not between 1 and 2500 or not coalesce(p_pos between 0 and 86400, false) then raise exception 'bad_data'; end if;
    insert into hm_listen(room_id, host, d, pos, playing, at) values (p_room, uid, p_d, p_pos, coalesce(p_play, false), clock_timestamp())
      on conflict (room_id) do update set d = excluded.d, pos = excluded.pos, playing = excluded.playing, at = excluded.at where hm_listen.host = uid;
    if not found then return jsonb_build_object('on', false, 'busy', true); end if;
  else
    if l.host is null then return jsonb_build_object('on', false); end if;
    if l.host <> uid then insert into hm_listen_in(room_id, user_id, has) values (p_room, uid, coalesce(p_has, false)) on conflict (room_id, user_id) do update set has = excluded.has, seen = now(); end if;
  end if;
  select * into l from hm_listen where room_id = p_room;
  return jsonb_build_object('on', true, 'host', l.host, 'd', l.d, 'play', l.playing,
    'pos', l.pos + case when l.playing then extract(epoch from clock_timestamp() - l.at) else 0 end,
    'in', (select coalesce(jsonb_agg(jsonb_build_object('n', p.nick, 'h', i.has) order by p.nick), '[]') from hm_listen_in i join hm_profiles p on p.id = i.user_id where i.room_id = p_room and i.seen > now() - interval '20 seconds'));
end $$;
revoke all on function public.hm_listen_do(uuid, text, text, real, boolean, boolean) from public, anon;
grant execute on function public.hm_listen_do(uuid, text, text, real, boolean, boolean) to authenticated;
