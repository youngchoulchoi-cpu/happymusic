import asyncio,json,sys,re
from playwright.async_api import async_playwright
TAG=sys.argv[1];SRC=sys.argv[2] if len(sys.argv)>2 else '/home/claude/glass.html'
s=open('/tmp/au/crawl.py').read();ns={};exec(s[:s.index('VIS="""')].replace("sys.argv[1]","'app'").replace("len(sys.argv)>","0>"),ns);APP=ns['init']
PC="const SCAN="+json.dumps(json.dumps(ns['songs']))+";window.Android=new Proxy({platform:'pc',appVersion:()=>'2.1',sdk:()=>0,scan:()=>SCAN,saveWeb:()=>true,hasPerm:()=>true,hasAllFiles:()=>true},{get:(o,k)=>k in o?o[k]:undefined});localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';"
WEB="localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';"
V=dict(app=(390,844,APP),fold=(720,820,APP),pc=(1360,850,PC),web=(1280,800,WEB),webm=(390,844,WEB))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();h=open(SRC,encoding='utf8').read()
    for k,(W,H,I) in V.items():
      for th in(('dark','light') if k=='app' else ('dark',)):
        c=await b.new_context(viewport={'width':W,'height':H},locale='ko-KR',color_scheme=th);await c.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h) if r.request.url.startswith('https://appassets.androidplatform.net/index.html') else (r.continue_() if r.request.url.startswith(('blob:','data:')) else r.abort()))
        g=await c.new_page();g.on('pageerror',lambda e:print('PE',k,str(e)[:200]));await g.add_init_script(I);await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_function('window.__ready===true');await g.wait_for_timeout(1500)
        await g.screenshot(path=f'/tmp/w/{TAG}_{k}_{th}.png')
        if k in('app','pc','webm','web') :
            ids=await g.evaluate("[...document.querySelectorAll('[data-fd],[id^=fd_]')].map(e=>[e.id,JSON.stringify(e.dataset),e.className])");print(k,ids)
        if k=='app' and th=='dark':
            await g.screenshot(path=f'/tmp/w/{TAG}_{k}_full.png');await g.evaluate("(document.querySelector('#home,.view.on')||document.scrollingElement).scrollTo(0,900);window.scrollTo(0,900)");await g.wait_for_timeout(400);await g.screenshot(path=f'/tmp/w/{TAG}_{k}_2.png')
        await c.close()
    await b.close()
asyncio.run(main())
