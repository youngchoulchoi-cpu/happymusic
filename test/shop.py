"""장보기 목록 같이 쓰기: 진짜 Postgres + 앱 2대 (e2esql.py 먼저 실행)"""
import asyncio,json,re,subprocess,urllib.parse as up
src=open('/home/claude/happymusic/test/webfull100.py').read();exec(src.split("VIS=")[0])
HTML=open('/home/claude/glass.html').read().replace("window.__tk={E2,","window.__ev=s=>eval(s);window.__tk={E2,",1)
ID={n:f'00000000-0000-0000-0000-00000000000{i}' for i,n in enumerate(['ad','bo','ci','da'],1)}
def q(s):
    r=subprocess.run(['psql','-h','/tmp/pg','-p','5499','-U','postgres','-v','ON_ERROR_STOP=1','-qAt'],input=s,capture_output=True,text=True);return (0,r.stdout.strip()) if r.returncode==0 else (1,r.stderr.split('ERROR:')[-1].split('\n')[0].strip())
L=lambda v:'null' if v is None else str(v).lower() if isinstance(v,bool) else str(v) if isinstance(v,(int,float)) else "$q$"+(json.dumps(v) if isinstance(v,dict) or isinstance(v,list) and (not v or isinstance(v[0],dict)) else '{'+','.join(v)+'}' if isinstance(v,list) else str(v))+"$q$"
def rpc(role,uid,fn,a):
    st,x=q(f"set role {role};set t.uid='{uid}';select coalesce(json_agg(z),'[]') from (select * from public.{fn}({','.join(k+':='+L(v) for k,v in a.items())})) z")
    if st:return 400,{'message':x}
    j=json.loads(x);setof=fn in('hm_rooms','hm_people','hm_blocked')
    return 200,j if setof else (j[0].get(fn) if j else None)
q("delete from hm_dev;update hm_rooms set kv=0,kold=true;update hm_room_members set kv0=0;delete from hm_rk;delete from hm_messages;delete from web_priv.tk_try;insert into web_priv.sessions values(web_priv.th('webtok'),'20000000-0000-0000-0000-000000000001',now()+interval '1 day') on conflict do nothing")
print('sql',q(open('/home/claude/happymusic/supabase/shop.sql').read()))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);er=[]
    async def app(u,kind='android'):
        c=await b.new_context(viewport={'width':400,'height':860},locale='ko-KR',permissions=['clipboard-read','clipboard-write']);g=await c.new_page();g.on('pageerror',lambda e:er.append((u,str(e))))
        async def rt(r):
            x=r.request.url
            if x=='https://x.test/':return await r.fulfill(body=HTML,content_type='text/html; charset=utf-8')
            if 'rcntv' in x:
                path=up.unquote(x.split('.supabase.co')[1]);m=re.match(r'/rest/v1/rpc/(\w+)',path);H={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'}
                if r.request.method=='OPTIONS':return await r.fulfill(status=200,headers=H)
                if m:s,j=rpc('authenticated',ID[u],m[1],json.loads(r.request.post_data or '{}'))
                elif 'hm_settings' in path:s,j=200,[{'members_can_invite':False,'max_file_mb':20}]
                elif r.request.method=='POST' and path=='/rest/v1/hm_messages':
                    d=json.loads(r.request.post_data);e,o=q(f"set role authenticated;set t.uid='{ID[u]}';insert into hm_messages(room_id,sender,body) values({L(d['room_id'])},{L(d['sender'])},{L(d['body'])}) returning row_to_json(hm_messages)");s,j=(400,{'message':o}) if e else (201,[json.loads(o)])
                elif 'room_id=eq.' in path:
                    rm=re.search(r'room_id=eq\.([\w-]+)',path)[1];gt=re.search(r'id=gt\.(\d+)',path);lt=re.search(r'id=lt\.(\d+)',path)
                    e,o=q(f"set role authenticated;set t.uid='{ID[u]}';select coalesce(json_agg(z),'[]') from (select * from hm_messages where room_id='{rm}' {'and id>'+gt[1] if gt else ''} {'and id<'+lt[1] if lt else ''} order by id {'asc' if gt else 'desc'} limit 40) z");s,j=200,json.loads(o)
                else:s,j=200,[]
                return await r.fulfill(status=s,body=json.dumps(j),headers=H)
            await r.abort()
        await c.route('**/*',rt)
        await g.add_init_script("localStorage.tt2_updMan=JSON.stringify({talkUrl:'https://rcntvjtlmrircjcynuiv.supabase.co',talkKey:'sb_publishable_x'});localStorage.tt2_onboarded='true';localStorage.tt2_tkAskedN='true';if(!localStorage.tt2_tkSes)localStorage.tt2_tkSes=JSON.stringify({access_token:'a',refresh_token:'b',expires_at:9e9,email:'e',uid:'"+ID[u]+"'});window.Android=new Proxy({pkg:()=>'com.happymusic.app',platform:()=>'"+('pc' if kind=='pc' else 'android')+"',os:'win',appVersion:()=>'7.1',sdk:()=>34,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,pushInfo:()=>'{}',pushOn(){},pushOff(){}},{get:(o,k)=>k in o?o[k]:undefined})")
        await g.goto('https://x.test/');await g.wait_for_timeout(1800);await g.evaluate("__tk.openTalk('chats')");await g.wait_for_timeout(1800);return g
    R=json.loads(q(f"set role authenticated;set t.uid='{ID['bo']}';select json_agg(z) from (select id,peer_nick from hm_rooms()) z")[1]);room=next(x['id'] for x in R if x['peer_nick']=='ci')
    opn=lambda g:g.evaluate("r=>__ev('tkOpenRoom')(r)",room);P=lambda g:g.evaluate("({c:__ev('cur'),p:__ev('audio').currentTime,x:__ev('audio').paused,r:__lt.state().role,h:__lt.state().hold,b:ltBar.hidden?'':ltBar.innerText.replace(/\\n/g,' | ')})");W=lambda ms:bo.wait_for_timeout(ms)
    raw=lambda:q(f"select body from hm_messages where room_id='{room}' and not sys order by id desc limit 1")[1]
    bo=await app('bo');await opn(bo);ci=await app('ci');await opn(ci);await W(15500)
    for g in(bo,ci):await g.evaluate("r=>{__ev('closeTalk')();localStorage.tt2_shR=JSON.stringify('');__lf.open('shop')}",room);await g.wait_for_timeout(500);await g.select_option('#shR',room)
    await bo.fill('#shI','계란 한 판');await bo.press('#shI','Enter');await W(900);x=q('select t from hm_shop')[1];ok('서버에는 암호문만',x.startswith('🔒') and '계란' not in x,x[:60]);ok('내 화면','계란 한 판' in await bo.inner_text('#shL'),await bo.inner_text('#shL'))
    await W(5500);t=await ci.inner_text('#shL');ok('가족 화면에도 나옴','계란 한 판' in t and 'bo' in t,t);await ci.click('#shL .ck');await W(6000);ok('산 것 체크가 전달됨',await bo.locator('#shL .dn').count()==1)
    await bo.click('[data-l=clr]');await W(900);ok('지워짐',q('select count(*) from hm_shop')[1]=='0');st,er2=rpc('authenticated',ID['da'],'hm_shop_do',{'p_room':room,'p_op':'list'});ok('다른 사람은 못 봄',st==400 and 'not_allowed' in str(er2),er2);ok('표는 직접 못 읽음',q("set role authenticated;select * from hm_shop")[0]==1)
    await bo.evaluate("__lf.open('bill')");await bo.fill('#blT','30000');await bo.click('[data-l=tk]');await W(600);await bo.click(f'[data-l=to][data-v="{room}"]');await W(900);ok('더치페이가 암호화돼서 감',raw().startswith('🔒'));await ci.evaluate("__lf.cur()&&__ev('closeAll')();__tk.openTalk('chats')");await W(1500);await opn(ci);await W(1200);ok('친구가 읽음','15,000원' in await ci.inner_text('#tkMain'));ok('오류 없음',not er,er[:3]);await b.close()
asyncio.run(main());print('fails',F)
