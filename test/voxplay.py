"""실제로 게임을 해 보며 어떤 대사가 언제 나오는지 + 말이 안 겹치는지"""
import asyncio,os,collections
from playwright.async_api import async_playwright
G='/home/claude/happymusic/games/';F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:400])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR');g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
        async def rt(r):
            u=r.request.url
            if u=='https://x.test/':return await r.fulfill(body=open(G+'pangpang.html').read().replace('const failN={};','const failN={};window.__e=s=>eval(s);').replace('const key=draw(k);if(!key)return false;','const key=draw(k);if(!key)return false;__log.push([Date.now(),k,key,pri,man&&man.dur?man.dur[key]:0]);'),content_type='text/html; charset=utf-8')
            if '/vox5/' in u:
                f=G+'vox5/'+u.split('/vox5/')[1].split('?')[0];return await r.fulfill(body=open(f,'rb').read(),headers={'access-control-allow-origin':'*'}) if os.path.exists(f) else await r.fulfill(status=404)
            await r.abort()
        await c.route('**/*',rt);await g.add_init_script("window.__log=[];window.__say=0;speechSynthesis.speak=()=>{__say++}");await g.goto('https://x.test/');await g.mouse.click(5,5);await g.wait_for_timeout(1500)
        await g.evaluate("document.querySelector('#gate').hidden=true;__e(`ME={uid:'u1',name:'테스트',role:'member'};prog.max=400`);0")
        async def play(n,mv,bad=False):
            await g.evaluate("n=>{__e('closeModal')();__e('startLevel')(n);return 0}",n);await g.wait_for_timeout(900)
            for i in range(mv):
                if await g.evaluate("__e('G.over')"):break
                await g.evaluate("__e(`(async()=>{const t=Date.now();while(G.busy&&Date.now()-t<9000)await wait(60);if(G.over)return;const m=findMove();if(m)await trySwap(m[0],m[1])})()`)")
            await g.wait_for_timeout(3200);return await g.evaluate("__e(`G.over?(goalsDone()?'win':'lose'):'play'`)")
        for n,m in((3,60),(10,60),(25,60),(40,60)):print('판',n,await play(n,m))
        await g.evaluate("__e(`startLevel(30)`)");await g.wait_for_timeout(2500);await g.evaluate("__e(`(async()=>{closeModal();VOX.stop();prog.items.hammer=3;prog.items.cross=3;prog.items.shuffle=3;prog.items.moves=3;G.aim='hammer';await aimAt(20)})()`)");await g.wait_for_timeout(3000)
        await g.evaluate("__e(`G.aim='cross';aimAt(27)`)");await g.wait_for_timeout(5500);await g.evaluate("__e(`useItem('moves')`)");await g.wait_for_timeout(2800);await g.evaluate("__e(`useItem('shuffle')`)");await g.wait_for_timeout(2500)
        await g.evaluate("__e(`prog.coins=0;buy('hammer')`)");await g.wait_for_timeout(2500);await g.evaluate("__e(`prog.coins=9999;buy('hammer')`)");await g.wait_for_timeout(2500);await g.evaluate("__e(`closeModal()`)")
        L=await g.evaluate("__log");C=collections.Counter(x[1] for x in L);print(dict(C));say=await g.evaluate("__say")
        cut=[(a[1],a[3],q[1],q[3],q[0]-a[0]) for a,q in zip(L,L[1:]) if q[0]-a[0]<a[4]*1000-60];weak=[x for x in cut if x[3]<=x[1] and x[3]<3]
        ok('폰 음성 안 씀',say==0,say);ok('덜 중요한 말이 하던 말을 안 끊음',not weak,weak[:5]);print('더 중요한 말이 끊은 횟수',len(cut),'/',len(L),cut[:8])
        ok('아이템·상점 대사',all(C[k] for k in('ham','cross','plus','shuf','poor','buy')),C);ok('시작·콤보·결과 대사',C['start'] and C['c3'] and any(C[k] for k in('s1','s2','s3','miracle','boss','lose','loseNear','bossLose')),C);ok('보스 대사',C['bossIn'] and (C['bossHit'] or C['bhalf']),C);ok('오류 없음',not er,er[:3])
        await b.close()
asyncio.run(main());print('fails',F)
