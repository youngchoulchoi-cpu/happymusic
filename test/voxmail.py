"""새 목소리가 실제로 재생되는지 + 고객지원 메일 양식"""
import asyncio,os,json,urllib.parse
from playwright.async_api import async_playwright
G='/home/claude/happymusic/games/';F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:400])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);c=await b.new_context(locale='ko-KR');g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));got=[]
        async def rt(r):
            u=r.request.url
            if u=='https://x.test/':return await r.fulfill(body=open(G+'pangpang.html').read(),content_type='text/html; charset=utf-8')
            if '/vox5/' in u:
                f=G+'vox5/'+u.split('/vox5/')[1].split('?')[0];got.append(os.path.basename(f));return await r.fulfill(body=open(f,'rb').read(),headers={'access-control-allow-origin':'*'}) if os.path.exists(f) else await r.fulfill(status=404)
            await r.abort()
        await c.route('**/*',rt);await g.add_init_script("window.__say=0;speechSynthesis.speak=()=>{__say++}");await g.goto('https://x.test/');await g.mouse.click(5,5);await g.wait_for_timeout(1500)
        await g.evaluate("window.__v=0;const o=SND.voice;SND.voice=b=>{__v++;return o(b)};0");Ks=list({k.rsplit('_',1)[0] for k in json.load(open(G+'vox5/mc/index.json'))['lines']})
        for k in Ks:
            for _ in range(3):await g.evaluate("k=>VOX.line(k)",k);await g.wait_for_timeout(110)
        await g.wait_for_timeout(600);r=await g.evaluate("[__v,__say]");ok(f'{len(Ks)}개 상황 모두 녹음으로 재생, 폰 음성 안 씀',r[0]>=len(Ks)*3-2 and r[1]==0,r);ok('오류 없음',not er,er[:3]);await c.close()
        for nm,nat in(('앱',1),('웹',0)):
            c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR');g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
            async def r2(r):
                if r.request.url=='https://x.test/':await r.fulfill(body=open('/home/claude/glass.html').read(),content_type='text/html; charset=utf-8')
                else:await r.abort()
            await c.route('**/*',r2);await g.add_init_script("localStorage.tt2_onboarded='true';localStorage.tt2_nick='\"영철\"';window.__o=[];HTMLAnchorElement.prototype.click=function(){__o.push(this.href)};"+("window.Android=new Proxy({openExternal:u=>__o.push(u),platform:()=>'android',pkg:()=>'com.happymusic.app',appVersion:()=>'7.0',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true},{get:(o,k)=>k in o?o[k]:undefined});" if nat else ''))
            await g.goto('https://x.test/');await g.wait_for_timeout(1500);await g.evaluate("__sup.openSup();__sup.supAsk('노래가 안 나와요 도와주세요')");await g.wait_for_timeout(300);await g.locator('[data-sa=admin]').last.click();await g.wait_for_timeout(300)
            u=(await g.evaluate("__o"))[-1];t=urllib.parse.unquote(u);ok(nm+' 메일 양식',u.startswith('mailto:dev.happymusic.app@outlook.kr') and '노래가 안 나와요 도와주세요' in t.split('body=')[1] and '영철' in t and '5.10.17' in t and await g.is_hidden('#talk'),t);
            if nat:print(t.split('body=')[1][:420])
            ok(nm+' 오류 없음',not er,er[:2])
        await b.close()
asyncio.run(main());print('fails',F)
