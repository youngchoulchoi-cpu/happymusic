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
    raise Exception('wait '+x[:80]+' | '+str(await g.evaluate("()=>document.body.innerText.slice(0,80)+' | '+[...document.querySelectorAll('#awN,#nk,#aw .m,#aw7')].map(x=>x.id+':'+(x.value||x.textContent)).join('/')+typeof nick")))
GSI='''window.google={accounts:{id:{initialize:o=>{window.__o=o},renderButton:(d,o)=>{const b=document.createElement('div');b.id='fakeG';b.textContent='Google';b.style.cssText='padding:12px 30px;border:1px solid #999;border-radius:30px;background:#fff;color:#333';d.append(b)}}}}'''
def R(fn,b={}):return json.loads(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8455/rpc/'+fn,data=json.dumps(b).encode())).read())
async def main():
  sv=subprocess.Popen(['node','pk79_srv.mjs'],env={**os.environ},stdout=subprocess.PIPE);sv.stdout.readline()
  async with async_playwright() as p:
    b=await p.chromium.launch();ext=[];last=[];api=[];nq=[];kq=[];kmode=['k1',0]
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
        if u.startswith('https://nid.naver.com/oauth2.0/authorize'):
            from urllib.parse import urlparse,parse_qs
            q=parse_qs(urlparse(u).query);nq.append(q);return await r.fulfill(content_type='text/html',body='<script>location.replace('+json.dumps(q['redirect_uri'][0]+'?code=nn1&state='+q['state'][0])+')</script>')
        if u.startswith('https://kauth.kakao.com/oauth/authorize'):
            from urllib.parse import urlparse,parse_qs
            q=parse_qs(urlparse(u).query);kq.append(q);loc=q['redirect_uri'][0]+('?error=access_denied&state='+q['state'][0] if kmode[0]=='deny' else '?code='+kmode[0]+'.'+('0'*64 if kmode[1] else q['nonce'][0])+'&state='+q['state'][0]);return await r.fulfill(content_type='text/html',body='<script>location.replace('+json.dumps(loc)+')</script>')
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
    R('reset');c=await ctx(viewport={'width':390,'height':900});w=await c.new_page();w.on('pageerror',lambda e:print('PE',str(e)[:200]));w.on('console',lambda m:m.type=='error' and print('CE',m.text[:220]))
    await w.goto(S+'/happymusic/');await w.wait_for_selector('#nv');await w.wait_for_timeout(500);await w.screenshot(path='/tmp/nv_login.png');await w.click('#nv');await w.wait_for_selector('#uni:not([hidden])',timeout=40000);ok('웹 네이버 처음 안내','네이버로 처음' in await w.inner_text('#uT'));ok('네이버 주소',nq[0]['client_id']==['3QBnXcdIHWryc3YtKHtx'] and nq[0]['redirect_uri']==[S+'/happymusic/social/'],nq);await w.click('#uN');await w.wait_for_selector('#awB',timeout=20000);ok('웹 네이버 시작',True)
    await w.wait_for_timeout(1000);await w.click('#awB');await w.click('[data-a=uni]');await w.wait_for_timeout(400);await w.screenshot(path='/tmp/nv_acct.png');ok('웹 네이버 연결됨',not await w.is_visible('[data-a=un]') and await w.is_visible('[data-a=uk]'))
    await w.click('[data-a=uk]');await w.wait_for_selector('#aw [data-v=uni]:not([hidden])',timeout=40000);await WF(w,"document.getElementById('awU').textContent.split('연결됨').length===3");ok('로그인한 채 카카오 추가 연결',True)
    await w.click('#aw [data-v=uni] [data-a=back]');await w.click('[data-a=nick]');await w.screenshot(path='/tmp/nk_form.png');await w.fill('#aw7','윤<b>우');await w.click('form[data-v=nick] .btn:not(.ghost)')
    await WF(w,"document.getElementById('awN').textContent==='윤<b>우님'&&document.getElementById('nk').textContent==='윤<b>우'&&!document.querySelector('#nk b')");ok('웹 닉네임 바꾸기',True);await w.screenshot(path='/tmp/nk_done.png')
    await w.click('[data-a=nick]');ok('지금 닉네임이 채워짐',await w.input_value('#aw7')=='윤<b>우');await w.fill('#aw7','');await w.click('form[data-v=nick] .btn:not(.ghost)');await WF(w,"document.getElementById('nk').textContent!=='윤<b>우'&&/비웠어요/.test(document.querySelector('#aw .m').textContent)");ok('비우면 아이디로',True);await c.close()
    R('reset');c=await ctx(viewport={'width':390,'height':860});g=await c.new_page();g.on('pageerror',lambda e:'pushOn' in str(e) or print('PE',str(e)[:200]));await g.add_init_script(AN);await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_timeout(2500);await g.evaluate("window.__tk.openTalk('auth')");await g.wait_for_selector('[data-a=nv]');await g.screenshot(path='/tmp/nv_tauth.png');await g.fill('#tkAE','me@x.kr');await g.fill('#tkAP','abcdef12');await g.click('#tkAuthGo');await WF(g,"window.__tk.TK.me");await g.wait_for_timeout(1500);await g.evaluate("window.__tk.tkShow('me')")
    await g.wait_for_selector('[data-a=nvadd]');await g.click('[data-a=nvadd]');await WF(g,'window.__ext&&window.__ext.length');u=await g.evaluate('window.__ext.pop()');w=await c.new_page();cd=await c.new_cdp_session(w);nav=[];cd.on('Page.frameRequestedNavigation',lambda e:nav.append(e['url']));await cd.send('Page.enable');await w.goto(u);await WF(w,"document.getElementById('go')&&document.getElementById('go').textContent.includes('돌아가기')");await w.wait_for_timeout(300);L=[x for x in nav if x.startswith('happymusic://google?k=')]
    await g.evaluate("u=>{window.__op=u;window.onAndroidOpen()}",L[0]);await WF(g,"!document.querySelector('[data-a=nvadd]')");ok('해피톡 계정에 네이버 연결',True);await g.locator('#tkUniC').scroll_into_view_if_needed();await g.wait_for_timeout(300);await g.screenshot(path='/tmp/nv_me.png')
    await g.evaluate("()=>window.__tk.openTalk&&(document.getElementById('talk')||{}).hidden");await g.evaluate("document.getElementById('gear').click()");await WF(g,"!document.getElementById('tkNkF').hidden");ok('앱 설정에 해피톡 닉네임',await g.input_value('#tkNkI')=='최윤우')
    await g.evaluate("document.getElementById('tkNkI').value='새이름';document.getElementById('tkNkF').requestSubmit()");await WF(g,"!document.querySelector('#tkNkF button').disabled");ok('앱 설정에서 저장',not await g.evaluate("document.getElementById('tkNkH').classList.contains('err')"),await g.inner_text('#tkNkH'))
    await g.evaluate("[...document.querySelectorAll('#talk,.talk')].forEach(x=>x.style.display='none')");await g.wait_for_timeout(500);await g.screenshot(path='/tmp/nk_set.png')
    await c.close();await b.close()
  sv.kill();print('fails',F)
asyncio.run(main())
