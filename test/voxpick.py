"""목소리 4명 고르기·미리듣기. 인자: 목소리 폴더"""
import asyncio,os,sys,json
from playwright.async_api import async_playwright
G='/home/claude/happymusic/games/';SC='start bossIn bossHit bhalf blow boss bossLose retry more c3 c4 c5 c8 c12 big row bomb rain mix sp ice iceDone box boxDone goal near d5 d3 d1 bad hint shuf ham cross plus buy poor bonus s3 s2 s1 miracle all loseNear lose loseMany hello bstart lead behind b10 bwin blose bdraw batk'.split();D=sys.argv[1] if len(sys.argv)>1 else G+'vox5';F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:300])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        for th in('light','dark'):
            c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',color_scheme=th);g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));got=[]
            async def rt(r):
                u=r.request.url
                if u=='https://x.test/':return await r.fulfill(body=open(G+'pangpang.html').read(),content_type='text/html; charset=utf-8')
                if '/vox5/' in u:
                    f=D+'/'+u.split('/vox5/')[1].split('?')[0];got.append(u.split('/vox5/')[1].split('?')[0]);return await (r.fulfill(body=open(f,'rb').read(),headers={'access-control-allow-origin':'*'}) if os.path.exists(f) else r.fulfill(status=404))
                await r.abort()
            await c.route('**/*',rt);await g.add_init_script("window.__say=0;speechSynthesis.speak=()=>{__say++}");await g.goto('https://x.test/');await g.mouse.click(5,5);await g.wait_for_timeout(1200)
            ok(th+' 기본은 예능MC',await g.evaluate("VOX.who")=='mc' and all(x.startswith('mc/') for x in got) and got,got[:3]);await g.evaluate("window.__v=0;{const o=SND.voice;SND.voice=b=>{__v++;return o(b)}};document.querySelector('#gate').hidden=true;document.querySelector('[data-vox]').click()");await g.wait_for_timeout(300)
            await g.screenshot(path=f'/tmp/vp_{th}.png');got.clear();await g.click('[data-vt=guy]');await g.wait_for_timeout(500);ok(th+' 미리듣기: 재생만 되고 안 바뀜',await g.evaluate("__v")==1 and await g.evaluate("VOX.who")=='mc' and any(x.startswith('guy/') for x in got),got)
            await g.click('[data-vp=fairy]');await g.wait_for_timeout(900);got.clear();await g.evaluate("__v=0;VOX.line('s3')");await g.wait_for_timeout(700);r=await g.evaluate("[VOX.who,__v,__say]");ok(th+' 고르면 그 목소리로',r[0]=='fairy' and r[1]==1 and r[2]==0 and not any(not x.startswith('fairy/') for x in got),(r,got))
            for w in('mc','friend','fairy','guy'):
                await g.evaluate("w=>VOX.pick(w)",w);await g.wait_for_timeout(900);got.clear()
                M=json.load(open(G+'vox5/'+w+'/index.json'))['lines'];g2=await g.evaluate("K=>{__say=0;const o={};for(const k of K){o[k]=[];for(let i=0;i<12;i++)o[k].push(VOX._draw(k))}return o}",SC);bad=[(k,x) for k,v in g2.items() for x in v if x not in M];ok(f'{th} {w} {len(SC)}개 상황 모두 받은 녹음만',not bad,bad[:5]);used={x for v in g2.values() for x in v};ok(f'{th} {w} 받은 대사 전부 쓰임 ({len(used)}/{len(M)})',used==set(M),set(M)-used)
            await g.evaluate("VOX.pick('fairy')");await g.wait_for_timeout(300)
            await g.click('[data-vo]');ok(th+' 끄기',not await g.evaluate("VOX.on"));await g.reload();await g.wait_for_timeout(700);ok(th+' 다시 켜도 기억',await g.evaluate("VOX.who")=='fairy' and not await g.evaluate("VOX.on"));ok(th+' 오류 없음',not er,er[:2]);await c.close()
        await b.close()
asyncio.run(main());print('fails',F)
