-- 들어올 때 사람 확인(Turnstile) 통과증. conf human_on = 1 이면 로그인·가입·비밀번호 찾기에 통과증이 있어야 함
create table web_priv.passes(th text primary key, uses int not null default 0, exp timestamptz not null default now()+interval '20 minutes');
create index on web_priv.passes(exp);
alter table web_priv.passes enable row level security;
insert into web_priv.conf values ('human_on','1'),('human_need','0') on conflict (k) do nothing;
create function public.webacc_human_on() returns boolean language sql stable security definer set search_path='' as $$ select coalesce(web_priv.conf('human_on'),'0')='1' $$;
create function public.webacc_human_pass() returns text language plpgsql security definer set search_path='' as $$
declare tk text := encode(extensions.gen_random_bytes(24),'hex');
begin
  delete from web_priv.passes where exp < now();
  insert into web_priv.passes(th) values (web_priv.th(tk)); return tk;
end $$;
create function web_priv.human(p text) returns boolean language plpgsql security definer set search_path='' as $$
begin
  if web_priv.conf('human_on') is distinct from '1' or web_priv.conf('human_need') is distinct from '1' then return true; end if;
  update web_priv.passes set uses=uses+1 where th=web_priv.th(p) and exp>now() and uses<30; return found;
end $$;
revoke all on web_priv.passes from public, anon, authenticated;
revoke all on function web_priv.human(text) from public, anon, authenticated;
revoke all on function public.webacc_human_on(), public.webacc_human_pass() from public, anon, authenticated;
grant execute on function public.webacc_human_on(), public.webacc_human_pass() to service_role;

drop function public.webacc_signup(text,text,boolean);
create function public.webacc_signup(p_id text, p_pw text, p_keep boolean default false, p_pass text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := lower(trim(coalesce(p_id,''))); ipk text := 'up:'||web_priv.ip(); b text; rc text; nid uuid;
begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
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
revoke all on function public.webacc_signup(text,text,boolean,text) from public, authenticated;
grant execute on function public.webacc_signup(text,text,boolean,text) to anon;

drop function public.webacc_login(text,text,boolean);
create function public.webacc_login(p_id text, p_pw text, p_keep boolean default false, p_pass text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := left(lower(trim(coalesce(p_id,''))),40); ip text := web_priv.ip(); r web_priv.users; good boolean;
begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
  if web_priv.hits('in:'||ip,interval '10 minutes') >= 20 or web_priv.hits('in:'||ip||':'||u,interval '10 minutes') >= 5 or web_priv.hits('id:'||u,interval '1 hour') >= 50 then return '{"ok":false,"err":"slow"}'; end if;
  select * into r from web_priv.users where uname=u;
  good := extensions.crypt(web_priv.pre(left(coalesce(p_pw,''),200)), coalesce(r.pw,web_priv.conf('dummy'))) = r.pw;
  if r.id is null or good is not true then
    insert into web_priv.tries(k) values ('in:'||ip),('in:'||ip||':'||u),('id:'||u);
    return '{"ok":false,"err":"bad"}'; end if;
  delete from web_priv.tries where k='in:'||ip||':'||u;
  return web_priv.new_ses(r.id,p_keep);
end $$;
revoke all on function public.webacc_login(text,text,boolean,text) from public, authenticated;
grant execute on function public.webacc_login(text,text,boolean,text) to anon;

drop function public.webacc_recover(text,text,text);
create function public.webacc_recover(p_id text, p_code text, p_new text, p_pass text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare u text := left(lower(trim(coalesce(p_id,''))),40); ip text := web_priv.ip(); r web_priv.users; b text; rc text; good boolean;
begin
  if not web_priv.human(p_pass) then return '{"ok":false,"err":"human"}'; end if;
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
revoke all on function public.webacc_recover(text,text,text,text) from public, authenticated;
grant execute on function public.webacc_recover(text,text,text,text) to anon;
