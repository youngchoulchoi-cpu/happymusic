"""대화 암호화 열쇠 + 웹 해피톡 QR 서버 시험 (진짜 Postgres)"""
import subprocess,json,hashlib
S='/home/claude/happymusic/supabase/';F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:400])
def q(s):
    r=subprocess.run(['psql','-h','/tmp/pg','-p','5499','-U','postgres','-v','ON_ERROR_STOP=1','-qAt'],input=s,capture_output=True,text=True);return r.stdout.strip() if r.returncode==0 else 'ERR '+r.stderr.split('ERROR:')[-1].split('\n')[0].strip()
def js(x):
    try:return json.loads(x)
    except Exception:return {'_':x}
subprocess.run("B=/usr/lib/postgresql/16/bin;su postgres -c \"$B/pg_ctl -D /tmp/pg/d stop -m immediate\" >/dev/null 2>&1;rm -rf /tmp/pg;mkdir -p /tmp/pg;chown postgres /tmp/pg;su postgres -c \"$B/initdb -D /tmp/pg/d -A trust >/dev/null && $B/pg_ctl -D /tmp/pg/d -o '-k /tmp/pg -p 5499 -c listen_addresses=' -l /tmp/pg/log -w start >/dev/null\"",shell=True)
print(q(open('/home/claude/happymusic/test/stub.sql').read()+"create role service_role nologin;create or replace function auth.uid() returns uuid language sql stable as $$ select coalesce(nullif(current_setting('request.jwt.claim.sub',true),''),nullif(current_setting('t.uid',true),''))::uuid $$;"))
for f in('schema','talk_v2'):print(f,q(open(S+f+'.sql').read())[:200])
print('push',q(open(S+'talk_push.sql').read().replace('create extension if not exists pg_net;',"create schema net;create function net.http_post(url text,body jsonb,headers jsonb,timeout_milliseconds int) returns bigint language sql as $$ select 1::bigint $$;"))[:200])
print(q("""create schema web_priv;create schema pk_priv;create table web_priv.users(id uuid primary key default gen_random_uuid(),uname text);create table web_priv.sessions(th text primary key,uid uuid references web_priv.users(id) on delete cascade,exp timestamptz not null);
create function web_priv.th(p text) returns text language sql immutable set search_path='' as $$ select encode(extensions.digest(convert_to(coalesce(p,''),'UTF8'),'sha256'),'hex') $$;
create function pk_priv.web_uid(p_token text) returns uuid language sql stable set search_path='' as $$ select uid from web_priv.sessions where th=web_priv.th(p_token) and exp>now() $$;"""))
U={n:f'00000000-0000-0000-0000-00000000000{i}' for i,n in enumerate(['ad','bo','ci','da'],1)}
A=lambda u,s:q(f"set role authenticated;set t.uid='{U[u]}';{s}");N=lambda s:q('set role anon;'+s)
q(';'.join(f"insert into auth.users values('{v}')" for v in U.values()));A('ad',"select hm_join('관리')")
for n in('bo','ci','da'):q(f"insert into hm_profiles(id,nick) values('{U[n]}','{n}')")
q(f"select hm_link('{U['bo']}','{U['ci']}');select hm_link('{U['bo']}','{U['da']}')")
pre=A('bo',f"select hm_dm('{U['ci']}')");e=q(open(S+'web_e2e.sql').read());ok('설치됨',not e.startswith('ERR'),e)
D={n:f'10000000-0000-0000-0000-00000000000{i}' for i,n in enumerate(['bo','ci','da','bo2'],1)};P=lambda c:c*87;W=lambda c:c*167
ds=lambda u,d,c,k='app':A(u,f"select hm_dev_set('{D[d]}','{P(c)}','{k}')")
RD=lambda u,r:js(A(u,f"select hm_room_devs('{r}')"));KP=lambda u,r,v,n,ks:A(u,f"select hm_key_put('{r}',{v},{str(n).lower()},'{json.dumps([dict(d=D.get(d,d),w=w) for d,w in ks])}')");KS=lambda u,d:js(A(u,f"select hm_keys('{D.get(d,d)}')"))
ok('친구가 아직 준비 안 되면 암호화 안 함',ds('bo','bo','A')=='t' and RD('bo',pre)['ok'] is False,RD('bo',pre));ds('ci','ci','B')
r=RD('bo',pre);ok('둘 다 준비되면 켜짐',r['ok'] and r['old'] and r['kv']==0 and len(r['devs'])==2,r)
ok('남의 기기 번호는 못 씀',ds('da','bo','C')=='f' and KS('da','bo')=={'ok':False});ok('새 열쇠',KP('bo',pre,1,True,[('bo',W('a')),('ci',W('b'))])=='t');ok('동시에 만들면 하나만',KP('ci',pre,1,True,[('ci',W('c'))])=='f')
ok('각자 자기 것만 받음',KS('ci','ci')['keys']==[{'r':pre,'v':1,'w':W('b')}],KS('ci','ci'));ok('남은 못 건드림','not_allowed' in KP('da',pre,2,True,[]) and 'ERR' in A('da','select * from hm_rk') and 'ERR' in A('ci','select * from hm_dev'))
ds('bo','bo2','D','pc');k=KS('ci','ci')['need'];ok('새 기기가 생기면 가진 기기가 대신 감쌈',k==[{'r':pre,'v':1,'d':D['bo2'],'p':P('D')}],k);ok('감싼 뒤 새 기기가 받음',KP('ci',pre,1,False,[('bo2',W('e'))])=='t' and KS('bo','bo2')['keys'][0]['w']==W('e') and not RD('bo',pre)['old'])
g=A('bo',f"select hm_group_new('방',array['{U['ci']}','{U['da']}']::uuid[])");ds('da','da','E');r=RD('bo',g);ok('단톡방도',r['ok'] and r['old'] and len(r['devs'])==4,r)
KP('bo',g,1,True,[(d,W('f')) for d in('bo','ci','da')]);A('da',f"select hm_leave('{g}')");ok('나가면 새 열쇠 필요, 나간 사람은 열쇠도 안 줌',RD('bo',g)['old'] and KS('da','da')['keys']==[],KS('da','da'))
KP('bo',g,2,True,[('bo',W('g')),('ci',W('g'))]);A('bo',f"select hm_group_invite('{g}',array['{U['da']}']::uuid[])");ok('새로 온 사람에게 예전 열쇠는 안 감',not any(x['d']==D['da'] for x in KS('bo','bo')['need']) and RD('bo',g)['old'],KS('bo','bo')['need'])
KP('bo',g,3,True,[('bo',W('h')),('ci',W('h'))]);ok('지금 열쇠는 감',[x['v'] for x in KS('bo','bo')['need'] if x['d']==D['da']]==[3])
L='🔒 x ⁣';ok('암호문은 길어도 되고 보통 글은 4000자까지',A('bo',f"insert into hm_messages(room_id,sender,body) values('{pre}','{U['bo']}','{L}'||repeat('a',20000)) returning id").isdigit() and 'ERR' in A('bo',f"insert into hm_messages(room_id,sender,body) values('{pre}','{U['bo']}',repeat('a',4001))"))
m=q("select max(id) from hm_messages");q(f"insert into hm_priv.jobs(msg,key) values({m},'k') on conflict(msg) do update set key='k'");j=js(q(f"select hm_push_job({m},'k')"));ok('알림에 암호문이 안 나감',j.get('body')=='🔒 새 메시지가 왔어요',j)
# 웹
q("insert into web_priv.users values('20000000-0000-0000-0000-000000000001','webid');insert into web_priv.sessions select web_priv.th(t),'20000000-0000-0000-0000-000000000001',now()+interval '1 day' from unnest(array['tok','tok2']) t")
H=lambda s:hashlib.sha256(s.encode()).hexdigest();new=lambda t='tok',sk='sk':js(N(f"select web_tk_new('{t}','{H(sk)}','{P('W')}')"));T=lambda fn,a={},t='tok',sk='sk':js(N(f"select web_tk('{t}','{sk}','{fn}','{json.dumps(a)}')"))
OK=lambda u,c,n,ks=[]:js(A(u,f"select web_tk_ok('{c}',{n},'{json.dumps(ks)}')"));SEE=lambda u,c:js(A(u,f"select web_tk_see('{c}')"))
n=new();ok('QR 49초',n['ok'] and n['sec']==49 and 10<=n['num']<=99 and len(n['code'])==40,n);ok('로그인 안 한 웹은 못 만듦',new('zzz')['err']=='out');ok('인증 전에는 못 씀',T('hm_rooms')['err']=='link')
s=SEE('bo',n['code']);ok('앱에는 숫자를 안 알려 줌',s['ok'] and s['web']=='webid' and 'num' not in s and 47<=s['sec']<=49,s);ok('숫자 틀리면 거절하고 QR 폐기',OK('bo',n['code'],n['num']%90+10 if n['num']%90+10!=n['num'] else 11)['err']=='num' and OK('bo',n['code'],n['num'])['err']=='old')
n=new();q("update web_priv.tk_req set exp=now()-interval '1 second'");ok('49초 지나면 못 씀',OK('bo',n['code'],n['num'])['err']=='old' and SEE('bo',n['code'])['err']=='old')
n=new();x=OK('bo',n['code'],n['num'],[dict(r=pre,v=1,w=W('z')),dict(r=pre,v=9,w=W('z'))]);ok('맞으면 열림',x['ok'],x);me=T('hm_me');ok('내 정보, 관리자 권한은 없음',me['ok'] and me['r']['id']==U['bo'] and me['r']['role']=='member',me);ok('같은 QR 두 번 못 씀',OK('bo',n['code'],n['num'])['err']=='old')
ok('다른 창·다른 비밀로는 못 씀',T('hm_rooms',sk='no')['err']=='link' and T('hm_rooms',t='tok2')['err']=='link');ok('웹 창이 자기 열쇠를 받음',[k['w'] for k in T('hm_keys')['r']['keys']]==[W('z')],T('hm_keys'))
r=T('hm_rooms')['r'];ok('방 목록',len(r)==2,r);ms=T('msgs',dict(room=pre))['r'];ok('대화 읽기',len(ms)==1);ok('못 들어간 방은 안 보이고 못 보냄',T('msgs',dict(room=A('ci','select hm_self()')))['r']==[] and not T('send',dict(room=A('ci','select hm_self()'),body='x'))['ok'])
x=T('send',dict(room=pre,body='안녕'));ok('보내기',x['ok'] and x['r'][0]['sender']==U['bo'],x);ok('이어 받기',len(T('msgs',dict(room=pre,gt=ms[0]['id']))['r'])==1)
ci=js(A('ci',f"insert into hm_messages(room_id,sender,body) values('{pre}','{U['ci']}','답') returning id"));ok('남의 글은 웹에서 못 지움',not T('hm_delete_message',dict(p_id=ci))['ok'] and T('hm_delete_message',dict(p_id=x['r'][0]['id']))['ok'])
ok('관리 기능은 웹에 없음',all(T(f)['err']=='fn' for f in('hm_admin_people','hm_create_invite','hm_admin_settings','hm_push_set')))
ok('앱에서 연결 수 보고 끊기',js(A('bo','select hm_web_set()'))['n']==1 and js(A('bo','select hm_web_set(null,true)'))['n']==0 and T('hm_me')['err']=='link' and q("select count(*) from hm_dev where kind='web'")=='0')
def link():
    n=new();return OK('bo',n['code'],n['num'])['ok']
ok('다시 연결',link());q("update web_priv.tk_ses set seen=now()-interval '11 minutes'");ok('10분 안 쓰면 끊김',T('hm_me')['err']=='link' and q('select count(*) from web_priv.tk_ses')=='0')
link();q("update web_priv.tk_ses set at=now()-interval '13 hours'");ok('12시간 지나면 끊김',T('hm_me')['err']=='link')
link();T('bye');ok('웹에서 잠그기',T('hm_me')['err']=='link')
link();A('bo','select hm_web_set(false)');n=new();ok('꺼 두면 웹에서 못 엶',T('hm_me')['err']=='link' and SEE('bo',n['code'])['err']=='no' and OK('bo',n['code'],n['num'])['err']=='no');A('bo','select hm_web_set(true)')
ok('관리자만 전체 끄기','not_allowed' in A('bo','select hm_web_set(null,false,false)') and link() and js(A('ad','select hm_web_set(null,false,false)'))['all'] is False and T('hm_me')['err']=='link' and new()['err']=='off');A('ad','select hm_web_set(null,false,true)')
link();q("delete from web_priv.sessions where th=web_priv.th('tok')");ok('웹 로그아웃하면 같이 끊김',T('hm_me')['err']=='out' and q('select count(*) from web_priv.tk_ses')=='0' and q("select count(*) from hm_dev where kind='web'")=='0')
for _ in range(25):z=new('tok2')
ok('QR 마구 만들기 제한',z.get('err')=='slow',z)
ok('아무나 못 부름',all('ERR' in N(f'select {f}') for f in("hm_keys(null)","web_tk_ok('a',1,'[]')","web_tk_see('a')","hm_dev_set(null,'a','app')","hm_web_set()")) and 'ERR' in A('bo',"select hm_dev_live(null)") and 'ERR' in A('bo','select * from web_priv.tk_ses'))
print('fails',F)
