-- 패스키 로그인: 해피톡(talk)과 웹(web) 계정이 같이 쓰는 저장소. 비밀 열쇠는 사용자 기기에만 있고 여기에는 공개 열쇠만 둠
create schema if not exists pk_priv;
revoke all on schema pk_priv from public, anon, authenticated;

create table if not exists pk_priv.conf(k text primary key, v text not null);
insert into pk_priv.conf values ('hmac', encode(extensions.gen_random_bytes(32),'hex')) on conflict do nothing;

create table if not exists pk_priv.who(
  handle text primary key,
  talk uuid unique references auth.users(id) on delete cascade,
  web uuid unique references web_priv.users(id) on delete cascade,
  check (num_nonnulls(talk, web) = 1));
create table if not exists pk_priv.creds(
  id text primary key check (length(id) <= 1400),
  handle text not null references pk_priv.who(handle) on delete cascade,
  pub text not null check (length(pub) <= 4000),
  counter bigint not null default 0,
  transports text[] not null default '{}',
  label text not null check (char_length(label) between 1 and 40),
  created_at timestamptz not null default now(),
  used_at timestamptz);
create index if not exists creds_handle on pk_priv.creds(handle);
-- 한 번만 쓰는 표: 만들기 표(t), 로그인 교환권(c), 이미 쓴 문제(u)
create table if not exists pk_priv.once(th text primary key, kind text not null, handle text references pk_priv.who(handle) on delete cascade, cc text, exp timestamptz not null);
create index if not exists once_exp on pk_priv.once(exp);
alter table pk_priv.conf enable row level security;
alter table pk_priv.who enable row level security;
alter table pk_priv.creds enable row level security;
alter table pk_priv.once enable row level security;

create or replace function pk_priv.th(p text) returns text language sql immutable set search_path='' as
$$ select encode(extensions.digest(convert_to(coalesce(p,''),'UTF8'),'sha256'),'hex') $$;

create or replace function pk_priv.info(p_handle text) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('handle', w.handle, 'kind', case when w.talk is null then 'web' else 'talk' end, 'uid', coalesce(w.talk, w.web),
    'name', coalesce((select nick from public.hm_profiles where id = w.talk), (select uname from web_priv.users where id = w.web)),
    'creds', (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'transports', c.transports)), '[]') from pk_priv.creds c where c.handle = w.handle))
  from pk_priv.who w where w.handle = p_handle $$;

-- 계정마다 하나씩 쓰는 이름표
create or replace function pk_priv.handle(p_talk uuid, p_web uuid) returns text language plpgsql set search_path='' as $$
declare h text; begin
  insert into pk_priv.who(handle, talk, web) values (encode(extensions.gen_random_bytes(32),'hex'), p_talk, p_web) on conflict do nothing;
  select handle into h from pk_priv.who where talk = p_talk or web = p_web; return h; end $$;

-- 로그인된 사람 찾기: 해피톡은 사용자 번호(서버 기능이 확인함), 웹은 로그인 토큰
create or replace function pk_priv.owner(p_talk uuid, p_web text) returns text language plpgsql set search_path='' as $$
declare u uuid; begin
  if p_talk is not null then
    if not exists(select 1 from public.hm_profiles where id = p_talk and status = 'active') then return null; end if;
    return pk_priv.handle(p_talk, null); end if;
  select uid into u from web_priv.sessions where th = web_priv.th(p_web) and exp > now() and (cap or web_priv.conf('cap_on') is distinct from '1');
  if u is null then return null; end if; return pk_priv.handle(null, u); end $$;

create or replace function public.pk_key() returns text language sql stable security definer set search_path='' as
$$ select v from pk_priv.conf where k = 'hmac' $$;

create or replace function public.pk_ticket(p_talk uuid, p_web text) returns jsonb language plpgsql security definer set search_path='' as $$
declare h text; t text := encode(extensions.gen_random_bytes(32),'hex'); begin
  h := pk_priv.owner(p_talk, p_web); if h is null then return '{"ok":false,"err":"out"}'; end if;
  delete from pk_priv.once where exp < now() or (kind = 't' and handle = h);
  if (select count(*) from pk_priv.creds where handle = h) >= 10 then return '{"ok":false,"err":"many"}'; end if;
  insert into pk_priv.once(th, kind, handle, exp) values (pk_priv.th(t), 't', h, now() + interval '10 minutes');
  return jsonb_build_object('ok', true, 'ticket', t); end $$;

create or replace function public.pk_ticket_info(p_ticket text) returns jsonb language sql stable security definer set search_path='' as
$$ select pk_priv.info(handle) from pk_priv.once where th = pk_priv.th(p_ticket) and kind = 't' and exp > now() $$;

create or replace function public.pk_add(p_ticket text, p_id text, p_pub text, p_counter bigint, p_tr text[], p_label text) returns jsonb language plpgsql security definer set search_path='' as $$
declare h text; begin
  delete from pk_priv.once where th = pk_priv.th(p_ticket) and kind = 't' and exp > now() returning handle into h;
  if h is null then return '{"ok":false,"err":"old"}'; end if;
  insert into pk_priv.creds(id, handle, pub, counter, transports, label) values (p_id, h, p_pub, p_counter, coalesce(p_tr[1:8], '{}'), coalesce(nullif(left(trim(p_label), 40), ''), '패스키')) on conflict do nothing;
  if not found then return '{"ok":false,"err":"dup"}'; end if;
  return '{"ok":true}'; end $$;

create or replace function public.pk_get(p_id text) returns jsonb language sql stable security definer set search_path='' as
$$ select jsonb_build_object('pub', c.pub, 'counter', c.counter, 'transports', c.transports) || pk_priv.info(c.handle) from pk_priv.creds c where c.id = p_id $$;

-- 같은 문제를 두 번 못 쓰게 하고, 맞게 풀었으면 쓴 시각을 남김
create or replace function public.pk_used(p_ch text, p_id text, p_counter bigint) returns boolean language plpgsql security definer set search_path='' as $$
begin
  delete from pk_priv.once where exp < now();
  insert into pk_priv.once(th, kind, exp) values (pk_priv.th('ch:' || p_ch), 'u', now() + interval '15 minutes') on conflict do nothing;
  if not found then return false; end if;
  if p_id is not null then update pk_priv.creds set counter = greatest(counter, p_counter), used_at = now() where id = p_id; end if;
  return true; end $$;

create or replace function public.pk_code(p_id text, p_cc text) returns text language plpgsql security definer set search_path='' as $$
declare t text := encode(extensions.gen_random_bytes(24),'hex'); h text; begin
  select c.handle into h from pk_priv.creds c join pk_priv.who w using(handle) where c.id = p_id and w.talk is not null; if h is null then return null; end if;
  insert into pk_priv.once(th, kind, handle, cc, exp) values (pk_priv.th(t), 'c', h, p_cc, now() + interval '3 minutes'); return t; end $$;

-- 교환권은 앱이 갖고 있던 비밀 값과 짝이 맞아야 하고 한 번만 됨
create or replace function public.pk_redeem(p_code text, p_v text) returns text language plpgsql security definer set search_path='' as $$
declare o pk_priv.once; e text; begin
  delete from pk_priv.once where th = pk_priv.th(p_code) and kind = 'c' returning * into o;
  if o.th is null or o.exp < now() or o.cc is distinct from pk_priv.th(p_v) then return null; end if;
  select u.email into e from pk_priv.who w join auth.users u on u.id = w.talk where w.handle = o.handle; return e; end $$;

-- 웹: 사람 확인을 통과한 상태에서만 로그인. 이후 Cap 확인은 비밀번호 로그인과 똑같이 이어짐
create or replace function public.pk_web_login(p_id text, p_keep boolean, p_pass text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid; begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
  select w.web into u from pk_priv.creds c join pk_priv.who w using(handle) where c.id = p_id;
  if u is null then return '{"ok":false,"err":"kind"}'; end if;
  return web_priv.new_ses(u, p_keep); end $$;

create or replace function public.pk_list(p_talk uuid, p_web text) returns jsonb language plpgsql security definer set search_path='' as $$
declare h text := pk_priv.owner(p_talk, p_web); begin
  if h is null then return '{"ok":false,"err":"out"}'; end if;
  return jsonb_build_object('ok', true, 'list', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'label', label, 'at', created_at, 'used', used_at) order by created_at), '[]') from pk_priv.creds where handle = h)); end $$;

create or replace function public.pk_del(p_talk uuid, p_web text, p_id text) returns jsonb language plpgsql security definer set search_path='' as $$
declare h text := pk_priv.owner(p_talk, p_web); begin
  if h is null then return '{"ok":false,"err":"out"}'; end if;
  delete from pk_priv.creds where handle = h and id = p_id; return jsonb_build_object('ok', found); end $$;

-- 웹에서 복구 코드로 계정을 되찾으면 전에 만든 패스키는 모두 지움 (남이 만들어 둔 것일 수 있음)
create or replace function pk_priv.on_recover() returns trigger language plpgsql security definer set search_path='' as $$
begin delete from pk_priv.creds c using pk_priv.who w where w.handle = c.handle and w.web = new.id; return null; end $$;
drop trigger if exists pk_on_recover on web_priv.users;
create trigger pk_on_recover after update of rec on web_priv.users for each row when (old.rec is distinct from new.rec) execute function pk_priv.on_recover();

do $$ declare f regprocedure; begin
  for f in select oid::regprocedure from pg_proc where (pronamespace = 'public'::regnamespace and proname like 'pk\_%') or pronamespace = 'pk_priv'::regnamespace loop
    execute format('revoke all on function %s from public, anon, authenticated', f);
    if f::text !~ '^pk_priv\.' then execute format('grant execute on function %s to service_role', f); end if;
  end loop; end $$;
