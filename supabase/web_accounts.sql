-- 해피뮤직 웹 버전 전용 계정 (해피톡 계정과 무관). 표는 API 로 직접 볼 수 없는 스키마에만 둠
create schema if not exists web_priv;
revoke all on schema web_priv from public, anon, authenticated;

create table web_priv.users(
  id uuid primary key default gen_random_uuid(),
  uname text not null unique check (uname ~ '^[a-z0-9_]{4,20}$'),
  pw text not null, rec text not null,
  created_at timestamptz not null default now(), last_at timestamptz);
create table web_priv.sessions(
  th text primary key, uid uuid not null references web_priv.users(id) on delete cascade,
  keep boolean not null default false, created_at timestamptz not null default now(), exp timestamptz not null);
create index on web_priv.sessions(uid);
create index on web_priv.sessions(exp);
create table web_priv.tries(k text not null, at timestamptz not null default now());
create index on web_priv.tries(k, at);
create table web_priv.conf(k text primary key, v text not null);
insert into web_priv.conf values
  ('app_key', encode(extensions.gen_random_bytes(32),'base64')),
  ('ip_salt', encode(extensions.gen_random_bytes(32),'hex')),
  ('dummy', extensions.crypt('x', extensions.gen_salt('bf',11)));
alter table web_priv.users enable row level security;
alter table web_priv.sessions enable row level security;
alter table web_priv.tries enable row level security;
alter table web_priv.conf enable row level security;

create function web_priv.conf(p text) returns text language sql stable security definer set search_path='' as
$$ select v from web_priv.conf where k=p $$;
-- bcrypt 는 72바이트까지만 보므로 먼저 sha256
create function web_priv.pre(p text) returns text language sql immutable set search_path='' as
$$ select encode(extensions.digest(convert_to(p,'UTF8'),'sha256'),'base64') $$;
create function web_priv.th(p text) returns text language sql immutable set search_path='' as
$$ select encode(extensions.digest(convert_to(coalesce(p,''),'UTF8'),'sha256'),'hex') $$;
create function web_priv.ip() returns text language plpgsql stable security definer set search_path='' as $$
declare h json; a text;
begin
  begin h := current_setting('request.headers', true)::json; exception when others then h := null; end;
  a := coalesce(h->>'cf-connecting-ip', split_part(h->>'x-forwarded-for', ',', 1), 'none');
  return web_priv.th(web_priv.conf('ip_salt') || a);
end $$;
create function web_priv.hits(p_k text, p_span interval) returns bigint language sql stable security definer set search_path='' as
$$ select count(*) from web_priv.tries where k=p_k and at > now()-p_span $$;
create function web_priv.new_ses(p_uid uuid, p_keep boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare tk text := encode(extensions.gen_random_bytes(32),'hex'); e timestamptz := now() + case when p_keep then interval '30 days' else interval '12 hours' end;
begin
  delete from web_priv.sessions where exp < now();
  insert into web_priv.sessions(th,uid,keep,exp) values (web_priv.th(tk),p_uid,coalesce(p_keep,false),e);
  -- 한 계정에 로그인 기기 10대까지
  delete from web_priv.sessions where uid=p_uid and th in (select th from web_priv.sessions where uid=p_uid order by created_at desc offset 10);
  update web_priv.users set last_at=now() where id=p_uid;
  return jsonb_build_object('ok',true,'token',tk,'uid',p_uid,'name',(select uname from web_priv.users where id=p_uid),'exp',extract(epoch from e)::bigint,'key',web_priv.conf('app_key'));
end $$;
create function web_priv.badpw(p_id text, p_pw text) returns text language sql immutable set search_path='' as $$
  select case when p_pw is null or length(p_pw) < 8 then 'pw_short' when length(p_pw) > 100 then 'pw_long'
    when p_pw !~ '[0-9]' or p_pw !~ '[^0-9[:space:]]' then 'pw_weak' when position(p_id in lower(p_pw)) > 0 then 'pw_id' end $$;
create function web_priv.new_rec() returns text language sql volatile set search_path='' as
$$ select upper(regexp_replace(encode(extensions.gen_random_bytes(10),'hex'),'(.{5})(.{5})(.{5})(.{5})','\1-\2-\3-\4')) $$;

create function public.webacc_signup(p_id text, p_pw text, p_keep boolean default false) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := lower(trim(coalesce(p_id,''))); ipk text := 'up:'||web_priv.ip(); b text; rc text; nid uuid;
begin
  delete from web_priv.tries where at < now()-interval '1 day';
  if u !~ '^[a-z0-9_]{4,20}$' then return '{"ok":false,"err":"id_bad"}'; end if;
  b := web_priv.badpw(u,p_pw); if b is not null then return jsonb_build_object('ok',false,'err',b); end if;
  if web_priv.hits(ipk,interval '1 hour') >= 5 or web_priv.hits('up:all',interval '1 day') >= 300 then return '{"ok":false,"err":"slow"}'; end if;
  if exists(select 1 from web_priv.users where uname=u) then
    insert into web_priv.tries(k) values (ipk); return '{"ok":false,"err":"id_taken"}'; end if;
  rc := web_priv.new_rec();
  insert into web_priv.users(uname,pw,rec) values (u, extensions.crypt(web_priv.pre(p_pw),extensions.gen_salt('bf',11)), extensions.crypt(web_priv.pre(rc),extensions.gen_salt('bf',11)))
    on conflict (uname) do nothing returning id into nid;
  if nid is null then return '{"ok":false,"err":"id_taken"}'; end if;
  insert into web_priv.tries(k) values (ipk),('up:all');
  return web_priv.new_ses(nid,p_keep) || jsonb_build_object('recovery',rc);
end $$;

create function public.webacc_login(p_id text, p_pw text, p_keep boolean default false) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := left(lower(trim(coalesce(p_id,''))),40); ip text := web_priv.ip(); r web_priv.users; good boolean;
begin
  if web_priv.hits('in:'||ip,interval '10 minutes') >= 20 or web_priv.hits('in:'||ip||':'||u,interval '10 minutes') >= 5 or web_priv.hits('id:'||u,interval '1 hour') >= 50 then return '{"ok":false,"err":"slow"}'; end if;
  select * into r from web_priv.users where uname=u;
  good := extensions.crypt(web_priv.pre(left(coalesce(p_pw,''),200)), coalesce(r.pw,web_priv.conf('dummy'))) = r.pw;
  if r.id is null or good is not true then
    insert into web_priv.tries(k) values ('in:'||ip),('in:'||ip||':'||u),('id:'||u);
    return '{"ok":false,"err":"bad"}'; end if;
  delete from web_priv.tries where k='in:'||ip||':'||u;
  return web_priv.new_ses(r.id,p_keep);
end $$;

create function public.webacc_check(p_token text) returns jsonb language plpgsql security definer set search_path='' as $$
declare s web_priv.sessions; e timestamptz;
begin
  select * into s from web_priv.sessions where th=web_priv.th(p_token) and exp > now();
  if s.uid is null then return '{"ok":false,"err":"out"}'; end if;
  e := now() + case when s.keep then interval '30 days' else interval '12 hours' end;
  if e > s.exp + interval '10 minutes' then update web_priv.sessions set exp=e where th=s.th; else e := s.exp; end if;
  return jsonb_build_object('ok',true,'uid',s.uid,'name',(select uname from web_priv.users where id=s.uid),'exp',extract(epoch from e)::bigint,'key',web_priv.conf('app_key'));
end $$;

create function public.webacc_logout(p_token text, p_all boolean default false) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid;
begin
  select uid into u from web_priv.sessions where th=web_priv.th(p_token);
  if p_all then delete from web_priv.sessions where uid=u; else delete from web_priv.sessions where th=web_priv.th(p_token); end if;
  return '{"ok":true}';
end $$;

create function public.webacc_passwd(p_token text, p_old text, p_new text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u web_priv.users; b text;
begin
  select x.* into u from web_priv.users x join web_priv.sessions s on s.uid=x.id where s.th=web_priv.th(p_token) and s.exp > now();
  if u.id is null then return '{"ok":false,"err":"out"}'; end if;
  if web_priv.hits('pw:'||u.id,interval '10 minutes') >= 5 then return '{"ok":false,"err":"slow"}'; end if;
  if extensions.crypt(web_priv.pre(left(coalesce(p_old,''),200)),u.pw) <> u.pw then insert into web_priv.tries(k) values ('pw:'||u.id); return '{"ok":false,"err":"bad_old"}'; end if;
  b := web_priv.badpw(u.uname,p_new); if b is not null then return jsonb_build_object('ok',false,'err',b); end if;
  update web_priv.users set pw=extensions.crypt(web_priv.pre(p_new),extensions.gen_salt('bf',11)) where id=u.id;
  delete from web_priv.sessions where uid=u.id and th<>web_priv.th(p_token);
  return '{"ok":true}';
end $$;

create function public.webacc_recover(p_id text, p_code text, p_new text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := left(lower(trim(coalesce(p_id,''))),40); ip text := web_priv.ip(); r web_priv.users; b text; rc text; good boolean;
begin
  if web_priv.hits('rc:'||ip,interval '1 hour') >= 8 or web_priv.hits('rcid:'||u,interval '1 hour') >= 15 then return '{"ok":false,"err":"slow"}'; end if;
  b := web_priv.badpw(u,p_new); if b is not null then return jsonb_build_object('ok',false,'err',b); end if;
  select * into r from web_priv.users where uname=u;
  good := extensions.crypt(web_priv.pre(upper(trim(coalesce(p_code,'')))), coalesce(r.rec,web_priv.conf('dummy'))) = r.rec;
  if r.id is null or good is not true then insert into web_priv.tries(k) values ('rc:'||ip),('rcid:'||u); return '{"ok":false,"err":"bad_code"}'; end if;
  rc := web_priv.new_rec();
  update web_priv.users set pw=extensions.crypt(web_priv.pre(p_new),extensions.gen_salt('bf',11)), rec=extensions.crypt(web_priv.pre(rc),extensions.gen_salt('bf',11)) where id=r.id;
  delete from web_priv.sessions where uid=r.id;
  return web_priv.new_ses(r.id,false) || jsonb_build_object('recovery',rc);
end $$;

create function public.webacc_delete(p_token text, p_pw text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u web_priv.users;
begin
  select x.* into u from web_priv.users x join web_priv.sessions s on s.uid=x.id where s.th=web_priv.th(p_token) and s.exp > now();
  if u.id is null then return '{"ok":false,"err":"out"}'; end if;
  if web_priv.hits('pw:'||u.id,interval '10 minutes') >= 5 then return '{"ok":false,"err":"slow"}'; end if;
  if extensions.crypt(web_priv.pre(left(coalesce(p_pw,''),200)),u.pw) <> u.pw then insert into web_priv.tries(k) values ('pw:'||u.id); return '{"ok":false,"err":"bad_old"}'; end if;
  delete from web_priv.users where id=u.id;
  return '{"ok":true}';
end $$;

revoke all on all tables in schema web_priv from public, anon, authenticated;
revoke all on all functions in schema web_priv from public, anon, authenticated;
revoke all on function public.webacc_signup(text,text,boolean), public.webacc_login(text,text,boolean), public.webacc_check(text), public.webacc_logout(text,boolean), public.webacc_passwd(text,text,text), public.webacc_recover(text,text,text), public.webacc_delete(text,text) from public, authenticated;
grant execute on function public.webacc_signup(text,text,boolean), public.webacc_login(text,text,boolean), public.webacc_check(text), public.webacc_logout(text,boolean), public.webacc_passwd(text,text,text), public.webacc_recover(text,text,text), public.webacc_delete(text,text) to anon;
