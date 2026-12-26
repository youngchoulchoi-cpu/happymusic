import asyncio,json,subprocess,os,urllib.request,urllib.error,mimetypes,re
from playwright.async_api import async_playwright
K=os.environ['K'];S='https://youngchoulchoi-cpu.github.io';F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:400],flush=True)
def fn(body,h={}):
    q=urllib.request.Request('http://127.0.0.1:8455/',data=json.dumps(body).encode(),headers={'origin':S,'content-type':'application/json',**h})
    try:
        with urllib.request.urlopen(q) as r:return json.loads(r.read())
    except urllib.error.HTTPError as e:return json.loads(e.read())
CF="window.turnstile={render:function(q,o){setTimeout(function(){o.callback('tok')},200);return 'w1'},remove:function(){}}"
async def WF(g,x,timeout=30000):
    for _ in range(timeout//100):
        try:
            if await g.evaluate('()=>!!('+x+')'):return
        except Exception as e:
            if 'context' not in str(e) and 'navig' not in str(e):raise
        await asyncio.sleep(.1)
    raise Exception('wait '+x[:80]+' | '+str(await g.evaluate("()=>document.body.innerText.slice(0,300)")))
async def main():
  sv=subprocess.Popen(['node','pk79_srv.mjs'],env={**os.environ},stdout=subprocess.PIPE);sv.stdout.readline()
  async with async_playwright() as p:
    b=await p.chromium.launch();ext=[];last=[]
    async def route(r):
        u=r.request.url;m=r.request.method;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'}
        if u.startswith(S+'/happymusic/'):
            f=u[len(S+'/happymusic/'):].split('?')[0].split('#')[0];f='/home/claude/site/'+(f+'index.html' if f=='' or f.endswith('/') else f)
            if not os.path.exists(f):return await r.fulfill(status=404)
            return await r.fulfill(body=open(f,'rb').read(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
        if u.startswith('http://127.0.0.1:47831/') or u.startswith('https://appassets.androidplatform.net/'):return await r.fulfill(body=open('/home/claude/glass.html','rb').read(),content_type='text/html; charset=utf-8')
        if 'hm-passkey' in u:
            q=urllib.request.Request('http://127.0.0.1:8455/',method=m,data=r.request.post_data_buffer if m=='POST' else None,headers={k:v for k,v in (await r.request.all_headers()).items() if k in('origin','content-type','authorization','apikey')})
            if m=='POST':last.append(json.loads(r.request.post_data))
            x=urllib.request.urlopen(q);return await r.fulfill(status=x.status,headers=dict(x.headers),body=x.read())
        if 'turnstile/v0' in u:return await r.fulfill(content_type='text/javascript',body=CF)
        if 'web-human' in u:return await r.fulfill(headers=h,body=json.dumps({'ok':True,'pass':'p'*48}))
        if 'web-altcha' in u:
            if m=='GET':return await r.fulfill(headers=h,body=subprocess.run(['node','/tmp/alt/cli.mjs','new'],capture_output=True,text=True).stdout)
            return await r.fulfill(headers=h,body=json.dumps({'ok':True,'pass':'p'*48}))
        if 'webacc_check' in u:return await r.fulfill(headers=h,body=json.dumps({'ok':True,'uid':'w1','name':'hmtest','exp':4102444800,'key':K}))
        if '/rpc/webacc_' in u:return await r.fulfill(headers=h,body=json.dumps({'ok':True,'token':'a'*64,'uid':'w1','name':'hmtest','exp':4102444800,'key':K}))
        if 'supabase.co' in u:
            if m=='OPTIONS':return await r.fulfill(status=204,headers=h)
            if 'token?grant' in u:return await r.fulfill(headers=h,body=json.dumps({'access_token':'eyJgood','refresh_token':'r','expires_in':3600,'user':{'id':'t1','email':'me@x.kr'}}))
            me={'id':'t1','nick':'최윤우','role':'admin','status':'active','friend':False}
            return await r.fulfill(headers=h,body=json.dumps(me if 'hm_me' in u else [me] if 'hm_people' in u else [{'members_can_invite':False,'max_file_mb':20}] if 'hm_settings' in u else [{'id':'r1','kind':'self'}] if 'hm_rooms' in u else {'has_admin':True} if 'hm_status' in u else None))
        await r.abort()
    async def ctx(**k):
        c=await b.new_context(locale='ko-KR',service_workers='block',**k);await c.route('**/*',route);return c
    async def va(c,g):
        s=await c.new_cdp_session(g);await s.send('WebAuthn.enable',{'enableUI':False});a=await s.send('WebAuthn.addVirtualAuthenticator',{'options':{'protocol':'ctap2','transport':'internal','hasResidentKey':True,'hasUserVerification':True,'isUserVerified':True,'automaticPresenceSimulation':True}});return s,a['authenticatorId']
    PC="localStorage.tt2_updMan=JSON.stringify({talkUrl:'https://rcntvjtlmrircjcynuiv.supabase.co',talkKey:'sb_publishable_OBK-qqAb5xfn056S4hIFFQ_cHZ5PuMP'});localStorage.tt2_onboarded='true';window.HM_PC=true;window.Android=new Proxy({platform:'pc',isPC:()=>true,appVersion:()=>'2.2',scan:()=>'[]',openExternal:u=>{(window.__ext=window.__ext||[]).push(u)}},{get:(o,k)=>k in o?o[k]:undefined});"
    AN="localStorage.tt2_updMan=JSON.stringify({talkUrl:'https://rcntvjtlmrircjcynuiv.supabase.co',talkKey:'sb_publishable_OBK-qqAb5xfn056S4hIFFQ_cHZ5PuMP'});localStorage.tt2_onboarded='true';window.Android=new Proxy({pkg:()=>'com.happymusic.app',platform:()=>'android',appVersion:()=>'6.4',sdk:()=>34,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,pushInfo:()=>'{}',openExternal:u=>{(window.__ext=window.__ext||[]).push(u)},takeOpened:()=>{const x=window.__op||'';window.__op='';return x}},{get:(o,k)=>k in o?o[k]:undefined});"
    # ---------- 안드로이드: 앱 화면 + 바깥 브라우저
    c=await ctx(viewport={'width':390,'height':800});g=await c.new_page();g.on('pageerror',lambda e:print('PE',str(e)[:200]));await g.add_init_script(AN)
    await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_timeout(2500)
    await g.evaluate("document.getElementById('gear').click()");await g.wait_for_timeout(500);ok('설정에 패스키 칸',await g.is_visible('#pkSetGo'));await g.locator('#pkSetF').scroll_into_view_if_needed();await g.screenshot(path='/tmp/pk_set.png')
    await g.click('#pkSetGo');await g.wait_for_selector('#tkAuthF');ok('로그인 전이면 로그인 화면, 패스키 버튼 있음',await g.is_visible('[data-a=pkin]'));await g.screenshot(path='/tmp/pk_auth.png')
    await g.fill('#tkAE','me@x.kr');await g.fill('#tkAP','abcdef12');await g.click('#tkAuthGo');await g.wait_for_selector('[data-a=pknever]',timeout=9000);ok('비밀번호 로그인 뒤 선택 안내',True);await g.screenshot(path='/tmp/pk_ask.png')
    await g.click('[data-a=pkmk]');await WF(g,'window.__ext&&window.__ext.length');u=(await g.evaluate('window.__ext.pop()'));ok('바깥 브라우저로 여는 주소',u.startswith(S+'/happymusic/passkey/#t='),u)
    w=await c.new_page();w.on('pageerror',lambda e:print('PE2',str(e)[:200]));w.on('console',lambda m:m.type=='error' and print('CE',m.text[:200]));cd,aid=await va(c,w)
    nav=[];w.on('request',lambda r:r.url.startswith('happymusic') and nav.append(r.url));cd.on('Page.frameRequestedNavigation',lambda e:nav.append(e['url']));await cd.send('Page.enable')
    await w.goto(u);ok('주소에서 표가 지워짐','#' not in w.url,w.url);await w.screenshot(path='/tmp/pk_make.png');await w.click('#go');await WF(w,"document.getElementById('h').textContent.includes('만들었어요')",timeout=8000);await w.wait_for_timeout(300)
    ok('만들기 뒤 앱으로 돌아가기',any('passkey?r=1' in x for x in nav),nav)
    n=len((await cd.send('WebAuthn.getCredentials',{'authenticatorId':aid}))['credentials']);ok('기기에 패스키 1개',n==1,n)
    await g.evaluate("window.__op='happymusic://passkey?r=1';window.onAndroidOpen()");await g.wait_for_timeout(500);await g.evaluate("window.__tk.tkShow('me')");await g.wait_for_selector('[data-a=pkdel]');ok('내 정보에 목록',True);await g.locator('#tkPkC').scroll_into_view_if_needed();await g.screenshot(path='/tmp/pk_me.png')
    # 로그아웃 → 패스키 로그인
    await g.evaluate("window.__tk.tkLogout()");await g.wait_for_selector('[data-a=pkin]');await g.click('[data-a=pkin]');await WF(g,'window.__ext.length');u=await g.evaluate('window.__ext.pop()');nav.clear()
    await w.goto(u);await w.click('#go');await WF(w,"document.getElementById('h').textContent.includes('확인했어요')",timeout=8000);await w.wait_for_timeout(300);lk=[x for x in nav if 'k=' in x][0];print(re.sub('[0-9a-f]{20,}','…',lk));used=last[-1]
    ok('같은 답 다시 쓰기 거절',fn(used).get('ok') is False,'')
    code=re.search('k=([0-9a-f]+)',lk)[1]
    bad=lk[:-4]+'0000' if not lk.endswith('0000') else lk[:-4]+'1111'
    await g.evaluate("u=>{window.__op=u;window.onAndroidOpen()}",bad);await g.wait_for_timeout(500);ok('짝이 다른 링크는 무시',not await g.evaluate('!!window.__tk.TK.ses'))
    await g.evaluate("u=>{window.__op=u;window.onAndroidOpen()}",lk);await WF(g,'window.__tk.TK.ses&&window.__tk.TK.me',timeout=6000);ok('해피톡 로그인 됨',await g.evaluate('window.__tk.TK.view')=='chats')
    ok('교환권 두 번은 안 됨',fn({'a':'redeem','code':code,'v':'0'*64}).get('ok') is False)
    ok('남의 표·잘못된 요청 거절',fn({'a':'reg','ticket':'f'*64})['err']=='old' and fn({'a':'list'})['err']=='out' and fn({'a':'ticket'},{'authorization':'Bearer eyJbad'})['err']=='out' and fn({'a':'constructor'})['err']=='bad')
    # 웹
    w2=w;await w2.goto(S+'/happymusic/');await w2.wait_for_selector('#pk:not([hidden])',timeout=9000);await w2.screenshot(path='/tmp/pk_web.png')
    await w2.click('#pk');await WF(w2,"document.getElementById('msg').textContent.includes('해피톡용')",timeout=40000);ok('웹에서 해피톡 패스키는 거절',True)
    await w2.fill('#id','hmtest');await w2.fill('#pw','abcdef12');await w2.click('#go');await w2.wait_for_selector('#aw [data-v=ask]:not([hidden])',timeout=20000);ok('웹 로그인 뒤 선택 안내',True);await w2.screenshot(path='/tmp/pk_webask.png')
    await w2.click('[data-v=ask] [data-a=mk]');await w2.wait_for_selector('#awL button',timeout=9000);ok('웹 패스키 만들고 목록',True);await w2.screenshot(path='/tmp/pk_weblist.png')
    await w2.evaluate("async()=>{localStorage.removeItem('hmw_s');sessionStorage.clear()}")
    k=(await cd.send('WebAuthn.getCredentials',{'authenticatorId':aid}))['credentials']
    talk=[x for x in k if '해피톡' in (x.get('userName') or '')];
    for x in talk:await cd.send('WebAuthn.removeCredential',{'authenticatorId':aid,'credentialId':x['credentialId']})
    if not talk:print('이름 없음',[x.keys() for x in k][:1])
    await w2.goto(S+'/happymusic/');await w2.wait_for_selector('#pk:not([hidden])',timeout=9000);await w2.click('#pk');await w2.wait_for_selector('#awB',timeout=40000);ok('웹 패스키 로그인',True);await w2.wait_for_timeout(1800);ok('패스키로 들어오면 다시 안 물어봄',await w2.locator('#aw').is_hidden())
    await c.close()
    # ---------- PC: 앱 안 작은 창
    c=await ctx(viewport={'width':1100,'height':760});g=await c.new_page();g.on('pageerror',lambda e:print('PE',str(e)[:200]));await g.add_init_script(PC);await va(c,g);await g.goto('http://127.0.0.1:47831/');await g.wait_for_timeout(2000);pass
    await g.evaluate("window.__tk.TK.ses={access_token:'eyJgood',refresh_token:'r',expires_at:4102444800,uid:'t1',email:'me@x.kr'};window.__tk.openTalk('me')");await g.wait_for_selector('[data-a=pkmk]');await g.click('[data-a=pkmk]')
    fr=g.frame_locator('#tkPkW iframe');await fr.locator('#go').click();await g.wait_for_selector('#tkPkW',state='detached',timeout=9000);ok('PC 앱 안에서 만들기',True)
    await g.evaluate("window.__tk.tkLogout()");await g.wait_for_selector('[data-a=pkin]');await g.click('[data-a=pkin]');await fr.locator('#go').wait_for();await g.wait_for_timeout(500);await g.screenshot(path='/tmp/pk_pc.png');await fr.locator('#go').click();await WF(g,'window.__tk.TK.ses&&window.__tk.TK.me',timeout=9000);ok('PC 패스키 로그인',True)
    await c.close();await b.close()
  sv.kill();print('fails',F)
asyncio.run(main())
