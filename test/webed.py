# 웹 버전: 뺀 기능이 안 보이고 안 열림 / 앱·PC 앱: 예전과 똑같이 다 있음
import asyncio,http.server,threading
from playwright.async_api import async_playwright
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:400],flush=True)
def serve(root):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(s,*a,**k):super().__init__(*a,directory=root,**k)
        def log_message(s,*a):pass
        def do_GET(s):
            if s.path.split('?')[0] in('/','/index.html','/glass.html','/glass_5.9.62.html'):
                f='index.html' if s.path.split('?')[0] in('/','/index.html') else s.path.split('?')[0][1:]
                h=open(root+'/'+f,encoding='utf8').read().replace(' window.__lyr={',' window.__ev=x=>eval(x);window.__lyr={',1).encode();s.send_response(200);s.send_header('content-type','text/html; charset=utf-8');s.end_headers();s.wfile.write(h);return
            super().do_GET()
    v=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=v.serve_forever,daemon=True).start();return f'http://127.0.0.1:{v.server_port}/'
GONE=['gameCard','rpsCard','g2Card','pangCard','arcCard','suiCard','slsCard','prtCard','tghCard','ethCard','pengCard','starCard','diaryCard','ytmCard','webCard','talkCard','hpCard','enCard','sysCard','kbCard','ocCard','clnCard','labCard','gear','webBtn','ytmBtn','fold_game','fold_learn','fold_set','dSet']
KEEP=['addBtn','mixAll','lyrBtn','soundBtn','sleepBtn','queueBtn','addPlBtn']
SHOWN="ids=>ids.filter(i=>{let e=document.getElementById(i);if(!e||e.hidden||getComputedStyle(e).display==='none')return false;for(let p=e.parentElement;p;p=p.parentElement){if(p.classList.contains('sheet')||p.id==='desk')break;if(p.hidden||getComputedStyle(p).display==='none')return false}return true})"
AND="""window.Android=new Proxy({appVersion:()=>'5.35',sdk:()=>34,saveWeb:()=>true,platform:()=>'%s',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,isNight:()=>false},{get:(o,k)=>k in o?o[k]:undefined});"""
async def main():
  root=serve('/home/claude');site=root+'glass.html'
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    async def new(url,init='',w=390,h=844):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR',service_workers='block');net=[]
        await c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith('blob:') else r.abort());c.on('request',lambda q:net.append(q.url))
        pg=await c.new_page();pg.er=[];pg.net=net;pg.on('pageerror',lambda e:pg.er.append(str(e)));await pg.add_init_script("localStorage.tt2_onboarded='1';"+init);await pg.goto(url);await pg.wait_for_function('window.__ready===true');await pg.wait_for_timeout(1300);return pg
    ev=lambda pg,x:pg.evaluate('x=>window.__ev(x)',x)
    for w,h in((390,844),(1360,900)):
        pg=await new(site,w=w,h=h);s=await pg.evaluate(SHOWN,GONE);ok(f'web {w}: removed items not shown',s==[],s)
        s=await pg.evaluate(SHOWN,KEEP);ok(f'web {w}: the rest stays',s==KEEP,set(KEEP)-set(s))
        await ev(pg,"for(const f of [openSettings,openLabs,openSup,openGame,openRps,openTalk,openDiary,openYtm,openHappy,openEng,openG2,openStar,openCln,showNew,()=>openWeb(),()=>checkUpdate(true),()=>openTool('peng'),()=>openTool('sui'),()=>openTool('pang'),()=>openTool('eth')])try{f()}catch(e){window.__x=(window.__x||'')+e.message}")
        await pg.wait_for_timeout(500);o=await pg.evaluate("[window.__x||'',[...document.querySelectorAll('.sheet.on')].map(x=>x.id),['web','game','rps','g2','en','star','talk','sup','cln','tool'].filter(i=>document.getElementById(i)&&!document.getElementById(i).hidden)]")
        ok(f'web {w}: nothing opens even if called directly',o==['',[],[]],o)
        await pg.click('#nk');await pg.wait_for_timeout(300);ok(f'web {w}: tapping the name does not open settings',await pg.locator('.sheet.on').count()==0)
        t=await pg.evaluate("[...document.querySelectorAll('#apQ [data-ap]')].filter(e=>e.offsetWidth).map(e=>e.dataset.ap)");ok(f'web {w}: only the 4 allowed features as icons',sorted(t)==['clockCard','plCard','playerCard','repCard'],t)
        for k in('player','clock'):
            await ev(pg,f"openTool('{k}')");await pg.wait_for_timeout(900);ok(f'web {w}: {k} opens',not await pg.evaluate("document.getElementById('tool').hidden"));await ev(pg,'closeTool()')
        await pg.click('#mPlay');await pg.wait_for_timeout(900);ok(f'web {w}: music plays',not await ev(pg,'audio.paused'))
        await pg.evaluate("document.getElementById('lyrBtn').onclick()");await pg.wait_for_timeout(500)
        async with pg.context.expect_page() as np:await pg.evaluate("document.getElementById('lyrNet').onclick()")
        ok(f'web {w}: lyrics web search uses a normal new tab, typing box ready',await pg.is_visible('#lyrIn') and await pg.is_visible('#lyrPaste'))
        await ev(pg,'closeAll()');ok(f'web {w}: no talk/update traffic, no errors',not[u for u in pg.net if 'supabase' in u or 'github' in u] and not pg.er,([u for u in pg.net if '127' not in u][:5],pg.er));await pg.screenshot(path=f'/tmp/w/web_{w}.png')
    pg=await new(site,"localStorage.removeItem('tt2_onboarded');");ok('first visit: welcome with language + nickname',await pg.is_visible('#ob') and await pg.is_visible('#obLang'))
    # 앱 · PC 앱은 5.9.60 과 같은 것이 보여야 함
    for n,pf,w in(('app','android',390),('pc app','pc',1360)):
        r=[]
        for u in('glass_5.9.62.html','glass.html'):
            pg=await new(root+u,AND%pf,w=w);x=await pg.evaluate(SHOWN,GONE+KEEP);nav=await pg.evaluate("[...document.querySelectorAll('.dNav [data-v]')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.dataset.v)");await ev(pg,'openSettings()');await pg.wait_for_timeout(300);r.append((x,nav,await pg.evaluate("[...document.querySelectorAll('.sheet.on')].map(x=>x.id)"),pg.er,await pg.evaluate("document.documentElement.classList.contains('web-ed')")))
        CARD={x for x in GONE if x.endswith('Card')}|{'plCard','repCard','playerCard','clockCard'};d=set(r[0][0])^set(r[1][0]);print('   diff',n,sorted(d-CARD),'menus gone',sorted(set(r[0][1])-set(r[1][1])),r[1][2:]);ok(f'{n}: everything except the re-drawn cards is as before, settings opens',not d-CARD and 'settings' in r[1][2] and not r[1][4] and not r[1][3]);print('   ',n,len(r[1][0]),'cards',len(r[1][1]),'menus')
    await b.close()
asyncio.run(main());print('fails',F)
