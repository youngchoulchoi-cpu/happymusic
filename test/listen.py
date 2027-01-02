"""친구랑 같이 듣기: 진짜 Postgres + 앱 2대 (e2esql.py 먼저 실행)"""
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
print('sql',q(open('/home/claude/happymusic/supabase/listen.sql').read()))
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
    bo=await app('bo');await opn(bo);ci=await app('ci');await opn(ci);await W(15500)
    T=await bo.evaluate("__ev('tracks').map(t=>t.id)");ok('노래 있음',len(T)>=3)
    await bo.evaluate("t=>{__ev('playFrom')(__ev('tracks'),t)}",T[1]);await W(2500);ok('단추 보임',await bo.evaluate("!tkLt.hidden"));await bo.click('#tkLt');await W(600);ok('먼저 물어봄',await bo.evaluate("!aDlg.hidden"));await bo.click('#aOk');await W(1500)
    x=q('select d from hm_listen')[1];ok('서버에는 암호문만',x.startswith('🔒') and '네온' not in x,x[:80]);ok('시작한 쪽 표시','기다리는' in (await P(bo))['b'],await P(bo))
    await ci.wait_for_selector('#tkMain [data-ltj]',timeout=9000);await ci.screenshot(path='/tmp/lt1.png');await ci.click('#tkMain [data-ltj]');await W(3500);a,c=await P(bo),await P(ci);ok('같은 곡을 같은 위치로',a['c']==c['c'] and abs(a['p']-c['p'])<1 and not c['x'],(a,c));print('차이',round(a['p']-c['p'],2));ok('듣는 쪽 표시','같이 듣는 중' in c['b'],c)
    await bo.evaluate("__ev('audio').currentTime=40");await W(4500);a,c=await P(bo),await P(ci);ok('앞으로 넘겨도 따라옴',abs(a['p']-c['p'])<1 and c['p']>40,(a,c));print('차이',round(a['p']-c['p'],2))
    await bo.evaluate("__ev('audio').pause()");await W(4500);c=await P(ci);ok('멈추면 같이 멈춤',c['x'] and not c['h'],c);await bo.evaluate("__ev('play')()");await W(4500);ok('다시 틀면 같이 나옴',not (await P(ci))['x'])
    await bo.evaluate("t=>__ev('go')(t)",T[2]);await W(5000);a,c=await P(bo),await P(ci);ok('다음 곡도 따라옴',c['c']==T[2] and abs(a['p']-c['p'])<1,(a,c))
    await W(6000);a=await P(bo);ok('친구 이름 나옴','ci' in a['b'],a);await bo.screenshot(path='/tmp/lt2.png');await ci.screenshot(path='/tmp/lt3.png')
    await ci.evaluate("__ev('audio').pause()");await W(4000);c=await P(ci);ok('내가 멈추면 안 끌려감',c['x'] and c['h'] and '다시 맞추기' in c['b'],c);await ci.click('#ltRe');await W(2500);a,c=await P(bo),await P(ci);ok('다시 맞추기',not c['x'] and abs(a['p']-c['p'])<1.2,(a,c))
    await ci.evaluate("__ev('closeTalk')()");await W(300);ok('홈 화면에도 표시',await ci.evaluate("ltBar.parentNode.id==='home'&&ltBar.offsetHeight>30"));await ci.screenshot(path='/tmp/lt4.png')
    await ci.evaluate("t=>{const l=__ev('tracks');l.splice(l.findIndex(x=>x.id===t),1)}",T[0]);await bo.evaluate("t=>__ev('go')(t)",T[0]);await W(5000);c=await P(ci);ok('없는 노래면 안내하고 멈춤','없어요' in c['b'] and c['x'],c);await W(9000);ok('시작한 쪽에도 알림','없어서' in (await P(bo))['b'],await P(bo))
    m=lambda i:ci.evaluate("i=>{const x=__lt.match(i);return x?x.title:null}",i);ok('이름이 조금 달라도 찾음',await m({'t':'네온 드라이브 (Official Audio)','a':'turntable','l':0})=='네온 드라이브');ok('다른 가수 같은 제목은 아님',await m({'t':'네온 드라이브','a':'다른사람','l':999})is None)
    await bo.click('#ltX');await W(4500);c=await P(ci);ok('끝내면 둘 다 끝',c['r']=='' and (await P(bo))['r']=='' and q('select count(*) from hm_listen')[1]=='0',c);ok('오류 없음',not er,er[:3]);await b.close()
asyncio.run(main());print('fails',F)
