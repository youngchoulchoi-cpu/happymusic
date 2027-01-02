-- 장보기 목록 같이 쓰기: 해피톡 대화방마다 목록 하나. 물건 이름(t)은 앱이 암호화한 글자
create table if not exists public.hm_shop(
  id bigint generated always as identity primary key,
  room_id uuid not null references public.hm_rooms(id) on delete cascade,
  by uuid not null references public.hm_profiles(id) on delete cascade,
  t text not null check (length(t) between 1 and 1200),
  done boolean not null default false,
  at timestamptz not null default now()
);
create index if not exists hm_shop_room on public.hm_shop(room_id, id);
create index if not exists hm_shop_by on public.hm_shop(by);
alter table public.hm_shop enable row level security;
revoke all on public.hm_shop from anon, authenticated;

create or replace function public.hm_shop_do(p_room uuid, p_op text, p_id bigint default null, p_t text default null, p_done boolean default false)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare uid uuid := auth.uid(); begin
  if uid is null or not hm_in_room(p_room) then raise exception 'not_allowed'; end if;
  if p_op <> 'list' and not hm_can_send(p_room) then raise exception 'not_allowed'; end if;
  if p_op = 'add' then
    if p_t is null or length(p_t) not between 1 and 1200 then raise exception 'bad_data'; end if;
    perform pg_advisory_xact_lock(hashtext('shop' || p_room::text));
    if (select count(*) from hm_shop where room_id = p_room) >= 200 then raise exception 'shop_full'; end if;
    insert into hm_shop(room_id, by, t) values (p_room, uid, p_t);
  elsif p_op = 'done' then update hm_shop set done = coalesce(p_done, false) where id = p_id and room_id = p_room;
  elsif p_op = 'del' then delete from hm_shop where id = p_id and room_id = p_room;
  elsif p_op = 'clear' then delete from hm_shop where room_id = p_room and done;
  elsif p_op <> 'list' then raise exception 'bad_op'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', s.id, 't', s.t, 'd', s.done, 'by', s.by) order by s.done, s.id), '[]') from hm_shop s where s.room_id = p_room);
end $$;
revoke all on function public.hm_shop_do(uuid, text, bigint, text, boolean) from public, anon;
grant execute on function public.hm_shop_do(uuid, text, bigint, text, boolean) to authenticated;
