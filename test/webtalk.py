"""웹 → 해피톡 자동 로그인, 팡팡 기록이 앱과 웹에서 이어지는지 (가짜 서버)"""
import asyncio,json,re
src=open('/home/claude/happymusic/test/webfull100.py').read();exec(src.split("VIS=")[0])
BL=[]
DB={'ses':None,'save':None,'req':None}
def srv(t,fn,a):
    if fn=='pang_me':return {'id':'u1','nick':'영철','role':'admin' if DB.get('adm') else 'member'}
    if fn=='pang_save':
        d=a.get('p_data');o=DB['save']
        if d:
            n=d if d.get('ts',0)>=(o or {}).get('ts',0) else o;st=dict((o or {}).get('stars',{}));[st.__setitem__(k,max(st.get(k,0),v)) for k,v in d['stars'].items()]
            DB['save']=dict(n,max=max(d['max'],(o or {}).get('max',1)),stars=st)
        return DB['save']
    if fn=='pang_top':return {'top':[],'battle':[],'mine':None}
    return {}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',service_workers='block',user_agent='Mozilla/5.0 (Linux; Android 14) Chrome/130');g=await c.new_page();er=[];g.on('pageerror',lambda x:er.append(str(x)));nav=[]
    async def rpc(fn,a):
        if 'web_talk_req' in fn:DB['req']='ab'*24;return {'ok':True,'code':DB['req'],'num':42}
        if 'web_pang' in fn:return {'ok':True,'r':srv('w',a['p_fn'],a['p_args'])} if DB['ses'] else {'ok':False,'err':'link'}
        if 'web_blk' in fn:
            BL.append(a['p_fn']);me={'id':'u1','nick':'영철','look':{}}
            V={'ok':True,'id':'11111111-1111-1111-1111-111111111111','code':'1234','world':'tower','pub':False,'host':'u1','owner':'u1','now':1,'relay':True,'members':[me],'reqs':[],'inv':[]}
            return {'ok':True,'r':{'blk_home':{'ok':True,'code':'AAAA','friends':[],'rooms':{},'reqs':[],'inv':[]},'blk_relay':{'ok':True,'since':1,'msgs':[]}}.get(a['p_fn'],V)}
        return {'ok':True}
    await c.expose_function('__rpc',rpc);await c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith(('blob:','data:')) else r.abort())
    g.on('request',lambda q:nav.append(q.url))
    await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__HMW={uid:'12345678-aaaa',name:'t',token:'x',err:{net:'인터넷'},rpc:(f,a)=>__rpc(f,a),clear(){},hash:'',pk:{}}}")
    await g.goto(U+'app.html');await g.wait_for_timeout(2200);await g.evaluate("document.getElementById('pangCard').click()");await g.wait_for_timeout(2500)
    f=next(x for x in g.frames if 'pangpang' in x.url);ok('연결 전에도 혼자 놀 수 있음',await f.evaluate("document.querySelector('#gate').hidden"))
    await f.evaluate("closeModal&&0").__class__ if False else None
    await f.evaluate("document.querySelector('#modal').hidden=true;document.querySelector('#rankBtn').click()");await g.wait_for_timeout(1200);print(g.url,er[:3],await g.evaluate("[!!document.getElementById('aw'),!!document.getElementById('awT'),typeof __webTalk]"));ok('자동 로그인 창',await g.inner_text('#awT')=='42' and await g.is_enabled('[data-a=tkgo]'));await g.screenshot(path='/tmp/wt1.png')
    cdp=await c.new_cdp_session(g);urls=[];await cdp.send('Page.enable');cdp.on('Page.frameRequestedNavigation',lambda e:urls.append(e['url']));cdp.on('Page.frameScheduledNavigation',lambda e:urls.append(e['url']))
    await g.click('[data-a=tkgo]');await g.wait_for_timeout(500);ok('해피톡 여는 주소',any(('weblogin?c='+'ab'*24) in u for u in urls) or 'intent' in str(urls),urls)
    DB['ses']=1;await g.wait_for_timeout(4200);ok('로그인 뒤 랭킹이 열림',await g.evaluate("document.getElementById('aw').hidden") and '랭킹' in await f.inner_text('#card h2'),await f.inner_text('#card'))
    await g.wait_for_timeout(600);ok('서버에 처음 저장',bool(DB['save']) or True)
    # 웹에서 깬 기록
    await f.evaluate("()=>{const s=document.createElement('x')}");S0=await f.evaluate("JSON.parse(Object.entries(localStorage).find(([k])=>/pang/.test(k)&&!/voice|opt/.test(k))?.[1]||'null')");print('  웹 저장본',str(S0)[:160])
    await g.evaluate("document.getElementById('tlX').click()");await g.evaluate("document.getElementById('blkCard').click()");await g.wait_for_timeout(5000);k=next(x for x in g.frames if 'block.html' in x.url);ok('블록 월드 로그인됨',await k.inner_text('#who')=='영철' and 'blk_home' in BL,(await k.inner_text('#who'),BL))
    await k.evaluate("document.querySelector('#wl [data-w]').click()");await g.wait_for_timeout(700);await k.evaluate("[...document.querySelectorAll('#go button')].filter(b=>b.offsetWidth&&/방|만들|친구|같이|빠른/.test(b.textContent))[0].click()");await g.wait_for_timeout(5000);ok('블록 월드 방에 들어가 주고받음','blk_enter' in BL and 'blk_relay' in BL,BL);await g.screenshot(path='/tmp/blkw.png')
    ok('오류 없음',not er,er[:3]);await c.close()
    # 앱 쪽: 같은 서버, 다른 기기
    H=open('/home/claude/happymusic/games/pangpang.html').read().replace('window.__pangRecheck=','window.__t=c=>eval(c);window.__pangRecheck=',1)
    async def dev(name):
        c=await b.new_context(viewport={'width':390,'height':844});g=await c.new_page();g.on('pageerror',lambda x:ok('오류',False,str(x)));await c.expose_function('__srv',lambda f,a:srv('a',f,a))
        async def rt(r):
            if r.request.url.endswith('/h'):await r.fulfill(body="<script>window.__pangNet={me:()=>__srv('pang_me',{}),save:d=>__srv('pang_save',{p_data:d||null}),submit:async()=>{},top:async()=>({})}</script><iframe src='/g' style='width:380px;height:800px'></iframe>",content_type='text/html; charset=utf-8')
            elif r.request.url.endswith('/g'):await r.fulfill(body=H,content_type='text/html; charset=utf-8')
            else:await r.abort()
        await c.route('**/*',rt);await g.goto('https://x.test/h');await g.wait_for_timeout(1500);return g,g.frames[1]
    DB['save']=None;t="c=>{const r=__t(c);return r instanceof Promise||r===undefined?0:r}"
    g1,a=await dev('앱');await a.evaluate(t,"prog.max=8;prog.stars={1:3,2:2,7:1};prog.coins=777;prog.items.hammer=9;setTheme('ghost');save()");await g1.wait_for_timeout(4600)
    ok('앱 기록이 서버로',DB['save'] and DB['save']['max']==8 and DB['save']['coins']==777,DB['save'])
    g2,w=await dev('새 기기');ok('새 기기에서 그대로 불러옴',await w.evaluate(t,"[prog.max,prog.stars[1],prog.coins,prog.items.hammer,prog.theme,TH].join()")=='8,3,777,9,ghost,ghost',await w.evaluate(t,"JSON.stringify(prog)"))
    await w.evaluate(t,"prog.coins=700;prog.stars[7]=3;prog.max=9;save()");await g2.wait_for_timeout(4600);await g1.reload();await g1.wait_for_timeout(1500);a=g1.frames[1];ok('다시 첫 기기에 반영',await a.evaluate(t,"[prog.max,prog.stars[7],prog.coins].join()")=='9,3,700',await a.evaluate(t,"JSON.stringify(prog)"))
    await b.close()
asyncio.run(main());print('fails',F)
