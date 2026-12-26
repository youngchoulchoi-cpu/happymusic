import sys;sys.argv=['x','x']
exec(open('/tmp/au/shots.py').read().split('async def main')[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);h=open(SRC,encoding='utf8').read();W,H,I=V['app']
    for cold in(True,False):
      c=await b.new_context(viewport={'width':W,'height':H},locale='ko-KR',color_scheme='dark');await c.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h) if r.request.url.startswith('https://appassets.androidplatform.net/index.html') else (r.continue_() if r.request.url.startswith(('blob:','data:')) else r.abort()))
      g=await c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));await g.add_init_script(I+";window.__op="+("true" if cold else "false")+";(function(){const L="+json.dumps(ns['songs'])+";window.__L=L;const o=Android;window.Android=new Proxy(o,{get:(t,k)=>k==='scan'?()=>JSON.stringify(L):k==='takeOpened'?()=>{if(!window.__op)return '';window.__op=false;return JSON.stringify({u:L[4].u,n:'x.mp3'})}:t[k]})})();")
      await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_function('window.__ready===true');await g.wait_for_timeout(1500)
      if not cold:
        await g.evaluate("window.__op=true;window.onAndroidOpen()");await g.wait_for_timeout(1500)
      print('cold' if cold else 'warm',await g.evaluate("[JSON.stringify(__L[4]).slice(0,110),[...document.querySelectorAll('.sheet.on')].map(e=>e.id),document.getElementById('mTitle').textContent]"),E);await g.screenshot(path=f'/tmp/w/op{int(cold)}.png')
    await b.close()
asyncio.run(main())
