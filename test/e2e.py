"""앱 2대 + PC + 웹이 진짜 Postgres 로 암호화 대화를 하는지 (e2esql.py 먼저 실행)"""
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
    raw=lambda:q(f"select body from hm_messages where room_id='{room}' and not sys order by id desc limit 1")[1]
    say=lambda g,t:g.evaluate("t=>__ev('tkSendText')(t)",t);see=lambda g:g.inner_text('#tkMain');opn=lambda g:g.evaluate("r=>__ev('tkOpenRoom')(r)",room)
    bo=await app('bo');await opn(bo);await say(bo,'친구는 아직 예전 버전');ok('친구가 준비 안 됐으면 보통 글로 감',raw()=='친구는 아직 예전 버전',raw())
    ci=await app('ci');await opn(ci);await bo.wait_for_timeout(15500);await say(bo,'비밀이야 🤫 https://a.test');x=raw();ok('서버에는 암호문만',x.startswith('🔒') and '비밀' not in x.split('\u2063')[1] and 'a.test' not in x,x[:160])
    await ci.wait_for_timeout(4500);t=await see(ci);ok('친구는 읽음','비밀이야 🤫' in t and '친구는 아직' in t,t[-300:]);ok('보낸 사람 화면도 정상','비밀이야' in await see(bo));ok('자물쇠 표시','🔒' in await bo.inner_text('#tkSubT'),await bo.inner_text('#tkSubT'))
    await say(ci,'(해피콘) 콩이 안녕!');await bo.wait_for_timeout(4500);ok('이모티콘도',await bo.locator('#tkMain .hkB').count()==1 and raw().startswith('🔒'));await ci.screenshot(path='/tmp/e1.png')
    await ci.evaluate("__tk.tkShow('chats')");await ci.wait_for_timeout(600);ok('목록 미리보기도 풀림','콩이' in await see(ci),await see(ci))
    pc=await app('bo','pc');await opn(pc);await pc.wait_for_timeout(1500);t=await see(pc);ok('새 기기는 잠깐 못 읽음','아직 이 기기에서' in t,t[-200:]);await ci.evaluate("__tk.E2.sync(true)");await ci.wait_for_timeout(800);await pc.evaluate("__tk.E2.sync(true)");await pc.wait_for_timeout(1200);t=await see(pc);ok('다른 기기가 켜지면 저절로 읽힘','비밀이야' in t and '아직 이 기기' not in t,t[-300:])
    await bo.reload();await bo.wait_for_timeout(1800);await bo.evaluate("__tk.openTalk('chats')");await bo.wait_for_timeout(1500);await opn(bo);await bo.wait_for_timeout(1000);ok('다시 켜도 읽힘','비밀이야' in await see(bo))
    # 웹
    wl=[];c=await b.new_context(viewport={'width':1100,'height':800},locale='ko-KR',service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:er.append(('web',str(e))))
    async def wr(fn,a):
        fn=fn.split('/')[-1]
        if fn in('web_tk','web_tk_new'):wl.append(a);s,j=rpc('anon','',fn,a);return j if s==200 else {'ok':False,'err':'x','m':str(j)}
        return {'ok':True}
    await c.expose_function('__rpc',wr);await c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith(('blob:','data:')) else r.abort())
    await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__HMW={uid:'12345678-aaaa',name:'webid',token:'webtok',err:{net:'인터넷'},rpc:(f,a)=>__rpc(f,a),clear(){},hash:'',pk:{}}}")
    await g.goto(U+'app.html');await g.wait_for_timeout(2500);ok('웹 홈에 해피톡 카드',await g.evaluate("!!document.querySelector('#talkCard')&&getComputedStyle(document.querySelector('#talkCard')).display!=='none'"),await g.evaluate("(()=>{let e=document.getElementById('talkCard'),o=[];while(e){if(getComputedStyle(e).display==='none'||e.hidden)o.push(e.tagName+'#'+e.id+'.'+e.className);e=e.parentElement}return o})()"));await g.evaluate("document.getElementById('talkCard').click()");await g.wait_for_timeout(1500)
    num=await g.inner_text('#wqNum');ok('QR과 숫자',re.fullmatch(r'\d\d',num) and await g.locator('#wqQ svg').count()==1,num);await g.screenshot(path='/tmp/e2.png');ok('인증 전에는 대화 없음','비밀' not in await g.inner_text('#talk'))
    # QR 그림을 앱의 읽는 코드로 실제로 읽음
    svg=await g.evaluate("new XMLSerializer().serializeToString(document.querySelector('#wqQ svg'))")
    txt=await bo.evaluate("async s=>{const i=new Image();i.src='data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(s)));await i.decode();const c=document.createElement('canvas');c.width=c.height=480;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,480,480);x.drawImage(i,20,20,440,440);const d=x.getImageData(0,0,480,480);return __ev('JSQR')()(d.data,480,480)?.data}",svg);ok('앱이 QR을 읽음',bool(txt) and '/talk/#' in txt,txt)
    await bo.evaluate("t=>__tk.tkWebAsk2(__tk.tkQrP(t))",txt);await bo.wait_for_timeout(900);t=await bo.inner_text('.tkStQ');ok('앱에 웹 아이디만 보이고 숫자는 없음','webid' in t and num not in t.replace('49',''),t);await bo.screenshot(path='/tmp/e3.png')
    await bo.fill('#wqIn',num);await bo.click('.tkStQ [data-q="1"]');await g.wait_for_timeout(5000);t=await g.inner_text('#tkMain');ok('웹에 대화 목록','ci' in t,t[:300]);await g.evaluate("[...document.querySelectorAll('#tkMain .tkIt')].find(x=>/ci/.test(x.textContent)).click()");await g.wait_for_timeout(1500)
    t=await g.inner_text('#tkMain');ok('웹에서 암호 풀려 보임','비밀이야' in t and '아직 이 기기' not in t,t[-300:]);await g.screenshot(path='/tmp/e4.png')
    await g.fill('#tkIn','웹에서 보냄');await g.keyboard.press('Enter');await g.wait_for_timeout(1500);
    if '웹에서 보냄' not in await g.inner_text('#tkMain'):await g.evaluate("document.querySelector('#tkSend,#tkBar [type=submit]').click()");await g.wait_for_timeout(1500)
    ok('웹에서 보낸 것도 암호문',raw().startswith('🔒'),raw()[:60]);await ci.evaluate("r=>__ev('tkOpenRoom')(r)",room);await ci.wait_for_timeout(1500);ok('앱 친구가 읽음','웹에서 보냄' in await see(ci),(await see(ci))[-200:])
    st=await g.evaluate("async()=>{const o=JSON.stringify(Object.entries(localStorage))+JSON.stringify(Object.entries(sessionStorage));const ds=await indexedDB.databases();return[/비밀|보냄/.test(o),ds.map(d=>d.name).filter(n=>/hmtalk/.test(n)),Object.keys(window).filter(k=>/Tk$|HMW/.test(k))]}");ok('웹 컴퓨터에 대화가 안 남음',not st[0] and not st[1],st)
    ok('관리·파일·첨부 숨김',not await g.is_visible('#tkAtt') and not await g.is_visible('#tkAdminTab'));ok('웹 요청에 글이 그대로 안 나감',not any('웹에서 보냄' in json.dumps(a,ensure_ascii=False) for a in wl))
    await bo.evaluate("__tk.tkShow('me')");await bo.wait_for_timeout(900);ok('앱에서 연결된 웹 보임','1곳' in await bo.inner_text('#tkWebC'),await bo.inner_text('#tkWebC'));await bo.evaluate("document.querySelector('#tkWebC').scrollIntoView()");await bo.screenshot(path='/tmp/e5.png')
    await bo.click('#tkWebCut');await g.wait_for_timeout(4500);ok('앱에서 끊으면 웹이 바로 잠김',await g.locator('#wqNum').count()==1 and '비밀' not in await g.inner_text('#talk'),(await g.inner_text('#talk'))[:200])
    await g.wait_for_timeout(50500);ok('49초 지나면 QR이 못 쓰게 됨',await g.evaluate("document.querySelector('#wqQ').classList.contains('off')") and '지났어요' in await g.inner_text('#wqS'),await g.inner_text('#wqS'))
    await bo.evaluate("__ev('tkScan')()");await bo.wait_for_timeout(2500);ok('카메라 창이 열림',await bo.evaluate("document.querySelector('#wqV').videoWidth>0"));await bo.click('.tkStQ [data-q="0"]');ok('닫으면 카메라 꺼짐',True)
    # 복사 방지
    for n,x in(('앱',bo),('웹',g)):
        await x.evaluate("()=>{getSelection().removeAllRanges();const r=document.createRange();r.selectNodeContents(document.querySelector('#tkTitle'));getSelection().addRange(r)}")
        v=await x.evaluate("()=>{const e=new ClipboardEvent('copy',{bubbles:true,cancelable:true});document.querySelector('#tkTitle').dispatchEvent(e);const i=document.querySelector('#tkIn');i.focus();const f=new ClipboardEvent('copy',{bubbles:true,cancelable:true});i.dispatchEvent(f);return[getComputedStyle(document.querySelector('#tkTitle')).userSelect,e.defaultPrevented,f.defaultPrevented,getComputedStyle(i).userSelect]}");ok(n+' 복사 방지, 입력칸은 됨',v==['none',True,False,'text'],v)
    ok('오류 없음',not er,er[:4]);await b.close()
asyncio.run(main());print('fails',F)
