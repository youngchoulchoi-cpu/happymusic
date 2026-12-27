-- 해피뮤직 웹 닉네임 (라이브 마이그레이션 web_nickname)
alter table web_priv.users add column if not exists nick text check (nick is null or char_length(nick) between 1 and 12);
create or replace function pk_priv.status(p_talk uuid, p_web uuid) returns jsonb language sql stable set search_path='' as $$
  select jsonb_build_object('ok', true, 'google', l.gmail, 'kakao', l.ksub is not null, 'naver', l.nsub is not null, 'web', (select uname from web_priv.users where id = l.web), 'talk', (select coalesce(h.nick, '해피톡') from auth.users u left join public.hm_profiles h on h.id = u.id where u.id = l.talk),
    'nopw', coalesce((select nopw from web_priv.users where id = p_web), false), 'nick', (select nick from web_priv.users where id = p_web))
  from (select 1) o left join pk_priv.links l on l.talk = p_talk or l.web = p_web $$;
create or replace function public.uni_ses_nick(p_token text, p_nick text) returns jsonb language plpgsql security definer set search_path='' as $$
declare w uuid := pk_priv.web_uid(p_token); n text := nullif(btrim(regexp_replace(coalesce(p_nick,''), '[[:space:][:cntrl:]]+', ' ', 'g')), ''); begin
  if w is null then return '{"ok":false,"err":"out"}'; end if;
  if char_length(n) > 12 then return '{"ok":false,"err":"nick"}'; end if;
  update web_priv.users set nick = n where id = w; return pk_priv.status(null, w); end $$;
revoke all on function pk_priv.status(uuid,uuid), public.uni_ses_nick(text,text) from public, anon, authenticated;
grant execute on function public.uni_ses_nick(text,text) to anon;
