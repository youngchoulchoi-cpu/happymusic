# 앱 안 별도 화면 + 게임: 열고, 보이는 버튼 전부 눌러 보기
import asyncio,re,sys,os
from playwright.async_api import async_playwright
P=[('/home/claude/hmkb/assets/'+f) for f in sorted(os.listdir('/home/claude/hmkb/assets')) if f.endswith('.html') and f!='index.html']+['/home/claude/happymusic/games/'+f for f in sorted(os.listdir('/home/claude/happymusic/games')) if f.endswith('.html')]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
    for f in P:
      for W,H in((390,844),(844,390),(1280,800)):
        c=await b.new_context(viewport={'width':W,'height':H},locale='ko-KR');g=await c.new_page();er=set()
        g.on('pageerror',lambda e:er.add(str(e)[:200]+' '+str((re.findall(r':\d+:\d+',e.stack or '') or ['?'])[0])));g.on('dialog',lambda d:asyncio.ensure_future(d.accept('시험')))
        await g.add_init_script("addEventListener('unhandledrejection',e=>console.error('REJ '+(e.reason&&e.reason.stack||e.reason)))");g.on('console',lambda m:er.add('C '+m.text[:200]) if m.type=='error' and 'net::' not in m.text else None)
        await c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','blob:','data:')) else r.abort())
        try:
            await g.goto('file://'+f,timeout=20000);await g.wait_for_timeout(1200);n=0;seen=set()
            for _ in range(90):
                k=await g.evaluate("""s=>{for(const e of document.querySelectorAll('button,[role=button],a[href],input[type=checkbox],[onclick]')){const r=e.getBoundingClientRect();if(r.width<2||r.height<2||e.disabled)continue;let v=true;for(let p=e;p;p=p.parentElement){const c=getComputedStyle(p);if(c.display==='none'||c.visibility==='hidden'||p.hidden){v=false;break}}if(!v)continue;const k=(e.id||e.className)+'|'+(e.textContent||'').trim().slice(0,20)+'|'+JSON.stringify(e.dataset);if(s.includes(k))continue;e.click();return k}return null}""",list(seen))
                if k is None:break
                seen.add(k);n+=1;await g.wait_for_timeout(110)
            ov=await g.evaluate("document.documentElement.scrollWidth-innerWidth")
            print(os.path.basename(f),W,'clicked',n,'overflow' if ov>3 else '',ov if ov>3 else '','ERR' if er else 'ok',list(er)[:4],flush=True)
        except Exception as e:print(os.path.basename(f),W,'EXC',str(e)[:200],flush=True)
        await c.close()
    await b.close()
asyncio.run(main())
