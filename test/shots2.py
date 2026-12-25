import asyncio,sys
exec(open('/tmp/au/shots.py').read().split('async def main')[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();h=open(SRC,encoding='utf8').read()
    c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',color_scheme='dark');await c.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h) if r.request.url.startswith('https://appassets.androidplatform.net/index.html') else (r.continue_() if r.request.url.startswith(('blob:','data:')) else r.abort()))
    n=0
    for js in ("document.getElementById('fold_game').click()","document.getElementById('fold_apps').click()","document.getElementById('fold_set').click()","document.getElementById('fold_music').click()","document.querySelector('.gear:not(#webBtn)').click()","document.querySelector('.gear:not(#webBtn)').click();setTimeout(()=>{const e=document.querySelector('.sheet.on .sb');e.scrollTop=700},600)","document.querySelector('.tile').click()","document.getElementById('mini').click()","document.getElementById('dSearch').click()","document.getElementById('dSearch').click();setTimeout(()=>{const q=document.getElementById('q');q.value='캘';q.dispatchEvent(new Event('input'))},300)","document.querySelector('.fold.all').click()"):
        g=await c.new_page();g.on('pageerror',lambda e:print('PE',str(e)[:200]));await g.add_init_script(APP);await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_function('window.__ready===true');await g.wait_for_timeout(600)
        await g.evaluate(js);await g.wait_for_timeout(1300);n+=1;await g.screenshot(path=f'/tmp/w/{TAG}_s{n}.png');await g.close()
    await b.close()
  from PIL import Image
  o=Image.new('RGB',(390*n,844))
  for i in range(n):o.paste(Image.open(f'/tmp/w/{TAG}_s{i+1}.png').convert('RGB'),(390*i,0))
  o.save(f'/tmp/w/{TAG}_s.png')
asyncio.run(main())
