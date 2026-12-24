-- 해피톡 푸시: 새 메시지 → 서버 함수(hm-push) → 구글 FCM. talk_v2.sql 다음에 실행
create extension if not exists pg_net;
create schema if not exists hm_priv;
revoke all on schema hm_priv from public, anon, authenticated;
create table public.hm_push(token text primary key check (char_length(token) between 20 and 4096), user_id uuid not null references public.hm_profiles(id) on delete cascade, at timestamptz not null default now());
create index on public.hm_push(user_id);
alter table public.hm_push enable row level security;
revoke all on public.hm_push from anon, authenticated;
create table hm_priv.jobs(msg bigint primary key, key text not null, at timestamptz not null default now());
create table hm_priv.conf(k text primary key, v text not null);
insert into hm_priv.conf values ('url', 'https://rcntvjtlmrircjcynuiv.supabase.co/functions/v1/hm-push');

create or replace function public.hm_push_set(p_token text) returns void language plpgsql security definer set search_path = public as $$
begin
  if not hm_is_active() then raise exception 'not_allowed'; end if;
  -- 구글 열쇠까지 넣고 시험이 끝나면 ready 를 켬. 그 전에는 앱이 예전 대기 방식으로 알림
  if not exists(select 1 from hm_priv.conf where k = 'ready') then raise exception 'not_ready'; end if;
  insert into hm_push(token, user_id) values (p_token, auth.uid()) on conflict (token) do update set user_id = excluded.user_id, at = now();
  delete from hm_push where user_id = auth.uid() and token in (select token from hm_push where user_id = auth.uid() order by at desc offset 10); end $$;
create or replace function public.hm_push_del(p_token text) returns void language sql security definer set search_path = public as $$
  delete from hm_push where token = p_token and user_id = auth.uid() $$;

-- 메시지가 들어오면 한 번만 쓸 수 있는 열쇠와 함께 서버 함수를 부름. 실패해도 메시지 보내기에는 영향 없음
create or replace function public.hm_push_go() returns trigger language plpgsql security definer set search_path = public as $$
declare k text; begin
  if not exists(select 1 from hm_room_members m join hm_push p on p.user_id = m.user_id where m.room_id = new.room_id and m.user_id is distinct from new.sender) then return null; end if;
  k := encode(extensions.gen_random_bytes(24), 'hex');
  delete from hm_priv.jobs where at < now() - interval '10 minutes';
  insert into hm_priv.jobs(msg, key) values (new.id, k);
  perform net.http_post(url := (select v from hm_priv.conf where conf.k = 'url'), body := jsonb_build_object('id', new.id, 'key', k), headers := '{"Content-Type":"application/json"}'::jsonb, timeout_milliseconds := 8000);
  return null;
exception when others then return null; end $$;
create trigger hm_push_go after insert on public.hm_messages for each row execute function public.hm_push_go();

-- 서버 함수만 부를 수 있음: 받을 사람 · 제목 · 내용
create or replace function public.hm_push_job(p_id bigint, p_key text) returns json language plpgsql security definer set search_path = public as $$
declare m hm_messages; r hm_rooms; who text; begin
  delete from hm_priv.jobs where msg = p_id and key = p_key; if not found then return null; end if;
  select * into m from hm_messages where id = p_id; if not found or m.deleted then return null; end if;
  select * into r from hm_rooms where id = m.room_id; if r.kind not in ('dm', 'group') then return null; end if;
  select nick into who from hm_profiles where id = m.sender;
  return json_build_object('room', r.id,
    'title', case when r.kind = 'group' then coalesce(r.name, '단톡방') || case when m.sys then '' else ' · ' || coalesce(who, '') end else coalesce(who, '해피톡') end,
    'body', left(coalesce(m.body, '📎 ' || m.file_name, '새 메시지'), 200),
    'to', (select coalesce(json_agg(json_build_object('u', p.user_id, 't', p.token)), '[]') from hm_room_members g join hm_profiles q on q.id = g.user_id and q.status = 'active' join hm_push p on p.user_id = g.user_id
           where g.room_id = r.id and g.user_id is distinct from m.sender and g.since < m.id)); end $$;
create or replace function public.hm_push_bad(p_tokens text[]) returns void language sql security definer set search_path = public as $$ delete from hm_push where token = any(p_tokens) $$;

revoke execute on function public.hm_push_set(text), public.hm_push_del(text), public.hm_push_go(), public.hm_push_job(bigint, text), public.hm_push_bad(text[]) from public, anon, authenticated;
grant execute on function public.hm_push_set(text), public.hm_push_del(text) to authenticated;
grant execute on function public.hm_push_job(bigint, text), public.hm_push_bad(text[]) to service_role;
