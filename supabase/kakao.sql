-- 카카오·네이버 회원번호를 통합계정에 묶기 (unified.sql 다음에 적용). 실제 적용 내용은 Supabase 마이그레이션 kakao_naver_links
alter table pk_priv.links add column if not exists ksub text unique, add column if not exists nsub text unique;
alter table pk_priv.login add column if not exists ksub text, add column if not exists nsub text;
