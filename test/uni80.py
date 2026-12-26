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
GSI='''window.google={accounts:{id:{initialize:o=>{window.__o=o},renderButton:(d,o)=>{const b=document.createElement('div');b.id='fakeG';b.textContent='Google';b.style.cssText='padding:12px 30px;border:1px solid #999;border-radius:30px;background:#fff;color:#333';d.append(b)}}}}'''
def R(fn,b={}):return json.loads(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8455/rpc/'+fn,data=json.dumps(b).encode())).read())
async def main():
  sv=subprocess.Popen(['node','pk79_srv.mjs'],env={**os.environ},stdout=subprocess.PIPE);sv.stdout.readline()
  async with async_playwright() as p:
    b=await p.chromium.launch();ext=[];last=[];api=[]
    async def route(r):
        u=r.request.url;m=r.request.method;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'}
        if u.startswith(S+'/happymusic/'):
            f=u[len(S+'/happymusic/'):].split('?')[0].split('#')[0];f='/home/claude/site/'+(f+'index.html' if f=='' or f.endswith('/') else f)
            if not os.path.exists(f):return await r.fulfill(status=404)
            return await r.fulfill(body=open(f,'rb').read(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
        if u.startswith('http://127.0.0.1:47831/api/'):
            api.append((u.split('/api/')[1],r.request.post_data,(await r.request.all_headers()).get('x-hm-token')));return await r.fulfill(body='ok')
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
        if m=='POST' and ('/rpc/uni_' in u or '/rpc/webacc_login' in u):return await r.fulfill(headers=h,body=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8455/rpc/'+u.split('/rpc/')[1],data=r.request.post_data_buffer)).read())
        if 'gsi/client' in u:return await r.fulfill(content_type='text/javascript',body=GSI)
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
    async def gsign(w,email,sub,**k):
        await WF(w,"document.getElementById('fakeG')");n=await w.evaluate('window.__o.nonce');c=R('sign',{'email':email,'sub':sub,'nonce':n,**k});await w.evaluate("c=>window.__o.callback({credential:c})",c)
    async def web_out(w):await w.evaluate("()=>{localStorage.removeItem('hmw_s');sessionStorage.clear();localStorage.setItem('hmw_pkno','1')}")
    c=await ctx(viewport={'width':390,'height':800});w=await c.new_page();w.on('pageerror',lambda e:print('PE',str(e)[:200]));w.on('console',lambda m:m.type=='error' and print('CE',m.text[:220]))
    # 웹: 구글로 처음
    await w.goto(S+'/happymusic/');await w.wait_for_selector('#gg');await w.wait_for_timeout(500);await w.screenshot(path='/tmp/un_login.png');await w.click('#gg');await gsign(w,'new@g.com','g1');await w.wait_for_selector('#uni:not([hidden])',timeout=40000);ok('웹 구글 처음 안내',True);await w.screenshot(path='/tmp/un_g.png')
    await w.click('#uN');await w.wait_for_selector('#awB',timeout=20000);ok('웹 구글 바로 시작',True)
    await web_out(w);await w.goto(S+'/happymusic/');await w.click('#gg');await gsign(w,'new@g.com','g1');await w.wait_for_selector('#awB',timeout=40000);ok('웹 구글 두 번째는 바로 로그인',True)
    await w.wait_for_timeout(1000);await w.click('#awB');await w.click('[data-a=uni]');await w.wait_for_timeout(500);await w.screenshot(path='/tmp/un_acct.png');ok('웹 통합계정 화면',await w.is_visible('[data-a=ut]') and not await w.is_visible('[data-a=ug]'))
    # 가짜 확인서
    await web_out(w);await w.goto(S+'/happymusic/');await w.click('#gg');await gsign(w,'x@g.com','g2',aud='evil');await WF(w,"document.getElementById('m').className==='e'");ok('다른 앱의 구글 확인서 거절',True)
    n='c'*64;ok('확인값·이메일 미확인 거절',fn({'a':'google','cc':'d'*64,'cred':R('sign',{'email':'a@b.c','sub':'q','nonce':n})}).get('ok') is False and fn({'a':'google','cc':n,'cred':R('sign',{'email':'a@b.c','sub':'q','nonce':n,'ev':False})}).get('ok') is False)
    # 웹: 해피톡 계정으로
    R('reset');await w.goto(S+'/happymusic/');await w.wait_for_selector('#id');await w.locator('altcha-widget input[type=checkbox]').click();await WF(w,"document.querySelector('altcha-widget input[name=altcha]')?.value")
    await w.fill('#id','me@x.kr');await w.fill('#pw','abcdef12');await w.click('#go');await w.wait_for_selector('#uni:not([hidden])',timeout=20000);await w.screenshot(path='/tmp/un_talk.png');await w.click('#uJ');await w.fill('#uI','oldweb');await w.fill('#uW','zzz');await w.click('#uG');await WF(w,"document.getElementById('uM').textContent.includes('맞지 않')");ok('합치기 비밀번호 틀림',True);await w.screenshot(path='/tmp/un_join.png')
    await w.fill('#uW','webpass12');await w.click('#uG');await w.wait_for_selector('#awB',timeout=20000);ok('웹에서 해피톡 계정 합치기',True);await c.close()
    # 앱
    c=await ctx(viewport={'width':390,'height':800});g=await c.new_page();g.on('pageerror',lambda e:'pushOn' in str(e) or print('PE',str(e)[:200]));await g.add_init_script(AN);await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_timeout(2500);await g.evaluate("window.__tk.openTalk('auth')");await g.wait_for_selector('[data-a=gg]');await g.screenshot(path='/tmp/un_tauth.png')
    await g.fill('#tkAE','oldweb');await g.fill('#tkAP','wrongpw1');await g.click('#tkAuthGo');await WF(g,"document.getElementById('tkErr').textContent.length>3");ok('앱 웹아이디 틀림',True)
    await g.fill('#tkAP','webpass12');await g.click('#tkAuthGo');await WF(g,"window.__tk.TK.me");ok('묶인 웹 아이디로 해피톡 바로 로그인',True)
    await g.evaluate("window.__tk.tkLogout()");R('reset');await g.wait_for_selector('#tkAE');await g.fill('#tkAE','oldweb');await g.fill('#tkAP','webpass12');await g.click('#tkAuthGo');await g.wait_for_selector('[data-a=ujoin]');ok('앱 전환 안내',True);await g.screenshot(path='/tmp/un_tuni.png')
    await g.click('[data-a=ujoin]');await g.fill('#tkUE','me@x.kr');await g.fill('#tkUP','bad');await g.click('#tkUniF button');await WF(g,"document.getElementById('tkErr').textContent.length>3");await g.fill('#tkUP','abcdef12');await g.click('#tkUniF button');await WF(g,"window.__tk.TK.me");ok('앱에서 합치고 로그인',True)
    # 앱 구글: 같은 이메일
    await g.evaluate("window.__tk.tkLogout()");await g.wait_for_selector('[data-a=gg]');R('reset');await g.click('[data-a=gg]');await WF(g,'window.__ext&&window.__ext.length');u=await g.evaluate('window.__ext.pop()');w=await c.new_page();cd=await c.new_cdp_session(w);nav=[];cd.on('Page.frameRequestedNavigation',lambda e:nav.append(e['url']));await cd.send('Page.enable');await w.goto(u);await gsign(w,'me@x.kr','g5');await WF(w,"!document.getElementById('go').hidden");await w.wait_for_timeout(300);await w.screenshot(path='/tmp/un_gpage.png');L=[x for x in nav if x.startswith('happymusic://google?k=')]
    ok('구글 뒤 앱으로',len(L)>0,nav);await g.evaluate("u=>{window.__op=u;window.onAndroidOpen()}",L[0]);await g.wait_for_selector('[data-a=usame]');ok('같은 이메일 안내',True);await g.screenshot(path='/tmp/un_same.png');await g.click('[data-a=usame]');await WF(g,"window.__tk.TK.me");ok('구글로 해피톡 로그인',True);await g.wait_for_timeout(1500)
    await g.evaluate("window.__tk.tkShow('me')");await g.wait_for_timeout(700);await g.locator('#tkUniC').scroll_into_view_if_needed();await g.screenshot(path='/tmp/un_me.png');await c.close()
    # PC: 바깥 브라우저 → 앱
    c=await ctx(viewport={'width':900,'height':600});w=await c.new_page();await w.add_init_script("window.__HM_TOKEN='tok';");k='a'*48;s_='b'*32;await w.goto(f'http://127.0.0.1:47831/#hmret?k={k}&s={s_}',wait_until='commit');await w.wait_for_timeout(800);ok('PC 로 넘김',('open',f'hmret?k={k}&s={s_}','tok') in api,api);ok('앱 화면은 안 켜짐',await w.evaluate("typeof window.__tk")=='undefined' and '돌아가' in await w.evaluate('document.body.innerText'))
    g=await c.new_page();await g.add_init_script(PC.replace("scan:()","takeOpened:()=>{const x=window.__op||'';window.__op='';return x},scan:()"));await g.goto('http://127.0.0.1:47831/');await g.wait_for_timeout(2000);await g.evaluate("window.__tk.openTalk('auth')");await g.click('[data-a=gg]');u=await g.evaluate('window.__ext.pop()');ok('PC 구글 주소','x=pc' in u,u);w=await c.new_page();await w.add_init_script("window.__HM_TOKEN='tok';");api.clear();await w.goto(u);await gsign(w,'me@x.kr','g5');await w.wait_for_timeout(2500);p_=[x[1] for x in api if x[0]=='open'];ok('PC 구글 돌아옴',len(p_)==1,api)
    await g.evaluate("u=>{window.__op=JSON.stringify({u:'file:///'+encodeURIComponent(u),n:u});window.onAndroidOpen()}",p_[0]);await WF(g,"window.__tk.TK.me");ok('PC 구글 로그인',True)
    await c.close();await b.close()
  sv.kill();print('fails',F)
asyncio.run(main())
