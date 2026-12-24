# 이전 버전(5.9.59) + 실제 서버 update.json → 자동으로 새 웹을 받는지
import asyncio,subprocess
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844})
    async def raw(r):
        u=r.request.url;o=subprocess.run(['curl','-sL',u],capture_output=True).stdout;await r.fulfill(status=200,headers={'access-control-allow-origin':'*'},body=o)
    await pg.route('https://raw.githubusercontent.com/**',raw);await pg.route('https://api.github.com/**',lambda r:r.abort())
    await pg.add_init_script("""localStorage.tt2_onboarded="true";window.Android=new Proxy({appVersion:()=>'5.35',sdk:()=>34,saveWeb:h=>{if(!sessionStorage.sv){sessionStorage.sv=(h.match(/WEB_VERSION='([^']+)/)||[])[1]+'|'+h.length+'|'+h.includes('lrclib.net/api')}return true},platform:()=>'android',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true},{get:(o,k)=>k in o?o[k]:undefined});""")
    pg.on('pageerror',lambda e:print('PE',str(e)[:200]));pg.on('request',lambda r:'github' in r.url and print(r.url[:110]))
    await pg.goto('file:///home/claude/glass_5.9.59.html');await pg.wait_for_timeout(9000);print(await pg.evaluate("[sessionStorage.sv,document.documentElement.className,document.getElementById('splashMsg').textContent,[...document.querySelectorAll('.sheet.on')].map(x=>x.id),localStorage.tt2_updTry]"));await b.close()
asyncio.run(main())
