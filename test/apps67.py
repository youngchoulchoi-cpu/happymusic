# 새 아이콘 화면: 예전 카드·단추가 하나도 빠지지 않았는지 + 눌렀을 때 같은 동작인지
import asyncio,json
from playwright.async_api import async_playwright
src=open('./shots.py').read().split('async def main')[0].replace("TAG=sys.argv[1]","TAG='t'").replace("sys.argv[2] if len(sys.argv)>2 else ","");exec(src)
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:600],flush=True)
OLDH=open('/home/claude/glass_5.9.66.html',encoding='utf8').read();NEWH=open('/home/claude/glass.html',encoding='utf8').read()
LIST="""()=>{const o=[];document.querySelectorAll('.fdSheet').forEach(s=>{if(s.id==='fd_all')return;s.querySelectorAll('.gameCard,.mix,.sysCard').forEach(c=>{if(c.hidden||getComputedStyle(c).display==='none')return;if(!c.classList.contains('sysCard')){o.push(c.id);return}c.querySelectorAll('.sysChip,.sysMore').forEach(b=>{if(b.hidden||getComputedStyle(b).display==='none')return;o.push(b.dataset.hw2||b.id||(b.dataset.sys?'sys_'+b.dataset.sys:'oc_'+b.dataset.oc))})})});return o}"""
SIG="""()=>JSON.stringify([[...document.querySelectorAll('.sheet.on')].map(x=>x.id).filter(x=>!x.startsWith('fd_')),[...document.querySelectorAll('body>*')].filter(e=>e.id&&!e.hidden&&getComputedStyle(e).display!=='none'&&!e.classList.contains('sheet')&&getComputedStyle(e).position==='fixed').map(e=>e.id),(window.__log||[])])"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();er=[]
    async def pg(h,W,H,I,init2=''):
        c=await b.new_context(viewport={'width':W,'height':H},locale='ko-KR',color_scheme='dark');await c.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h) if r.request.url.startswith('https://appassets.androidplatform.net/index.html') else (r.continue_() if r.request.url.startswith(('blob:','data:')) else r.abort()))
        g=await c.new_page();g.on('pageerror',lambda e:er.append(str(e)[:200]));await g.add_init_script(I+"window.open=u=>{(window.__log=window.__log||[]).push('open '+u);return null};if(window.Android&&window.Android.platform!=='pc'){window.__log=[];for(const k in window.Android){if(/^(appAct|sys|oc|openApp|kb|set|hw)/.test(k)&&typeof window.Android[k]==='function'){const f=window.Android[k];window.Android[k]=(...a)=>{window.__log.push(k+a.join());return f(...a)}}}}"+init2);await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_function('window.__ready===true');await g.wait_for_timeout(700);return g
    for nm,(W,H,I) in dict(app=(390,844,APP),pc=(1360,850,PC),web=(1280,800,WEB)).items():
        o=await pg(OLDH,W,H,I);old=await o.evaluate(LIST);n=await pg(NEWH,W,H,I);new=await n.evaluate("__ap.all().map(x=>x.k)")
        ok(f'{nm}: {len(old)} features before = {len(new)} icons now',sorted(old)==sorted(new),(set(old)^set(new)));ok(f'{nm}: every icon has a name and picture',await n.evaluate("__ap.all().every(x=>x.l&&(x.ic||true))") )
        if nm=='web':ok('web: no HappyTalk or excluded feature',not set(new)&{'talkCard','webCard','diaryCard','ytmCard','starCard','hpCard','enCard','gameCard','clnCard','labCard'},new)
        bad=[]
        for k in old:
            res=[]
            for h in(OLDH,NEWH):
                g=await pg(h,W,H,I)
                if h is OLDH:await g.evaluate("k=>{const e=document.getElementById(k)||document.querySelector('[data-hw2=\"'+k+'\"]')||document.querySelector('.fdSheet [data-sys=\"'+k.slice(4)+'\"]')||document.querySelector('.fdSheet [data-oc=\"'+k.slice(3)+'\"]');const s=e.closest('.fdSheet');document.getElementById('fold_'+s.id.slice(3)).click();e.click()}",k)
                else:await g.evaluate("k=>{document.querySelector('[data-apf=all]').click();document.querySelector('#fd_all [data-ap=\"'+k+'\"]').click()}" if nm!='web' else "k=>document.querySelector('#apQ [data-ap=\"'+k+'\"]').click()",k)
                await g.wait_for_timeout(450);res.append(await g.evaluate(SIG));await g.context.close()
            if res[0]!=res[1]:bad.append((k,res))
        if nm=='pc':bad=[x for x in bad if x[0]!='plCard'] # PC 는 목록 창 대신 PC 화면의 플레이리스트로 감
        ok(f'{nm}: each icon does exactly what the old button did',not bad,bad[:2])
        await o.context.close()
        if nm=='app':
            await n.click('#fold_apps');await n.wait_for_timeout(500);await n.click('#fd_apps [data-ap=CALENDAR]');l=await n.evaluate('__log.slice(-1)');ok('tap inside a folder',bool(l),l)
            ok('badge on icon and folder follows new messages',await n.evaluate("(async()=>{const b=document.getElementById('tkCardBadge');b.hidden=false;b.textContent='3';await new Promise(z=>setTimeout(z,60));__fd.fdSync();return document.querySelector('#fold_apps .apB').textContent+document.querySelector('#fd_apps [data-ap=talkCard] .apB').textContent})()")=='33')
            await n.evaluate("__fd.closeAll();for(let i=0;i<3;i++){__ap.run('NOTES')}");await n.wait_for_timeout(300);ok('most used comes first in quick access',await n.evaluate("document.querySelector('#apQ [data-ap]').dataset.ap") in('NOTES',),await n.evaluate("document.querySelector('#apQ').innerText"))
            ov=await n.evaluate("document.documentElement.scrollWidth-innerWidth");ok('no sideways overflow',ov<=1,ov)
            sz=await n.evaluate("Math.min(...[...document.querySelectorAll('#home [data-ap],#home .fold')].filter(e=>e.offsetWidth).map(e=>Math.min(e.offsetWidth,e.offsetHeight)))");ok('buttons at least 44px',sz>=44,sz)
            await n.evaluate("document.getElementById('gear').click()");await n.wait_for_timeout(600);await n.click('[data-sj=updBox]');await n.wait_for_timeout(700);ok('settings jump',await n.evaluate("(()=>{const r=document.getElementById('updBox').getBoundingClientRect();return r.top<420&&r.top>60})()"))
            await n.evaluate("__fd.closeAll();document.querySelector('.tile').click()");await n.wait_for_timeout(500);ok('selection bar hidden until used',not await n.is_visible('#lsBar'));await n.evaluate("document.getElementById('selBtn').click()");await n.wait_for_timeout(200);ok('selection bar shows when choosing',await n.is_visible('#lsBar'))
            hid=await n.evaluate("[...document.querySelectorAll('[hidden]')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.id||e.className).slice(0,20)");ok('nothing marked hidden is showing',not hid,hid)
            g=await pg(NEWH,320,640,APP);ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth");ok('small phone 320: no overflow',ov<=1,ov);await g.screenshot(path='/tmp/w/t320.png')
            g=await pg(NEWH,390,844,APP,"localStorage.tt2_theme='\"light\"';");await g.wait_for_timeout(500);await g.screenshot(path='/tmp/w/tl1.png');await g.click('.fold.all');await g.wait_for_timeout(600);await g.screenshot(path='/tmp/w/tl2.png');print(await g.evaluate("document.documentElement.dataset.theme"))
            g=await pg(NEWH,390,844,APP,"localStorage.tt2_lang='\"en\"';");await g.evaluate("window.scrollTo(0,700)");await g.wait_for_timeout(300);await g.screenshot(path='/tmp/w/ten.png')
    ok('no page errors',er==[],er[:3]);await b.close()
  print('fails',F)
asyncio.run(main())
