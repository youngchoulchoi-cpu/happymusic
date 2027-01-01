-- 웹에서 해피톡 앱으로 자동 로그인 + 도파민 팡팡 랭킹·대결
-- 1) 웹이 3분짜리 요청을 만듦 → 2) 로그인된 해피톡 앱이 웹 아이디와 숫자를 보여 주고 확인 → 3) 그 웹 로그인 한 건만 해피톡 회원으로 인정
create table if not exists web_priv.talk_req(ch text primary key, th text not null unique, num int not null, exp timestamptz not null);
create table if not exists web_priv.talk_ses(th text primary key references web_priv.sessions(th) on delete cascade, talk uuid not null references public.hm_profiles(id) on delete cascade, at timestamptz not null default now());
alter table web_priv.talk_req enable row level security; alter table web_priv.talk_ses enable row level security;
revoke all on web_priv.talk_req, web_priv.talk_ses from public, anon, authenticated;

create or replace function public.web_talk_req(p_token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c text := encode(extensions.gen_random_bytes(24), 'hex'); n int := 10 + floor(random() * 90)::int; begin
  if pk_priv.web_uid(p_token) is null then return '{"ok":false,"err":"out"}'; end if;
  delete from web_priv.talk_req where exp < now();
  insert into web_priv.talk_req values (web_priv.th(c), web_priv.th(p_token), n, now() + interval '3 minutes')
    on conflict (th) do update set ch = excluded.ch, num = excluded.num, exp = excluded.exp;
  return jsonb_build_object('ok', true, 'code', c, 'num', n); end $$;

-- 앱: 확인 화면에 보여 줄 내용
create or replace function public.web_talk_see(p_code text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare r jsonb; begin
  if not exists(select 1 from public.hm_profiles where id = auth.uid() and status = 'active') then return '{"ok":false,"err":"member"}'; end if;
  select jsonb_build_object('ok', true, 'web', u.uname, 'num', q.num) into r from web_priv.talk_req q join web_priv.sessions s on s.th = q.th and s.exp > now() join web_priv.users u on u.id = s.uid where q.ch = web_priv.th(p_code) and q.exp > now();
  return coalesce(r, '{"ok":false,"err":"old"}'); end $$;

-- 앱: 확인을 누름 (한 번만 쓸 수 있음)
create or replace function public.web_talk_ok(p_code text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare h text; begin
  if not exists(select 1 from public.hm_profiles where id = auth.uid() and status = 'active') then return '{"ok":false,"err":"member"}'; end if;
  delete from web_priv.talk_req where ch = web_priv.th(p_code) and exp > now() returning th into h;
  if h is null or not exists(select 1 from web_priv.sessions where th = h and exp > now()) then return '{"ok":false,"err":"old"}'; end if;
  insert into web_priv.talk_ses(th, talk) values (h, auth.uid()) on conflict (th) do update set talk = excluded.talk, at = now();
  return '{"ok":true}'; end $$;

create or replace function public.web_talk_off(p_token text) returns jsonb language sql security definer set search_path = '' as $$
  with d as (delete from web_priv.talk_ses where th = web_priv.th(p_token)) select '{"ok":true}'::jsonb $$;
revoke all on function public.web_talk_req(text), public.web_talk_see(text), public.web_talk_ok(text), public.web_talk_off(text) from public, anon, authenticated;
grant execute on function public.web_talk_req(text), public.web_talk_off(text) to anon;
grant execute on function public.web_talk_see(text), public.web_talk_ok(text) to authenticated;

-- 게임 기록 서버 저장. 스테이지·별·최고점은 더 좋은 쪽, 코인·아이템·테마는 나중에 바뀐 쪽. null 이면 읽기만
create table if not exists pang_priv.saves(uid uuid primary key references public.hm_profiles(id) on delete cascade, d jsonb not null, at timestamptz not null default now());
alter table pang_priv.saves enable row level security; revoke all on pang_priv.saves from public, anon, authenticated;
create or replace function public.pang_save(p_data jsonb) returns jsonb language plpgsql security definer set search_path = '' as $$
declare u uuid := pang_priv.u(); o jsonb; b jsonb; st jsonb; t numeric; begin
  if p_data is null then return (select d from pang_priv.saves where uid = u); end if;
  if jsonb_typeof(p_data) <> 'object' or length(p_data::text) > 400000 then raise exception 'bad_save'; end if;
  insert into pang_priv.saves(uid, d) values (u, '{}') on conflict do nothing;
  select d into o from pang_priv.saves where uid = u for update;
  t := least(coalesce((p_data->>'ts')::numeric, 0), extract(epoch from now()) * 1000 + 60000);
  b := case when t >= coalesce((o->>'ts')::numeric, 0) then p_data else o end;
  select coalesce(jsonb_object_agg(k, v), '{}') into st from (select key k, least(3, greatest(0, max(value::int))) v from (select * from jsonb_each_text(case when jsonb_typeof(o->'stars') = 'object' then o->'stars' else '{}' end)
    union all select * from jsonb_each_text(case when jsonb_typeof(p_data->'stars') = 'object' then p_data->'stars' else '{}' end)) e where key ~ '^[0-9]{1,5}$' and value ~ '^[0-9]$' group by key) m;
  o := jsonb_build_object('max', least(10000, greatest(1, coalesce((o->>'max')::int, 1), coalesce((p_data->>'max')::int, 1))), 'best', greatest(0, coalesce((o->>'best')::bigint, 0), coalesce((p_data->>'best')::bigint, 0)), 'stars', st,
    'coins', greatest(0, least(1000000000, coalesce((b->>'coins')::bigint, 100))), 'items', coalesce(b->'items', '{}'), 'theme', left(coalesce(b->>'theme', 'auto'), 20), 'tips', coalesce(o->'tips', '{}') || coalesce(p_data->'tips', '{}'), 'ts', greatest(t, coalesce((o->>'ts')::numeric, 0)));
  update pang_priv.saves set d = o, at = now() where uid = u; return o; end $$;
revoke all on function public.pang_save(jsonb) from public, anon; grant execute on function public.pang_save(jsonb) to authenticated;

create or replace function public.web_pang(p_token text, p_fn text, p_args jsonb default '{}') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare w uuid := pk_priv.web_uid(p_token); t uuid; h public.hm_profiles; a jsonb := coalesce(p_args, '{}'); r jsonb; begin
  if w is null then return '{"ok":false,"err":"out"}'; end if;
  select x.talk into t from web_priv.talk_ses x where x.th = web_priv.th(p_token);
  if t is null then select l.talk into t from pk_priv.links l where l.web = w limit 1; end if;
  select * into h from public.hm_profiles where id = t and status = 'active';
  if h.id is null then return '{"ok":false,"err":"link"}'; end if;
  if p_fn = 'pang_me' then return jsonb_build_object('ok', true, 'r', jsonb_build_object('id', h.id, 'nick', h.nick, 'role', h.role)); end if;
  perform set_config('request.jwt.claims', jsonb_build_object('sub', h.id, 'role', 'authenticated')::text, true), set_config('request.jwt.claim.sub', h.id::text, true);
  begin
    r := case p_fn
      when 'pang_save' then public.pang_save(case when jsonb_typeof(a->'p_data') = 'object' then a->'p_data' end)
      when 'pang_submit' then to_jsonb(public.pang_submit((a->>'p_stage')::int, (a->>'p_stars')::int, (a->>'p_score')::bigint))
      when 'pang_top' then to_jsonb(public.pang_top((a->>'p_limit')::int))
      when 'pang_bt_quick' then to_jsonb(public.pang_bt_quick())
      when 'pang_bt_create' then to_jsonb(public.pang_bt_create((a->>'p_public')::boolean))
      when 'pang_bt_join' then to_jsonb(public.pang_bt_join(a->>'p_code'))
      when 'pang_bt_get' then to_jsonb(public.pang_bt_get((a->>'p_id')::uuid))
      when 'pang_bt_push' then to_jsonb(public.pang_bt_push((a->>'p_id')::uuid, (a->>'p_score')::int, (a->>'p_done')::boolean))
      when 'pang_bt_leave' then to_jsonb(public.pang_bt_leave((a->>'p_id')::uuid))
      when 'pang_gb_create' then public.pang_gb_create()
      when 'pang_gb_home' then public.pang_gb_home()
      when 'pang_gb_join' then public.pang_gb_join(a->>'p_code')
      when 'pang_gb_go' then public.pang_gb_go((a->>'p_id')::uuid)
      when 'pang_gb_get' then public.pang_gb_get((a->>'p_id')::uuid)
      when 'pang_gb_vote' then to_jsonb(public.pang_gb_vote((a->>'p_id')::uuid, (a->>'p_stage')::int))
      when 'pang_gb_start' then to_jsonb(public.pang_gb_start((a->>'p_id')::uuid))
      when 'pang_gb_push' then to_jsonb(public.pang_gb_push((a->>'p_id')::uuid, (a->>'p_score')::int, (a->>'p_done')::boolean))
      when 'pang_gb_event' then public.pang_gb_event((a->>'p_id')::uuid, (a->>'p_user')::uuid, (a->>'p_on')::boolean)
      when 'pang_gb_invite' then to_jsonb(public.pang_gb_invite((a->>'p_id')::uuid, (a->>'p_user')::uuid))
      when 'pang_adm_list' then to_jsonb(public.pang_adm_list(a->>'p_pw'))
      when 'pang_adm_set' then to_jsonb(public.pang_adm_set(a->>'p_pw', (a->>'p_user')::uuid, (a->>'p_max_stage')::int, (a->>'p_stars')::int, (a->>'p_best')::bigint, (a->>'p_wins')::int, (a->>'p_losses')::int, (a->>'p_draws')::int))
      when 'pang_adm_del' then to_jsonb(public.pang_adm_del(a->>'p_pw', (a->>'p_user')::uuid))
      else null end;
    if p_fn = 'pang_gb_leave' then perform public.pang_gb_leave((a->>'p_id')::uuid); end if;
  exception when raise_exception then return jsonb_build_object('ok', false, 'err', sqlerrm);
  end;
  return jsonb_build_object('ok', true, 'r', r);
end $$;
revoke all on function public.web_pang(text, text, jsonb) from public, authenticated, anon;
grant execute on function public.web_pang(text, text, jsonb) to anon;
