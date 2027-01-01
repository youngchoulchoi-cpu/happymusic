# 게임 새 파일 받기: 처음에 예전 파일이 와도 저장하지 않고 새 파일을 씀
import asyncio
from playwright.async_api import async_playwright
NEW=open('/home/claude/happymusic/games/pangpang.html',encoding='utf8').read();OLD=NEW.replace('hm-game-v12','x')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':844},service_workers='block');mode=['old'];log=[]
        async def rt(r):
            u=r.request.url
            if 'appassets' in u:return await r.fulfill(body=open('/home/claude/glass.html',encoding='utf8').read(),content_type='text/html;charset=utf-8')
            if 'pangpang.html' in u:
                log.append(u[-45:]);h=OLD if mode[0]=='old' or (mode[0]=='mix' and '?v=' in u) else NEW;return await r.fulfill(body=h,content_type='text/plain;charset=utf-8',headers={'access-control-allow-origin':'*'})
            await r.abort()
        await c.route('**/*',rt);g=await c.new_page();await g.add_init_script("localStorage.tt2_onboarded='true';window.Android=new Proxy({pkg:()=>'com.happymusic.app',platform:()=>'android',appVersion:()=>'6.8',sdk:()=>34,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true},{get:(o,k)=>k in o?o[k]:undefined})")
        for m,want in(('old',False),('mix',True),('old',True)):
            mode[0]=m;log.clear();await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_timeout(2500);await g.evaluate("__tool.openTool('pang')");await g.wait_for_timeout(2500)
            got=await g.evaluate("__tool.TL.frames.pang.srcdoc.includes('hm-game-v12')");n=await g.evaluate("new Promise(r=>{const q=indexedDB.open('hmgames',1);q.onsuccess=()=>{const k=q.result.transaction('g').objectStore('g').getAllKeys();k.onsuccess=()=>r(k.result.join())}})")
            print('PASS' if got==want and (('pang12' in n)==want) else 'FAIL',m,got,n,len(log))
        await b.close()
asyncio.run(main())
