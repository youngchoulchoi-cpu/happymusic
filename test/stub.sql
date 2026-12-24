create role anon nologin; create role authenticated nologin; create schema extensions; create extension pgcrypto schema extensions; create schema auth; create schema storage;
create table auth.users(id uuid primary key); create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid',true),'')::uuid $$;
create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint); create table storage.objects(bucket_id text,name text,owner_id text); alter table storage.objects enable row level security;
create function storage.foldername(n text) returns text[] language sql immutable as $$ select string_to_array(n,'/') $$;
grant usage on schema public,auth,storage,extensions to anon,authenticated; grant select,insert,delete on storage.objects to authenticated;
alter default privileges in schema public grant all on tables to anon,authenticated; alter default privileges in schema public grant all on functions to anon,authenticated;
