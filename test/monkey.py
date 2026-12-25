import asyncio,re,sys,os
from playwright.async_api import async_playwright
A='/home/claude/hmkb/assets/';P=[A+f for f in ('calendar.html','camera.html','dict.html','docs.html','files.html','gallery.html','launcher.html','notes.html','recorder.html','reminder.html')]+['/home/claude/happymusic/games/'+f for f in ('arcade.html','pangpang.html','slasher.html','suika.html','tanghulu.html')]
JS="""async seed=>{let r=seed;const R=()=>(r=(r*1103515245+12345)&0x7fffffff)/0x7fffffff;const vis=e=>{const b=e.getBoundingClientRect();if(b.width<2||b.height<2||e.disabled)return false;const h=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return h&&(e.contains(h)||h.contains(e))};
for(let i=0;i<260;i++){const l=[...document.querySelectorAll('button,[role=button],input,select,textarea,[onclick],[data-id],li')].filter(vis);if(l.length){const e=l[Math.floor(R()*l.length)];if(/INPUT|TEXTAREA/.test(e.tagName)&&!/checkbox|radio|range|date|time|file|color/.test(e.type)){e.value='시험 '+i;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))}else if(e.type!=='file'){e.click();if(R()<.25)e.click()}}
if(R()<.08&&window.onAndroidBack)window.onAndroidBack();if(R()<.05)document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await new Promise(z=>setTimeout(z,R()<.5?5:45))}}"""
async def one(b,f,seed):
    c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR');g=await c.new_page();er={}
    g.on('pageerror',lambda e:er.setdefault(str(e)[:160]+' '+str((re.findall(r':\d+:\d+',e.stack or '') or ['?'])[:3]),1));g.on('dialog',lambda d:asyncio.ensure_future(d.accept('시험')))
    await g.add_init_script("addEventListener('unhandledrejection',e=>console.error('REJ '+(e.reason&&e.reason.stack||e.reason)))");g.on('console',lambda m:er.setdefault('C '+m.text[:260],1) if m.type=='error' and 'net::' not in m.text else None)
    await c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','blob:','data:')) else r.abort())
    try:
        await g.goto('file://'+f);await g.wait_for_timeout(700);await asyncio.wait_for(g.evaluate(JS,seed),60)
    except Exception as e:er['EXC '+str(e)[:120]]=1
    print(os.path.basename(f),seed,'ERR '+' || '.join(er) if er else 'ok',flush=True);await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
    for f in P:await asyncio.gather(*(one(b,f,s) for s in(1,7,42)))
    await b.close()
asyncio.run(main())
