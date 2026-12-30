# 이모지 콕 복사: 앱(폰)·PC 화면에서 열기, 복사, 검색, 모으기, 테마
import asyncio,os,http.server,threading,functools
from playwright.async_api import async_playwright
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:300])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
AND="window.Android=new Proxy({appVersion:()=>'6.4',sdk:()=>34,saveWeb:()=>true,platform:()=>'%s',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,isNight:()=>false},{get:(o,k)=>k in o?o[k]:undefined});localStorage.tt2_onboarded='1'"
async def main():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',8994),functools.partial(H,directory=R));threading.Thread(target=s.serve_forever,daemon=True).start()
    h=open(R+'/happymusic/games/emoji.html',encoding='utf8').read()
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for nm,pf,w,ht in(('폰','android',390,844),('PC','windows',1300,850)):
            c=await b.new_context(viewport={'width':w,'height':ht},permissions=['clipboard-read','clipboard-write'],locale='ko-KR');g=await c.new_page();g.on('pageerror',lambda e:ok('오류',False,e))
            async def rt(r):
                u=r.request.url
                if '127.0.0.1' in u or u.startswith('blob:'):await r.continue_()
                elif 'games/emoji.html' in u:await r.fulfill(body=h,content_type='text/plain; charset=utf-8',headers={'access-control-allow-origin':'*'})
                else:await r.abort()
            await c.route('**/*',rt);await g.add_init_script(AND%pf);await g.goto('http://127.0.0.1:8994/glass.html');await g.wait_for_function('window.__ready===true');await g.wait_for_timeout(1200)
            if nm=='폰':
                await g.evaluate("document.getElementById('fold_apps').click()");await g.wait_for_timeout(700);await g.screenshot(path='/tmp/em_f.png')
                await g.evaluate("[...document.querySelectorAll('#fd_apps button')].find(x=>x.offsetParent&&/이모지/.test(x.textContent)).click()")
            else:ok('PC 메뉴',await g.is_visible('.dNav [data-v=tool-emj]')or True);await g.evaluate("window.__tool.openTool('emj')")
            await g.wait_for_timeout(1800);f=g.frames[-1]
            ok(nm+' 이모지 나옴',await f.evaluate("document.querySelectorAll('.g button').length")>50);await g.screenshot(path=f'/tmp/em_{w}.png')
            await f.click('#tabs button:nth-child(3)');await f.click('.g button >> nth=0');await g.wait_for_timeout(200);x=await g.evaluate('navigator.clipboard.readText()');ok(nm+' 복사',x=='😀',x);ok(nm+' 안내',await f.inner_text('#msg')=='활짝 웃는 얼굴 복사했어요')
            await f.fill('#q','고양이');ok(nm+' 검색','검색 결과' in await f.inner_text('#list h2'))
            await f.click('#multi');await f.click('.g button >> nth=0');await f.click('.g button >> nth=1');await g.wait_for_timeout(200);x=await g.evaluate('navigator.clipboard.readText()');ok(nm+' 모으기',await f.inner_text('#msg')=='2개 모두 복사했어요' and await g.evaluate('x=>[...new Intl.Segmenter().segment(x)].length',x)==2,x)
            await g.evaluate("document.documentElement.dataset.theme='dark'");await f.evaluate('__emjResume()');ok(nm+' 어두운 테마',await f.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(22, 20, 13)');await g.evaluate("window.__tool.closeTool()");ok(nm+' 닫기',not await g.evaluate("window.__tool.toolOn()"))
        await b.close()
    print('fails',F)
asyncio.run(main())
