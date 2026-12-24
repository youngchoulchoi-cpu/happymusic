# 푸시 서버 시험: 진짜 Postgres + 서버 함수(node 로 실행) + 가짜 구글
exec(open('/home/claude/test/talksql.py').read().split("q(';'.join(")[0])
import os
q('drop schema if exists hm_priv cascade; drop schema if exists net cascade; drop table if exists hm_push cascade; drop function if exists hm_push_set(text),hm_push_del(text),hm_push_go(),hm_push_job(bigint,text),hm_push_bad(text[]) cascade');q('create role service_role nologin');q('create schema net;create table net.calls(url text,body jsonb);create function net.http_post(url text,body jsonb,headers jsonb,timeout_milliseconds int) returns bigint language sql security definer as $$insert into net.calls values(url,body);select 1::bigint$$;grant usage on schema public to service_role')
e=q(open('/home/claude/happymusic/supabase/talk_push.sql').read().replace('create extension if not exists pg_net;',''));ok('push migration runs',not e.startswith('ERR'),e)
q('truncate auth.users cascade; truncate hm_rooms cascade; truncate hm_invites cascade; truncate hm_messages cascade');[q(f"insert into auth.users values('{v}')") for v in U.values()]
A('ad',"select hm_join('관리')");code=A('ad','select hm_create_invite(100,7)');[A(n,f"select hm_join('{n}','{code}')") for n in('bo','ci')];q(f"select hm_link('{U['bo']}','{U['ci']}')")
T=lambda n:f'tok-{n}-'+'x'*30
x=A('bo',f"select hm_push_set('{T('bo')}')");ok('before the server is ready phones are not registered','not_ready' in x and q('select count(*) from hm_push')=='0',x)
q("insert into hm_priv.conf values('ready','1')")
[A(n,f"select hm_push_set('{T(n)}')") for n in('bo','ci')]
C=lambda:json.loads(q("select coalesce(json_agg(body),'[]') from net.calls"))
dm=A('bo',f"select hm_dm('{U['ci']}')");S=lambda u,r,b:A(u,f"insert into hm_messages(room_id,sender,body) values('{r}','{U[u]}','{b}') returning id")
S('bo',A('bo','select hm_self()'),'메모');ok('note to self: no push',C()==[])
S('bo',dm,'안녕!');c=C();ok('1:1: server function called once with a one-time key',len(c)==1 and len(c[0]['key'])==48,c)
job=lambda c:q(f"set role service_role;select hm_push_job({c['id']},'{c['key']}')")
ok('users cannot ask for push data','permission denied' in A('ci',f"select hm_push_job({c[0]['id']},'{c[0]['key']}')") and 'ERR' in A('ci','select * from hm_push') and job({**c[0],'key':'0'*48})=='')
j=json.loads(job(c[0]));ok('right person, title, text',[x['t'] for x in j['to']]==[T('ci')] and j['title']=='bo' and j['body']=='안녕!',j);ok('key works only once',job(c[0])=='')
g=A('bo',f"select hm_group_new('모임',array['{U['ci']}']::uuid[])");q('delete from net.calls');S('ci',g,'가자');j=json.loads(job(C()[-1]));ok('group title',j['title']=='모임 · ci' and [x['t'] for x in j['to']]==[T('bo')],j)
A('ci',f"select hm_push_set('{T('bo')}')");ok('same phone, other account -> only the new account',q(f"select user_id from hm_push where token='{T('bo')}'")==U['ci']);A('bo',f"select hm_push_del('{T('ci')}')");ok('cannot remove others',q(f"select count(*) from hm_push where token='{T('ci')}'")=='1')
q('drop function net.http_post(text,jsonb,jsonb,int)');ok('push trouble never blocks sending',S('bo',dm,'그래도 감').isdigit())
# 서버 함수
js=r'''
import fs from 'fs';import {generateKeyPairSync,createVerify} from 'crypto';import {stripTypeScriptTypes} from 'module';
const {privateKey,publicKey}=generateKeyPairSync('rsa',{modulusLength:2048,privateKeyEncoding:{type:'pkcs8',format:'pem'},publicKeyEncoding:{type:'spki',format:'pem'}});
const E={FCM_SA:JSON.stringify({project_id:'happymusic-3c8e2',client_email:'a@b.iam',private_key:privateKey},null,2).replace(/.{61}/g,'$&\n'),SUPABASE_URL:'https://s',SUPABASE_SERVICE_ROLE_KEY:'eyJx'};let H;const L=[];
globalThis.Deno={env:{get:k=>E[k]},serve:h=>{H=h}};
globalThis.fetch=async(u,o)=>{L.push([u,o]);if(u.includes('oauth2')){const a=new URLSearchParams(o.body).get('assertion').split('.');const v=createVerify('RSA-SHA256');v.update(a[0]+'.'+a[1]);if(!v.verify(publicKey,Buffer.from(a[2],'base64url')))return new Response('bad',{status:400});return Response.json({access_token:'AT',expires_in:3600})}
 if(u.endsWith('hm_push_job'))return Response.json(JSON.parse(o.body).p_key[0]==='a'?{room:'R',title:'보라',body:'안녕',to:[{u:'1',t:'good'},{u:'2',t:'dead'}]}:null);if(u.endsWith('hm_push_bad'))return new Response('');
 const m=JSON.parse(o.body).message;return m.token==='dead'?new Response('{"error":{"details":[{"errorCode":"UNREGISTERED"}]}}',{status:404}):Response.json({name:'x'})};
await import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(fs.readFileSync(process.argv[2],'utf8'))).toString('base64'));
const call=async(b,m='POST')=>{const r=await H(new Request('https://f',{method:m,body:m==='POST'?JSON.stringify(b):undefined}));return [r.status,await r.json()]};
const r=[await call({id:5,key:'a'.repeat(48)}),await call({id:5,key:'b'.repeat(48)}),await call({id:'x',key:'1'}),await call(null,'GET')];const send=JSON.parse(L.find(x=>x[0].includes('fcm.google'))[1].body).message;const bad=JSON.parse(L.find(x=>x[0].endsWith('hm_push_bad'))[1].body);delete E.FCM_SA;r.push(await call({id:5,key:'a'.repeat(48)}));
console.log(JSON.stringify({r,send,bad,oauth:L.filter(x=>x[0].includes('oauth')).length}));
'''
open('/tmp/f.mjs','w').write(js);x=subprocess.run(['node','--no-warnings','/tmp/f.mjs','/home/claude/happymusic/supabase/functions/hm-push/index.ts'],capture_output=True,text=True)
try:o=json.loads(x.stdout);ok('server function: signed login, sent, dead address removed, junk refused',o['r'][0]==[200,{'ok':1,'bad':1}] and [i[0] for i in o['r']]==[200,404,400,405,503] and o['bad']=={'p_tokens':['dead']} and o['send']['android']['priority']=='HIGH' and o['send']['data']=={'k':'talk','to':'1','r':'R','t':'보라','b':'안녕'},o)
except Exception as e:ok('server function',False,(x.stdout,x.stderr))
print('fails',F)
