-- 대화 암호화(방 열쇠를 기기마다 따로 감싸 보관) + 웹 해피톡(49초 QR → 앱에서 숫자 입력 → 웹 한 창만 열림)
-- 서버에는 감싼 열쇠와 암호문만 있음. 1:1·단톡방 글자만 대상이고 파일, 나와의 채팅, 안내 글은 그대로
-- 1) 표
create table public.hm_dev(id uuid primary key, uid uuid not null references public.hm_profiles(id) on delete cascade, pub text not null check (pub ~ '^[A-Za-z0-9_-]{87}$'),
  kind text not null check (kind in ('app','pc','web')), at timestamptz not null default now(), seen timestamptz not null default now());
create index on public.hm_dev(uid);
create table public.hm_rk(room uuid not null references public.hm_rooms(id) on delete cascade, v int not null, dev uuid not null references public.hm_dev(id) on delete cascade,
  w text not null check (char_length(w) between 100 and 400), primary key(room, v, dev));
create index on public.hm_rk(dev);
alter table public.hm_dev enable row level security; alter table public.hm_rk enable row level security;
revoke all on public.hm_dev, public.hm_rk from public, anon, authenticated;
alter table public.hm_rooms add column kv int not null default 0, add column kold boolean not null default true;  -- 지금 열쇠 번호, 사람이 바뀌어 새 열쇠가 필요한지
alter table public.hm_room_members add column kv0 int not null default 0;                                       -- 들어온 뒤의 열쇠만 받음
do $$ declare c text; begin select conname into c from pg_constraint where conrelid = 'public.hm_messages'::regclass and contype = 'c' and pg_get_constraintdef(oid) ~ 'char_length\(body\)';
  execute 'alter table public.hm_messages drop constraint ' || quote_ident(c); end $$;
alter table public.hm_messages add constraint hm_messages_body_len check (char_length(body) <= case when body like '🔒%' then 24000 else 4000 end);

-- 사람이 들어오거나 나가면 다음 메시지부터 새 열쇠
create or replace function public.hm_kold() returns trigger language plpgsql security definer set search_path = public as $$ begin
  if tg_op = 'INSERT' then new.kv0 := coalesce((select kv + 1 from hm_rooms where id = new.room_id), 1); update hm_rooms set kold = true where id = new.room_id; return new; end if;
  update hm_rooms set kold = true where id = old.room_id; return old; end $$;
create trigger hm_kold before insert or delete on public.hm_room_members for each row execute function public.hm_kold();

-- 2) 열쇠
create or replace function public.hm_dev_live(u uuid) returns setof public.hm_dev language sql stable security definer set search_path = public as $$
  select * from hm_dev where uid = u and seen > now() - interval '90 days' $$;
create or replace function public.hm_dev_set(p_id uuid, p_pub text, p_kind text) returns boolean language plpgsql security definer set search_path = public as $$ begin
  if not hm_is_active() or p_kind not in ('app','pc') then raise exception 'not_allowed'; end if;
  if exists(select 1 from hm_dev where id = p_id and (uid <> auth.uid() or pub <> p_pub)) then return false; end if;
  insert into hm_dev(id, uid, pub, kind) values (p_id, auth.uid(), p_pub, p_kind) on conflict (id) do update set seen = now();
  delete from hm_dev where id in (select id from hm_dev where uid = auth.uid() and kind <> 'web' order by seen desc offset 8); return true; end $$;
-- 내 기기가 가진 열쇠 + 내가 대신 감싸 줄 수 있는 빠진 기기
create or replace function public.hm_keys(p_dev uuid) returns jsonb language plpgsql security definer set search_path = public as $$ begin
  if not hm_is_active() or not exists(select 1 from hm_dev where id = p_dev and uid = auth.uid()) then return '{"ok":false}'; end if;
  update hm_dev set seen = now() where id = p_dev;
  return jsonb_build_object('ok', true,
    'keys', (select coalesce(jsonb_agg(jsonb_build_object('r', k.room, 'v', k.v, 'w', k.w)), '[]') from hm_rk k join hm_room_members m on m.room_id = k.room and m.user_id = auth.uid() and k.v >= m.kv0 where k.dev = p_dev),
    'need', (select coalesce(jsonb_agg(jsonb_build_object('r', x.room, 'v', x.v, 'd', x.id, 'p', x.pub)), '[]') from (select k.room, k.v, d.id, d.pub from hm_rk k join hm_room_members me on me.room_id = k.room and me.user_id = auth.uid()
        join hm_room_members m on m.room_id = k.room and k.v >= m.kv0 join hm_dev d on d.uid = m.user_id and d.seen > now() - interval '90 days'
        where k.dev = p_dev and not exists(select 1 from hm_rk q where q.room = k.room and q.v = k.v and q.dev = d.id) order by k.v desc limit 200) x)); end $$;
-- 보내기 전: 지금 열쇠 번호와 받을 기기. ok 는 모두가 암호화되는 기기를 가졌는지
create or replace function public.hm_room_devs(p_room uuid) returns jsonb language plpgsql stable security definer set search_path = public as $$ declare r hm_rooms; begin
  if not hm_in_room(p_room) then raise exception 'not_allowed'; end if; select * into r from hm_rooms where id = p_room;
  return jsonb_build_object('kv', r.kv, 'old', r.kold or r.kv = 0, 'ok', r.kind in ('dm','group') and not exists(select 1 from hm_room_members m join hm_profiles p on p.id = m.user_id and p.status = 'active' where m.room_id = p_room and not exists(select 1 from hm_dev_live(m.user_id) d where d.kind <> 'web')),
    'devs', (select coalesce(jsonb_agg(jsonb_build_object('d', d.id, 'p', d.pub, 'h', exists(select 1 from hm_rk k where k.room = p_room and k.v = r.kv and k.dev = d.id))), '[]') from hm_room_members m cross join lateral hm_dev_live(m.user_id) d where m.room_id = p_room)); end $$;
create or replace function public.hm_key_put(p_room uuid, p_v int, p_new boolean, p_keys jsonb) returns boolean language plpgsql security definer set search_path = public as $$ declare r hm_rooms; begin
  if not hm_in_room(p_room) or jsonb_typeof(p_keys) <> 'array' or jsonb_array_length(p_keys) > 1000 then raise exception 'not_allowed'; end if;
  select * into r from hm_rooms where id = p_room for update;
  if r.kind not in ('dm','group') then raise exception 'not_allowed'; end if;
  if p_new then if p_v <> r.kv + 1 then return false; end if; update hm_rooms set kv = p_v, kold = false where id = p_room;
  elsif p_v < 1 or p_v > r.kv or not exists(select 1 from hm_rk k join hm_dev d on d.id = k.dev where k.room = p_room and k.v = p_v and d.uid = auth.uid()) then return false; end if;
  insert into hm_rk(room, v, dev, w) select p_room, p_v, d.id, x->>'w' from jsonb_array_elements(p_keys) x join hm_dev d on d.id = (x->>'d')::uuid join hm_room_members m on m.room_id = p_room and m.user_id = d.uid and p_v >= m.kv0 on conflict do nothing;
  return true; end $$;

-- 알림에는 암호문 대신 안내만
create or replace function public.hm_push_job(p_id bigint, p_key text) returns json language plpgsql security definer set search_path = public as $$
declare m hm_messages; r hm_rooms; who text; begin
  delete from hm_priv.jobs where msg = p_id and key = p_key; if not found then return null; end if;
  select * into m from hm_messages where id = p_id; if not found or m.deleted then return null; end if;
  select * into r from hm_rooms where id = m.room_id; if r.kind not in ('dm', 'group') then return null; end if;
  select nick into who from hm_profiles where id = m.sender;
  return json_build_object('room', r.id,
    'title', case when r.kind = 'group' then coalesce(r.name, '단톡방') || case when m.sys then '' else ' · ' || coalesce(who, '') end else coalesce(who, '해피톡') end,
    'body', case when m.body like '🔒%' || chr(8291) || '%' then '🔒 새 메시지가 왔어요' else left(coalesce(m.body, '📎 ' || m.file_name, '새 메시지'), 200) end,
    'to', (select coalesce(json_agg(json_build_object('u', p.user_id, 't', p.token)), '[]') from hm_room_members g join hm_profiles q on q.id = g.user_id and q.status = 'active' join hm_push p on p.user_id = g.user_id
           where g.room_id = r.id and g.user_id is distinct from m.sender and g.since < m.id)); end $$;

-- 3) 웹 해피톡
create table web_priv.tk_req(ch text primary key, th text not null unique references web_priv.sessions(th) on delete cascade, kh text not null, num int not null, pub text not null check (pub ~ '^[A-Za-z0-9_-]{87}$'), exp timestamptz not null);
create table web_priv.tk_ses(th text primary key references web_priv.sessions(th) on delete cascade, kh text not null, talk uuid not null references public.hm_profiles(id) on delete cascade, dev uuid not null, at timestamptz not null default now(), seen timestamptz not null default now());
create table web_priv.tk_no(uid uuid primary key references public.hm_profiles(id) on delete cascade);   -- 웹에서 내 해피톡 열기를 끈 사람
create table web_priv.tk_try(k text not null, at timestamptz not null default now()); create index on web_priv.tk_try(k, at);
alter table web_priv.tk_req enable row level security; alter table web_priv.tk_ses enable row level security; alter table web_priv.tk_no enable row level security; alter table web_priv.tk_try enable row level security;
revoke all on web_priv.tk_req, web_priv.tk_ses, web_priv.tk_no, web_priv.tk_try from public, anon, authenticated;
create or replace function web_priv.tk_gone() returns trigger language plpgsql security definer set search_path = '' as $$ begin delete from public.hm_dev where id = old.dev; return null; end $$;
create trigger tk_gone after delete on web_priv.tk_ses for each row execute function web_priv.tk_gone();
create or replace function web_priv.tk_slow(p_k text, p_n int) returns boolean language plpgsql security definer set search_path = '' as $$ begin
  delete from web_priv.tk_try where at < now() - interval '1 hour'; if (select count(*) from web_priv.tk_try where k = p_k and at > now() - interval '10 minutes') >= p_n then return true; end if;
  insert into web_priv.tk_try(k) values (p_k); return false; end $$;

-- 웹: 49초짜리 QR
create or replace function public.web_tk_new(p_token text, p_kh text, p_pub text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c text := encode(extensions.gen_random_bytes(20), 'hex'); n int := 10 + (('x' || encode(extensions.gen_random_bytes(4), 'hex'))::bit(32)::bigint % 90)::int; u uuid := pk_priv.web_uid(p_token); begin
  if u is null then return '{"ok":false,"err":"out"}'; end if;
  if exists(select 1 from hm_priv.conf where k = 'web_off') then return '{"ok":false,"err":"off"}'; end if;
  if p_kh !~ '^[0-9a-f]{64}$' or p_pub !~ '^[A-Za-z0-9_-]{87}$' then return '{"ok":false,"err":"bad"}'; end if;
  if web_priv.tk_slow('n' || u, 20) then return '{"ok":false,"err":"slow"}'; end if;
  delete from web_priv.tk_req where exp < now() or th = web_priv.th(p_token);
  insert into web_priv.tk_req values (web_priv.th(c), web_priv.th(p_token), p_kh, n, p_pub, now() + interval '49 seconds');
  return jsonb_build_object('ok', true, 'code', c, 'num', n, 'sec', 49); end $$;
-- 앱: 누가 열려고 하는지 (숫자는 알려 주지 않음. 직접 보고 넣어야 함)
create or replace function public.web_tk_see(p_code text) returns jsonb language plpgsql security definer set search_path = '' as $$ declare r jsonb; begin
  if not public.hm_is_active() then return '{"ok":false,"err":"member"}'; end if;
  if exists(select 1 from hm_priv.conf where k = 'web_off') then return '{"ok":false,"err":"off"}'; end if;
  if exists(select 1 from web_priv.tk_no where uid = auth.uid()) then return '{"ok":false,"err":"no"}'; end if;
  select jsonb_build_object('ok', true, 'web', u.uname, 'pub', q.pub, 'sec', ceil(extract(epoch from q.exp - now()))) into r from web_priv.tk_req q join web_priv.sessions s on s.th = q.th and s.exp > now() join web_priv.users u on u.id = s.uid where q.ch = web_priv.th(p_code) and q.exp > now();
  return coalesce(r, '{"ok":false,"err":"old"}'); end $$;
-- 앱: 숫자가 맞으면 그 웹 창 하나만 열림. 틀리면 QR 도 못 쓰게 됨. p_keys = 웹 창 열쇠로 감싼 방 열쇠들
create or replace function public.web_tk_ok(p_code text, p_num int, p_keys jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$ declare q web_priv.tk_req; d uuid := gen_random_uuid(); me uuid := auth.uid(); begin
  if not public.hm_is_active() or exists(select 1 from web_priv.tk_no where uid = me) or exists(select 1 from hm_priv.conf where k = 'web_off') then return '{"ok":false,"err":"no"}'; end if;
  if web_priv.tk_slow('a' || me, 15) then return '{"ok":false,"err":"slow"}'; end if;
  delete from web_priv.tk_req where ch = web_priv.th(p_code) and exp > now() returning * into q;
  if q.ch is null or not exists(select 1 from web_priv.sessions where th = q.th and exp > now()) then return '{"ok":false,"err":"old"}'; end if;
  if q.num <> coalesce(p_num, 0) then return '{"ok":false,"err":"num"}'; end if;
  if jsonb_typeof(p_keys) <> 'array' or jsonb_array_length(p_keys) > 2000 then return '{"ok":false,"err":"bad"}'; end if;
  delete from web_priv.tk_ses where th = q.th or seen < now() - interval '10 minutes' or at < now() - interval '12 hours';
  insert into public.hm_dev(id, uid, pub, kind) values (d, me, q.pub, 'web');
  insert into web_priv.tk_ses(th, kh, talk, dev) values (q.th, q.kh, me, d);
  insert into public.hm_rk(room, v, dev, w) select (x->>'r')::uuid, (x->>'v')::int, d, x->>'w' from jsonb_array_elements(p_keys) x join public.hm_room_members m on m.room_id = (x->>'r')::uuid and m.user_id = me and (x->>'v')::int >= m.kv0 join public.hm_rooms r on r.id = m.room_id and (x->>'v')::int <= r.kv on conflict do nothing;
  return '{"ok":true}'; end $$;
-- 앱: 켜고 끄기, 모두 끊기. 관리자는 전체 끄기
create or replace function public.hm_web_set(p_on boolean default null, p_cut boolean default false, p_all boolean default null) returns jsonb language plpgsql security definer set search_path = '' as $$ declare me uuid := auth.uid(); begin
  if not public.hm_is_active() then raise exception 'not_allowed'; end if;
  if p_on then delete from web_priv.tk_no where uid = me; elsif p_on = false then insert into web_priv.tk_no values (me) on conflict do nothing; end if;
  if p_cut or p_on = false then delete from web_priv.tk_ses where talk = me; end if;
  if p_all is not null then if not public.hm_is_admin() then raise exception 'not_allowed'; end if;
    if p_all then delete from hm_priv.conf where k = 'web_off'; else insert into hm_priv.conf values ('web_off', '1') on conflict do nothing; delete from web_priv.tk_ses where true; end if; end if;
  return jsonb_build_object('on', not exists(select 1 from web_priv.tk_no where uid = me), 'all', not exists(select 1 from hm_priv.conf where k = 'web_off'),
    'n', (select count(*) from web_priv.tk_ses where talk = me and seen > now() - interval '10 minutes' and at > now() - interval '12 hours')); end $$;
-- 웹: 정해진 기능만. 로그인 표 + 이 창만 아는 비밀(p_sk)이 둘 다 맞아야 하고, 10분 동안 소식이 없거나 12시간이 지나면 끊김
create or replace function public.web_tk(p_token text, p_sk text, p_fn text, p_args jsonb default '{}') returns jsonb language plpgsql security definer set search_path = '' as $$
declare s web_priv.tk_ses; h public.hm_profiles; a jsonb := coalesce(p_args, '{}'); r jsonb; rm uuid; m public.hm_messages; us uuid[]; begin
  if pk_priv.web_uid(p_token) is null then return '{"ok":false,"err":"out"}'; end if;
  select * into s from web_priv.tk_ses where th = web_priv.th(p_token) and kh = web_priv.th(p_sk);
  if s.th is null then return '{"ok":false,"err":"link"}'; end if;
  select * into h from public.hm_profiles where id = s.talk and status = 'active';
  if p_fn = 'bye' or h.id is null or s.seen < now() - interval '10 minutes' or s.at < now() - interval '12 hours' then delete from web_priv.tk_ses where th = s.th; return '{"ok":false,"err":"link"}'; end if;
  update web_priv.tk_ses set seen = now() where th = s.th and seen < now() - interval '20 seconds';
  perform set_config('request.jwt.claims', jsonb_build_object('sub', h.id, 'role', 'authenticated')::text, true), set_config('request.jwt.claim.sub', h.id::text, true);
  begin
    if p_fn in ('msgs','send') then rm := (a->>'room')::uuid; end if;
    if jsonb_typeof(a->'p_users') = 'array' then select array_agg(x::uuid) into us from jsonb_array_elements_text(a->'p_users') x; end if;
    case p_fn
      when 'hm_me' then r := jsonb_build_object('id', h.id, 'nick', h.nick, 'role', 'member', 'status', h.status, 'dev', s.dev);
      when 'hm_rooms' then select coalesce(jsonb_agg(to_jsonb(x)), '[]') into r from public.hm_rooms() x;
      when 'hm_people' then select coalesce(jsonb_agg(to_jsonb(x)), '[]') into r from public.hm_people() x;
      when 'hm_blocked' then select coalesce(jsonb_agg(to_jsonb(x)), '[]') into r from public.hm_blocked() x;
      when 'hm_touch' then perform public.hm_touch();
      when 'hm_self' then r := to_jsonb(public.hm_self());
      when 'hm_my_code' then r := to_jsonb(public.hm_my_code(false));
      when 'hm_dm' then r := to_jsonb(public.hm_dm((a->>'p_other')::uuid));
      when 'hm_friend_add' then r := to_jsonb(public.hm_friend_add(a->>'p_code'));
      when 'hm_group_new' then r := to_jsonb(public.hm_group_new(a->>'p_name', us));
      when 'hm_group_invite' then r := to_jsonb(public.hm_group_invite((a->>'p_room')::uuid, us));
      when 'hm_group_name' then perform public.hm_group_name((a->>'p_room')::uuid, a->>'p_name');
      when 'hm_leave' then perform public.hm_leave((a->>'p_room')::uuid);
      when 'hm_keys' then r := public.hm_keys(s.dev);
      when 'hm_room_devs' then r := public.hm_room_devs((a->>'p_room')::uuid);
      when 'hm_key_put' then r := to_jsonb(public.hm_key_put((a->>'p_room')::uuid, (a->>'p_v')::int, (a->>'p_new')::boolean, a->'p_keys'));
      when 'hm_delete_message' then select * into m from public.hm_messages where id = (a->>'p_id')::bigint;
        if m.sender is distinct from h.id then raise exception 'not_allowed'; end if; perform public.hm_delete_message(m.id);
      when 'msgs' then
        if a ? 'gt' then select coalesce(jsonb_agg(to_jsonb(x) order by x.id), '[]') into r from (select * from public.hm_messages where room_id = rm and id > (a->>'gt')::bigint and public.hm_can_see(rm, id) order by id limit 200) x;
        else select coalesce(jsonb_agg(to_jsonb(x) order by x.id desc), '[]') into r from (select * from public.hm_messages where room_id = rm and id < coalesce((a->>'lt')::bigint, 9223372036854775807) and public.hm_can_see(rm, id) order by id desc limit 40) x; end if;
      when 'send' then if not public.hm_can_send(rm) then raise exception 'not_allowed'; end if;
        insert into public.hm_messages(room_id, sender, body) values (rm, h.id, a->>'body') returning * into m; r := jsonb_build_array(to_jsonb(m));
      else return '{"ok":false,"err":"fn"}';
    end case;
  exception when others then return jsonb_build_object('ok', false, 'err', 'db', 'm', left(sqlerrm, 120)); end;
  return jsonb_build_object('ok', true, 'r', r); end $$;

-- 4) 실행 권한
revoke all on function public.hm_kold(), public.hm_dev_live(uuid), public.hm_dev_set(uuid, text, text), public.hm_keys(uuid), public.hm_room_devs(uuid), public.hm_key_put(uuid, int, boolean, jsonb), web_priv.tk_gone(), web_priv.tk_slow(text, int),
  public.web_tk_new(text, text, text), public.web_tk_see(text), public.web_tk_ok(text, int, jsonb), public.hm_web_set(boolean, boolean, boolean), public.web_tk(text, text, text, jsonb) from public, anon, authenticated;
grant execute on function public.hm_dev_set(uuid, text, text), public.hm_keys(uuid), public.hm_room_devs(uuid), public.hm_key_put(uuid, int, boolean, jsonb), public.web_tk_see(text), public.web_tk_ok(text, int, jsonb), public.hm_web_set(boolean, boolean, boolean) to authenticated;
grant execute on function public.web_tk_new(text, text, text), public.web_tk(text, text, text, jsonb) to anon;
