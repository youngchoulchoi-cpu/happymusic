# 웹 버전 전체 시험: 로그인 화면 + 진짜 Postgres(로컬)에서 도는 계정 함수 + 잠긴 앱
import asyncio,http.server,threading,json,subprocess,re,time
from playwright.async_api import async_playwright
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:500],flush=True)
def sql(q,**v):
    a=['psql','-h','/tmp/pg','-p','5499','-U','postgres','-qAt']
    for k,x in v.items():a+=['-v',f'{k}={x}']
    r=subprocess.run(a,input=q,capture_output=True,text=True);return r.stdout.strip() if not r.stderr else 'ERR '+r.stderr
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory='/home/claude/site',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/'
NET={'mode':'ok','ip':'9.9.9.1','calls':[]}
async def api(r):
    fn=r.request.url.split('/rpc/')[1];b=json.loads(r.request.post_data);NET['calls'].append(fn);h=r.request.headers
    if NET['mode']=='down':return await r.abort()
    assert h['apikey'].startswith(('sb_publishable','ey')) and re.fullmatch(r'webacc_[a-z]+',fn)
    args=','.join(f"{k}=>:'{k}'"+('::boolean' if isinstance(v,bool) else '') for k,v in b.items())
    o=await asyncio.to_thread(sql,f"set role anon;select set_config('request.headers','{json.dumps({'cf-connecting-ip':NET['ip']})}',false) \\g /dev/null\nselect public.{fn}({args});",**{k:('true' if v else 'false') if isinstance(v,bool) else v for k,v in b.items()})
    await r.fulfill(status=200 if o.startswith('{') else 500,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'},body=o)
async def WF(q,x,timeout=15000):
    t=time.time()
    while time.time()-t<timeout/1000:
        try:
            if await q.evaluate('()=>!!('+x+')'):return
        except Exception as e:
            if 'context' not in str(e) and 'navigat' not in str(e):raise
        await asyncio.sleep(.08)
    raise Exception('timeout '+x+' | '+str(await q.evaluate("[document.querySelector('#aw .m')?.textContent,document.getElementById('msg')?.textContent]")))
async def main():
  sql('truncate web_priv.users cascade; truncate web_priv.tries;')
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    async def ctx(w=390,h=844,**k):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR',service_workers='block',**k);await c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith('blob:') else r.abort());await c.route('https://rcntvjtlmrircjcynuiv.supabase.co/**',api);return c
    er=[]
    async def page(c):
        q=await c.new_page();q.on('pageerror',lambda e:er.append(str(e)));q.on('console',lambda m:er.append(m.text) if 'Content Security' in m.text and 'raw' not in m.text else None);return q
    app=lambda q:WF(q,'window.__ready===true&&!!document.getElementById("awB")',timeout=15000)
    M=lambda q:q.inner_text('#msg')
    for w in(300,320,360,390,1360):
        c=await ctx(w,800);q=await page(c);await q.goto(U);await q.wait_for_selector('#m:not([hidden])');z=[]
        for m in('tUp','tIn','lost'):
            await q.click('#'+m);z.append(await q.evaluate("[document.documentElement.scrollWidth-innerWidth,Math.round(innerWidth-document.querySelector('.card').getBoundingClientRect().right-document.querySelector('.card').getBoundingClientRect().left)]"))
        ok(f'fits a {w}px screen',all(a<=0 and abs(b)<=1 for a,b in z),z)
    c=await ctx();q=await page(c);await q.goto(U);await q.wait_for_selector('#m:not([hidden])');await q.screenshot(path='/tmp/w/l_in.png')
    ok('opens on login; no app content in page',not await q.evaluate("!!document.getElementById('home')") and '보관함' not in await q.content())
    raw=open('/home/claude/site/app.enc','rb').read();ok('app file is unreadable without the key',b'html' not in raw[:4000].lower() and '해피'.encode() not in raw)
    await q.click('#go');ok('empty id message','아이디를' in await M(q))
    await q.fill('#id','nouser');await q.fill('#pw','abcd12345');await q.click('#go');await WF(q,"document.getElementById('msg').textContent.includes('맞지')");ok('unknown account refused',True)
    await q.click('#tUp');await q.screenshot(path='/tmp/w/l_up.png')
    for i,pw,p2,w in(('ab','abcd1234','abcd1234','4~20'),('minu','short1','short1','8자'),('minu','abcdefgh','abcdefgh','숫자'),('minu','minu12345','minu12345','아이디를 넣을 수'),('minu','happy2026!','happy2027!','서로 달라')):
        await q.fill('#id',i);await q.fill('#pw',pw);await q.fill('#pw2',p2);await q.click('#go');ok('sign-up check: '+w,w in await M(q),await M(q))
    await q.click('#eye');ok('show password',await q.get_attribute('#pw','type')=='text');await q.click('#eye')
    await q.fill('#pw2','happy2026!');await q.check('#keep');await q.click('#go');await q.wait_for_selector('#rec:not([hidden])');code=await q.inner_text('#recC');ok('sign-up gives recovery code once',re.fullmatch(r'([0-9A-F]{5}-){3}[0-9A-F]{5}',code),code);await q.screenshot(path='/tmp/w/l_rec.png')
    ok('start needs the check box',await q.is_disabled('#recGo'));await q.check('#recOk');await q.click('#recGo');await app(q);await q.wait_for_timeout(1200)
    if await q.is_visible('#ob'):
        await q.click('#obStart');await q.wait_for_timeout(700);await q.click('#obNickSkip');await q.wait_for_timeout(700);await q.click('#obGo');await q.wait_for_timeout(700)
    ok('app opens after sign-up',await q.is_visible('#home') and await q.is_visible('#awB'));await q.screenshot(path='/tmp/w/l_app.png')
    d=sql('select pw,rec from web_priv.users');ok('server keeps only scrambled password and code','happy2026' not in d and code not in d and d.count('$2a$11$')==2,d)
    tok=await q.evaluate("JSON.parse(localStorage.getItem('hmw_s')).token");ok('server does not keep the login token itself',tok not in sql('select th from web_priv.sessions'))
    ok('removed items still gone here',await q.evaluate("['gear','webBtn','talkCard','fold_game','fold_learn'].every(i=>{const e=document.getElementById(i);return !e||getComputedStyle(e).display==='none'})"))
    # 노래 하나 추가 → 계정별 분리
    wav="const n=8000*3,b=new DataView(new ArrayBuffer(44+n));const w=(o,s)=>[...s].forEach((c,i)=>b.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');b.setUint32(4,36+n,true);w(8,'WAVEfmt ');b.setUint32(16,16,true);b.setUint16(20,1,true);b.setUint16(22,1,true);b.setUint32(24,8000,true);b.setUint32(28,8000,true);b.setUint16(32,1,true);b.setUint16(34,8,true);w(36,'data');b.setUint32(40,n,true);return btoa(String.fromCharCode(...new Uint8Array(b.buffer).slice(0,20044)))"
    import base64;f=base64.b64decode(await q.evaluate('()=>{'+wav+'}'));await q.set_input_files('#file',{'name':'시험가수 - 내 곡.wav','mimeType':'audio/wav','buffer':f});await q.wait_for_timeout(1500)
    ok('own music added and playing',await q.inner_text('#tSongs')=='4' and '내 곡' in await q.inner_text('#mTitle'),await q.inner_text('#tSongs'))
    await q.reload();await app(q);await q.wait_for_timeout(800);ok('reload: stays logged in, music kept',await q.inner_text('#tSongs')=='4')
    for k in('fold_apps',):
        await q.click('#'+k);await q.wait_for_timeout(400);await q.click('#playerCard');await q.wait_for_timeout(900);fr=q.frames[-1];await fr.evaluate("localStorage.setItem('recent','[1]')");ok('tool storage is per account too',await q.evaluate("Object.keys(localStorage).some(k=>/^w\\..{8}\\.recent$/.test(k))&&!Object.keys(localStorage).includes('recent')"));await q.click('#tlX')
    # 오프라인
    NET['mode']='down';await q.reload();await app(q);ok('server unreachable: a valid login still opens',True);NET['mode']='ok'
    # 두 번째 탭 + 로그아웃
    q2=await page(c);await q2.goto(U);await app(q2);await q.click('#awB');await q.wait_for_timeout(200);await q.screenshot(path='/tmp/w/l_acct.png');await q.click('[data-a=out]');await q.wait_for_selector('#m:not([hidden])');await q2.wait_for_selector('#m:not([hidden])');ok('logout closes every tab',await q.evaluate("localStorage.getItem('hmw_s')")is None)
    ok('logged-out token is dead on the server','out' in sql(f"set role anon;select webacc_check('{tok}')"))
    # 다른 사람
    await q.click('#tUp');await q.fill('#id','friend_1');await q.fill('#pw','다른비번2026');await q.fill('#pw2','다른비번2026');await q.click('#go');await q.wait_for_selector('#rec:not([hidden])');await q.check('#recOk');await q.click('#recGo');await app(q);await q.wait_for_timeout(1200)
    ok('second person on the same device does not see the first one\'s music',await q.inner_text('#tSongs')=='3',await q.inner_text('#tSongs'))
    ok('session-only login is not left on the device',await q.evaluate("localStorage.getItem('hmw_s')")is None and await q.evaluate("!!sessionStorage.getItem('hmw_s')"))
    # 비밀번호 바꾸기 / 삭제
    await q.evaluate("document.getElementById('ob').hidden=true");await q.click('#awB');await q.click('[data-a=pw]');await q.fill('#aw1','틀린비번1234');await q.fill('#aw2','새로운비밀번호77');await q.fill('#aw3','새로운비밀번호77');await q.click('form[data-v=pw] .btn:not(.ghost)');await WF(q,"document.querySelector('#aw .m').textContent.includes('맞지')");ok('wrong old password refused',True)
    await q.fill('#aw1','다른비번2026');await q.click('form[data-v=pw] .btn:not(.ghost)');await WF(q,"document.querySelector('#aw .m').textContent.includes('바꿨어요')");ok('password changed',True)
    await q.click('[data-a=del]');await q.fill('#aw4','새로운비밀번호77');await q.click('form[data-v=del] .btn.red');await q.wait_for_selector('#m:not([hidden])');ok('account deleted on server and device',sql("select count(*) from web_priv.users where uname='friend_1'")=='0' and await q.evaluate("indexedDB.databases().then(x=>x.filter(d=>d.name.startsWith('turntable')).length)")==1)
    # 복구
    await q.click('#lost');await q.screenshot(path='/tmp/w/l_lost.png');await q.fill('#id','minu');await q.fill('#code','AAAAA-BBBBB-CCCCC-DDDDD');await q.fill('#pw','복구한새비번88');await q.fill('#pw2','복구한새비번88');await q.click('#go');await WF(q,"document.getElementById('msg').textContent.includes('복구 코드가')");ok('wrong recovery code refused',True)
    await q.fill('#code',code.lower());await q.click('#go');await q.wait_for_selector('#rec:not([hidden])');ok('recovery works and gives a new code',await q.inner_text('#recC')!=code);await q.check('#recOk');await q.click('#recGo');await app(q);await q.wait_for_timeout(900);ok('music is still there after recovery',await q.inner_text('#tSongs')=='4')
    # 기한이 지난 로그인 / 여러 번 틀림
    sql('update web_priv.sessions set exp=now()-interval \'1 minute\'');await q.reload();await q.wait_for_selector('#m:not([hidden])');ok('expired login goes back to login','끝났어요' in await M(q),await M(q))
    for i in range(6):
        await q.fill('#id','minu');await q.fill('#pw','wrong12345');await q.click('#go');await WF(q,"!document.getElementById('go').disabled")
    ok('too many tries -> locked for a while','너무 많아요' in await M(q),await M(q))
    # 남의 화면 안에 끼워 넣기
    fp=await page(c);await fp.goto(U);await fp.evaluate("()=>{const f=document.createElement('iframe');f.src='./?x';document.body.appendChild(f)}");await fp.wait_for_timeout(800);ok('refuses to run inside another page',await fp.frames[-1].evaluate("document.body.textContent.trim()")=='')
    c2=await ctx(1360,900);q3=await page(c2);NET['ip']='9.9.9.2';await q3.goto(U);await q3.wait_for_selector('#m:not([hidden])');await q3.fill('#id','MINU');await q3.fill('#pw','복구한새비번88');await q3.keyboard.press('Enter');await app(q3);await q3.wait_for_timeout(1200);await q3.evaluate("document.getElementById('ob').hidden=true");await q3.screenshot(path='/tmp/w/l_pc.png');ok('login on a computer (Enter key, capital letters)',True)
    er2=[e for e in er if 'manifest' not in e];ok('no errors, nothing blocked by the security rules',not er2,er2);await b.close()
asyncio.run(main());print('fails',F)
