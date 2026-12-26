-- 로그인·가입·비밀번호 찾기의 ALTCHA 확인. conf altcha_on = 1 이면 통과증에 alt 표시가 있어야 함 (web_human.sql 다음에 실행)
alter table web_priv.passes add column alt boolean not null default false;
create table web_priv.alts(th text primary key, at timestamptz not null default now());
create index on web_priv.alts(at);
alter table web_priv.alts enable row level security;
revoke all on web_priv.alts from public, anon, authenticated;
insert into web_priv.conf values ('altcha_on','0'),('alt_key',encode(extensions.gen_random_bytes(32),'hex')),('alt_key2',encode(extensions.gen_random_bytes(32),'hex')) on conflict (k) do nothing;
-- 함수 webacc_alt_keys / webacc_alt_ok / web_priv.human 은 서버의 migration web_altcha 참고
