-- 통합계정: 한 사람의 해피톡(talk) · 웹(web) · 구글(gsub) 을 묶는 표. 원래 아이디와 비밀번호는 각각 그대로 쓸 수 있음
create table if not exists pk_priv.links(
  id uuid primary key default gen_random_uuid(),
  talk uuid unique references auth.users(id) on delete set null,
  web uuid unique references web_priv.users(id) on delete set null,
  gsub text unique, gmail text, at timestamptz not null default now());
-- 어느 한 곳에서 본인 확인을 마친 사람에게 주는 10분짜리 표. 비밀 값(v)을 가진 기기에서만 쓸 수 있음
create table if not exists pk_priv.login(
  th text primary key, cc text not null, talk uuid references auth.users(id) on delete cascade, web uuid references web_priv.users(id) on delete cascade,
  gsub text, gmail text, n int not null default 0, exp timestamptz not null, check (num_nonnulls(talk, web, gsub) = 1));
alter table pk_priv.links enable row level security;
alter table pk_priv.login enable row level security;
-- 구글이나 해피톡으로 만들어 비밀번호가 없는 웹 계정
alter table web_priv.users add column if not exists nopw boolean not null default false;

create or replace function pk_priv.who_of(p pk_priv.login) returns pk_priv.links language sql stable set search_path='' as
$$ select l from pk_priv.links l where l.talk = p.talk or l.web = p.web or l.gsub = p.gsub limit 1 $$;

-- 묶기. 이미 다른 사람과 묶여 있으면 거절
create or replace function pk_priv.link(p_talk uuid, p_web uuid, p_gsub text, p_gmail text) returns boolean language plpgsql set search_path='' as $$
declare t uuid[]; w uuid[]; g text[]; m text; begin
  perform pg_advisory_xact_lock(515151);
  select array_agg(distinct x.talk) filter (where x.talk is not null), array_agg(distinct x.web) filter (where x.web is not null), array_agg(distinct x.gsub) filter (where x.gsub is not null), max(x.gmail)
    into t, w, g, m from (select talk, web, gsub, gmail from pk_priv.links where talk = p_talk or web = p_web or gsub = p_gsub union all select p_talk, p_web, p_gsub, p_gmail) x;
  if coalesce(cardinality(t),0) > 1 or coalesce(cardinality(w),0) > 1 or coalesce(cardinality(g),0) > 1 then return false; end if;
  delete from pk_priv.links where talk = p_talk or web = p_web or gsub = p_gsub;
  insert into pk_priv.links(talk, web, gsub, gmail) values (t[1], w[1], g[1], coalesce(p_gmail, m)); return true; end $$;

create or replace function pk_priv.give(p_cc text, p_talk uuid, p_web uuid, p_gsub text, p_gmail text) returns text language plpgsql set search_path='' as $$
declare t text := encode(extensions.gen_random_bytes(24),'hex'); begin
  delete from pk_priv.login where exp < now();
  insert into pk_priv.login(th, cc, talk, web, gsub, gmail, exp) values (pk_priv.th(t), p_cc, p_talk, p_web, p_gsub, p_gmail, now() + interval '10 minutes'); return t; end $$;
create or replace function pk_priv.take(p_code text, p_v text) returns pk_priv.login language plpgsql set search_path='' as $$
declare r pk_priv.login; begin
  update pk_priv.login set n = n + 1 where th = pk_priv.th(p_code) and cc = pk_priv.th(p_v) and exp > now() and n < 12 returning * into r; return r; end $$;

-- 비밀번호 확인 (너무 많이 틀리면 잠깐 막음)
create or replace function pk_priv.talk_pw(p_email text, p_pw text) returns uuid language plpgsql set search_path='' as $$
declare e text := left(lower(trim(coalesce(p_email,''))), 200); ip text := web_priv.ip(); u record; begin
  if web_priv.hits('tk:'||ip, interval '10 minutes') >= 30 or web_priv.hits('tk:'||e, interval '1 hour') >= 15 then raise exception 'slow'; end if;
  select id, encrypted_password p into u from auth.users where email = e and deleted_at is null and (banned_until is null or banned_until < now()) and coalesce(encrypted_password,'') <> '' and not is_sso_user;
  if extensions.crypt(left(coalesce(p_pw,''), 72), coalesce(u.p, web_priv.conf('dummy'))) is distinct from u.p or u.id is null then
    insert into web_priv.tries(k) values ('tk:'||ip), ('tk:'||e); return null; end if;
  return u.id; end $$;
create or replace function pk_priv.web_pw(p_id text, p_pw text) returns uuid language plpgsql set search_path='' as $$
declare i text := left(lower(trim(coalesce(p_id,''))), 40); ip text := web_priv.ip(); u web_priv.users; begin
  if web_priv.hits('in:'||ip, interval '10 minutes') >= 30 or web_priv.hits('id:'||i, interval '1 hour') >= 15 then raise exception 'slow'; end if;
  select * into u from web_priv.users where uname = i;
  if extensions.crypt(web_priv.pre(left(coalesce(p_pw,''), 200)), coalesce(u.pw, web_priv.conf('dummy'))) is distinct from u.pw or u.id is null then
    insert into web_priv.tries(k) values ('in:'||ip), ('id:'||i); return null; end if;
  return u.id; end $$;

create or replace function pk_priv.new_web(p_hint text) returns uuid language plpgsql set search_path='' as $$
declare b text := left(regexp_replace(lower(coalesce(p_hint,'')), '[^a-z0-9_]', '', 'g'), 14); u text; i uuid; begin
  if length(b) < 4 then b := 'happy'; end if; u := b;
  loop
    insert into web_priv.users(uname, pw, rec, nopw) values (u, extensions.crypt(encode(extensions.gen_random_bytes(32),'hex'), extensions.gen_salt('bf',11)), extensions.crypt(encode(extensions.gen_random_bytes(32),'hex'), extensions.gen_salt('bf',11)), true) on conflict (uname) do nothing returning id into i;
    exit when i is not null; u := b || lpad(floor(random()*100000)::int::text, 5, '0'); end loop; return i; end $$;

create or replace function pk_priv.ask(p pk_priv.login) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('ok', false, 'need', 'unify', 'from', case when p.gsub is not null then 'google' when p.talk is not null then 'talk' else 'web' end,
    'name', coalesce(p.gmail, (select nick from public.hm_profiles where id = p.talk), (select email from auth.users where id = p.talk), (select uname from web_priv.users where id = p.web)),
    'same', (select h.nick from auth.users u join public.hm_profiles h on h.id = u.id where p.gsub is not null and u.email = lower(p.gmail) and not exists(select 1 from pk_priv.links l where l.talk = u.id and l.gsub is not null))) $$;

-- 구글 확인이 끝난 뒤 (서버 기능만 부름)
create or replace function public.uni_google(p_sub text, p_email text, p_cc text) returns text language sql security definer set search_path='' as
$$ select pk_priv.give(p_cc, null, null, p_sub, lower(p_email)) $$;

-- 웹 로그인 마무리. p_act: 없음=바로 되면 로그인, new=웹 계정 새로 만들어 전환, join=쓰던 웹 계정과 합치기
create or replace function public.uni_web(p_code text, p_v text, p_keep boolean, p_pass text, p_act text default null, p_id text default null, p_pw text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare c pk_priv.login; l pk_priv.links; w uuid; begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
  c := pk_priv.take(p_code, p_v); if c.th is null then return '{"ok":false,"err":"old"}'; end if;
  l := pk_priv.who_of(c); w := coalesce(c.web, l.web);
  if w is null then
    if p_act = 'join' then
      begin w := pk_priv.web_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end;
      if w is null then return '{"ok":false,"err":"bad"}'; end if;
    elsif p_act = 'new' then
      if web_priv.hits('up:'||web_priv.ip(), interval '1 hour') >= 5 or web_priv.hits('up:all', interval '1 day') >= 300 then return '{"ok":false,"err":"slow"}'; end if;
      insert into web_priv.tries(k) values ('up:'||web_priv.ip()), ('up:all');
      w := pk_priv.new_web(split_part(coalesce(c.gmail, (select email from auth.users where id = c.talk)), '@', 1));
    else return pk_priv.ask(c); end if;
    if not pk_priv.link(c.talk, w, c.gsub, c.gmail) then return '{"ok":false,"err":"taken"}'; end if;
  end if;
  delete from pk_priv.login where th = c.th; return web_priv.new_ses(w, p_keep); end $$;

-- 해피톡 로그인 마무리 (서버 기능만 부름). 돌려준 이메일로 서버 기능이 로그인을 만들어 줌
create or replace function public.uni_talk(p_code text, p_v text, p_act text default null, p_id text default null, p_pw text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare c pk_priv.login; l pk_priv.links; t uuid; e text; begin
  c := pk_priv.take(p_code, p_v); if c.th is null then return '{"ok":false,"err":"old"}'; end if;
  l := pk_priv.who_of(c); t := coalesce(c.talk, l.talk);
  if t is null then
    if p_act = 'join' then
      begin t := pk_priv.talk_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end;
      if t is null then return '{"ok":false,"err":"bad"}'; end if;
    elsif p_act in ('same', 'new') and c.gsub is not null then
      select id into t from auth.users where email = c.gmail;
      if t is null then if p_act = 'same' then return pk_priv.ask(c); end if; return jsonb_build_object('ok', true, 'create', c.gmail); end if;
      if exists(select 1 from public.hm_profiles where id = t) then if p_act = 'new' then return pk_priv.ask(c); end if;
      -- 가입을 끝내지 않은 계정은 이메일 주인이 아닌 사람이 먼저 만들어 둔 것일 수 있어, 예전 비밀번호와 로그인을 모두 없앰
      else update auth.users set encrypted_password = extensions.crypt(encode(extensions.gen_random_bytes(32),'hex'), extensions.gen_salt('bf',10)) where id = t; delete from auth.sessions where user_id = t; end if;
    elsif p_act = 'new' then return jsonb_build_object('ok', true, 'create', 'u' || replace(c.web::text, '-', '') || '@happymusic.invalid');
    else return pk_priv.ask(c); end if;
    if not pk_priv.link(t, c.web, c.gsub, c.gmail) then return '{"ok":false,"err":"taken"}'; end if;
  end if;
  select email into e from auth.users where id = t; delete from pk_priv.login where th = c.th; return jsonb_build_object('ok', true, 'email', e); end $$;
create or replace function public.uni_talk_made(p_code text, p_v text, p_talk uuid) returns boolean language plpgsql security definer set search_path='' as $$
declare c pk_priv.login; begin c := pk_priv.take(p_code, p_v); if c.th is null then return false; end if; delete from pk_priv.login where th = c.th; return pk_priv.link(p_talk, c.web, c.gsub, c.gmail); end $$;

-- 해피톡 앱에서 웹 아이디로 로그인
create or replace function public.uni_web_id(p_id text, p_pw text, p_cc text) returns jsonb language plpgsql security definer set search_path='' as $$
declare w uuid; begin
  if p_cc !~ '^[0-9a-f]{64}$' then return '{"ok":false,"err":"bad"}'; end if;
  begin w := pk_priv.web_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end;
  if w is null then return '{"ok":false,"err":"bad"}'; end if;
  return jsonb_build_object('ok', true, 'code', pk_priv.give(p_cc, null, w, null, null)); end $$;

-- 로그인한 상태에서 연결하기 · 상태 보기
create or replace function pk_priv.status(p_talk uuid, p_web uuid) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('ok', true, 'google', l.gmail, 'web', (select uname from web_priv.users where id = l.web), 'talk', (select coalesce(h.nick, '해피톡') from auth.users u left join public.hm_profiles h on h.id = u.id where u.id = l.talk),
    'nopw', coalesce((select nopw from web_priv.users where id = p_web), false))
  from (select 1) o left join pk_priv.links l on l.talk = p_talk or l.web = p_web $$;
create or replace function pk_priv.attach(p_talk uuid, p_web uuid, p_code text, p_v text) returns jsonb language plpgsql set search_path='' as $$
declare c pk_priv.login; begin c := pk_priv.take(p_code, p_v); if c.th is null then return '{"ok":false,"err":"old"}'; end if;
  if (p_talk is not null and c.talk is not null) or (p_web is not null and c.web is not null) or not pk_priv.link(coalesce(p_talk, c.talk), coalesce(p_web, c.web), c.gsub, c.gmail) then return '{"ok":false,"err":"taken"}'; end if;
  delete from pk_priv.login where th = c.th; return pk_priv.status(p_talk, p_web); end $$;
create or replace function pk_priv.web_uid(p_token text) returns uuid language sql stable set search_path='' as
$$ select uid from web_priv.sessions where th = web_priv.th(p_token) and exp > now() and (cap or web_priv.conf('cap_on') is distinct from '1') $$;

create or replace function public.uni_me() returns jsonb language sql stable security definer set search_path='' as $$ select pk_priv.status(auth.uid(), null) $$;
create or replace function public.uni_me_add(p_code text, p_v text) returns jsonb language plpgsql security definer set search_path='' as $$
begin if auth.uid() is null then return '{"ok":false,"err":"out"}'; end if; return pk_priv.attach(auth.uid(), null, p_code, p_v); end $$;
create or replace function public.uni_me_pw(p_id text, p_pw text) returns jsonb language plpgsql security definer set search_path='' as $$
declare w uuid; begin if auth.uid() is null then return '{"ok":false,"err":"out"}'; end if;
  begin w := pk_priv.web_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end; if w is null then return '{"ok":false,"err":"bad"}'; end if;
  if not pk_priv.link(auth.uid(), w, null, null) then return '{"ok":false,"err":"taken"}'; end if; return pk_priv.status(auth.uid(), null); end $$;
create or replace function public.uni_ses(p_token text) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare w uuid := pk_priv.web_uid(p_token); begin if w is null then return '{"ok":false,"err":"out"}'; end if; return pk_priv.status(null, w); end $$;
create or replace function public.uni_ses_add(p_token text, p_code text, p_v text) returns jsonb language plpgsql security definer set search_path='' as $$
declare w uuid := pk_priv.web_uid(p_token); begin if w is null then return '{"ok":false,"err":"out"}'; end if; return pk_priv.attach(null, w, p_code, p_v); end $$;
create or replace function public.uni_ses_pw(p_token text, p_id text, p_pw text) returns jsonb language plpgsql security definer set search_path='' as $$
declare w uuid := pk_priv.web_uid(p_token); t uuid; begin if w is null then return '{"ok":false,"err":"out"}'; end if;
  begin t := pk_priv.talk_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end; if t is null then return '{"ok":false,"err":"bad"}'; end if;
  if not pk_priv.link(t, w, null, null) then return '{"ok":false,"err":"taken"}'; end if; return pk_priv.status(null, w); end $$;

-- 웹 로그인 칸에 해피톡 이메일을 넣으면: 묶여 있으면 바로 로그인, 아니면 전환 안내에 쓸 표를 줌
create or replace function public.webacc_login(p_id text, p_pw text, p_keep boolean default false, p_pass text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := left(lower(trim(coalesce(p_id,''))),40); ip text := web_priv.ip(); r web_priv.users; good boolean; t uuid; w uuid; v text; c text;
begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
  if position('@' in coalesce(p_id,'')) > 0 then
    begin t := pk_priv.talk_pw(p_id, p_pw); exception when raise_exception then return '{"ok":false,"err":"slow"}'; end;
    if t is null then return '{"ok":false,"err":"bad"}'; end if;
    select web into w from pk_priv.links where talk = t; if w is not null then return web_priv.new_ses(w, p_keep); end if;
    v := encode(extensions.gen_random_bytes(32),'hex'); c := pk_priv.give(pk_priv.th(v), t, null, null, null);
    return pk_priv.ask((select l from pk_priv.login l where l.th = pk_priv.th(c))) || jsonb_build_object('code', c, 'v', v); end if;
  if web_priv.hits('in:'||ip,interval '10 minutes') >= 20 or web_priv.hits('in:'||ip||':'||u,interval '10 minutes') >= 5 or web_priv.hits('id:'||u,interval '1 hour') >= 50 then return '{"ok":false,"err":"slow"}'; end if;
  select * into r from web_priv.users where uname=u;
  good := extensions.crypt(web_priv.pre(left(coalesce(p_pw,''),200)), coalesce(r.pw,web_priv.conf('dummy'))) = r.pw;
  if r.id is null or good is not true then
    insert into web_priv.tries(k) values ('in:'||ip),('in:'||ip||':'||u),('id:'||u);
    return '{"ok":false,"err":"bad"}'; end if;
  delete from web_priv.tries where k='in:'||ip||':'||u;
  return web_priv.new_ses(r.id,p_keep);
end $$;
-- 비밀번호가 없는 웹 계정은 지금 비밀번호를 묻지 않고 처음 정하거나 계정을 지울 수 있음
create or replace function public.webacc_passwd(p_token text, p_old text, p_new text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u web_priv.users; b text; begin
  select x.* into u from web_priv.users x where x.id = pk_priv.web_uid(p_token);
  if u.id is null then return '{"ok":false,"err":"out"}'; end if;
  if web_priv.hits('pw:'||u.id,interval '10 minutes') >= 5 then return '{"ok":false,"err":"slow"}'; end if;
  if not u.nopw and extensions.crypt(web_priv.pre(left(coalesce(p_old,''),200)),u.pw) <> u.pw then insert into web_priv.tries(k) values ('pw:'||u.id); return '{"ok":false,"err":"bad_old"}'; end if;
  b := web_priv.badpw(u.uname,p_new); if b is not null then return jsonb_build_object('ok',false,'err',b); end if;
  update web_priv.users set pw=extensions.crypt(web_priv.pre(p_new),extensions.gen_salt('bf',11)), nopw=false where id=u.id;
  delete from web_priv.sessions where uid=u.id and th<>web_priv.th(p_token); return '{"ok":true}'; end $$;
create or replace function public.webacc_delete(p_token text, p_pw text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u web_priv.users; begin
  select x.* into u from web_priv.users x where x.id = pk_priv.web_uid(p_token);
  if u.id is null then return '{"ok":false,"err":"out"}'; end if;
  if web_priv.hits('pw:'||u.id,interval '10 minutes') >= 5 then return '{"ok":false,"err":"slow"}'; end if;
  if not u.nopw and extensions.crypt(web_priv.pre(left(coalesce(p_pw,''),200)),u.pw) <> u.pw then insert into web_priv.tries(k) values ('pw:'||u.id); return '{"ok":false,"err":"bad_old"}'; end if;
  delete from web_priv.users where id=u.id; return '{"ok":true}'; end $$;

-- 통합계정이면 어느 쪽에서 만든 패스키로도 양쪽에 로그인
create or replace function public.pk_code(p_id text, p_cc text) returns text language plpgsql security definer set search_path='' as $$
declare t text := encode(extensions.gen_random_bytes(24),'hex'); u uuid; begin
  select coalesce(w.talk, l.talk) into u from pk_priv.creds c join pk_priv.who w using(handle) left join pk_priv.links l on l.web = w.web where c.id = p_id; if u is null then return null; end if;
  insert into pk_priv.once(th, kind, handle, cc, exp) values (pk_priv.th(t), 'c', pk_priv.handle(u, null), p_cc, now() + interval '3 minutes'); return t; end $$;
create or replace function public.pk_web_login(p_id text, p_keep boolean, p_pass text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid; begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
  select coalesce(w.web, l.web) into u from pk_priv.creds c join pk_priv.who w using(handle) left join pk_priv.links l on l.talk = w.talk where c.id = p_id;
  if u is null then return '{"ok":false,"err":"kind"}'; end if;
  return web_priv.new_ses(u, p_keep); end $$;

do $$ declare f regprocedure; n text; begin
  for f in select oid::regprocedure from pg_proc where (pronamespace = 'public'::regnamespace and proname like 'uni\_%') or pronamespace = 'pk_priv'::regnamespace loop
    execute format('revoke all on function %s from public, anon, authenticated', f); n := split_part(f::text, '(', 1);
    if n in ('uni_web', 'uni_web_id', 'uni_ses', 'uni_ses_add', 'uni_ses_pw') then execute format('grant execute on function %s to anon', f); end if;
    if n in ('uni_me', 'uni_me_add', 'uni_me_pw') then execute format('grant execute on function %s to authenticated', f); end if;
    if n in ('uni_google', 'uni_talk', 'uni_talk_made') then execute format('grant execute on function %s to service_role', f); end if;
  end loop; end $$;
