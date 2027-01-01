# 단체 대결: 실제 SQL(pglite) + 화면 3개. 먼저 pang_group.sql 을 올린 시험 서버(8994)를 켜고 실행
import asyncio,urllib.request
from playwright.async_api import async_playwright
D='/home/claude/happymusic/games/pangpang.html'
F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else x,flush=True)
HOST="""<body style='margin:0'><script>const U=%d,c=async(...a)=>{const r=await (await fetch('/rpc',{method:'POST',body:JSON.stringify([U,...a])})).json();if(r&&r.err)throw Object.assign(new Error(r.err),{code:r.err});return r};
window.__pangNet={me:async()=>({id:'00000000-0000-0000-0000-00000000000'+U,nick:['','관리자','윤우','민지'][U],role:U===1?'admin':'member'}),submit:async()=>{},bt:{},gb:{create:()=>c('create'),join:x=>c('join',x),go:x=>c('go',x),get:x=>c('get',x),vote:(a,b)=>c('vote',a,b),start:x=>c('start',x),push:(a,b,d)=>c('push',a,b,d),event:(a,b,d)=>c('event',a,b,d),leave:x=>c('leave',x),invite:(a,b)=>c('invite',a,b),home:()=>c('home')}}</script><iframe src='/p' style='border:0;width:390px;height:844px'></iframe>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();W=[]
        for u in(1,2,3):
            x=await b.new_context(viewport={'width':390,'height':844});g=await x.new_page();g.on('pageerror',lambda e:ok('오류',False,str(e)[:300]))
            async def rt2(r,*_,who=u):
                if r.request.url.endswith('/rpc'):
                    q=await asyncio.to_thread(lambda:urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:8994',r.request.post_data.encode()).read());return await r.fulfill(content_type='application/json',body=q)
                if r.request.url.endswith('/p'):await r.fulfill(content_type='text/html;charset=utf-8',body=open(D,encoding='utf8').read().replace('window.__pangRecheck=','window.__t=c=>eval(c);window.__pangRecheck=',1))
                else:await r.fulfill(content_type='text/html;charset=utf-8',body=HOST%who)
            await x.route('http://127.0.0.1:8993/**',rt2);await g.goto('http://127.0.0.1:8993/h');W.append(g)
        await asyncio.sleep(2.5);f=[g.frames[1] for g in W]
        async def j(i,e):return await f[i].evaluate("c=>{const r=__t(c);return r instanceof Promise?null:r}",e)
        async def W8(i,e,n,t=12):
            for _ in range(t*5):
                if await j(i,e):ok(n,True);return
                await asyncio.sleep(.2)
            ok(n,False,await j(i,"$('#card').innerText.slice(0,300)"))
        for i in range(3):await j(i,"prog.tips=new Proxy({},{get:()=>1});closeModal()")
        await f[0].click('#vsBtn');await W[0].screenshot(path='/tmp/g0.png');await f[0].click('[data-a=gnew]');await W8(0,"!!$('#gbS')",'방 화면');code=await j(0,'BT.room.code')
        ok('혼자면 시작 못 함',await f[0].is_disabled('#gbS'))
        await f[0].click('[data-a=ginv]');await W8(0,"!!document.querySelector('[data-gi]')",'친구 목록');ok('친구 이름이 화면 안에 보임',await j(0,"(()=>{const c=$('#card').getBoundingClientRect(),r=document.querySelector('.gf div span').getBoundingClientRect();return r.top>c.top&&r.bottom<c.bottom-70&&r.width>40})()"));await W[0].screenshot(path='/tmp/g6.png');await f[0].click('.gf div:has-text("윤우") button');await f[0].click('[data-a=ginv]')
        await asyncio.sleep(.6);await j(1,"gbCheck()");await W8(1,"!!document.querySelector('[data-gj]')",'초대 창');await W[1].screenshot(path='/tmp/g1.png');await f[1].click('[data-gj]')
        await f[2].click('#vsBtn');await f[2].fill('#bcode',code);await f[2].click('[data-a=bj]');await W8(2,"!!$('#gbS')",'코드로 참가');await W8(0,"BT.room.n===3",'3명')
        for i,v in((0,'5'),(1,'777'),(2,'777')):await f[i].fill('#gvIn',v);await f[i].click('[data-a=gvote]')
        await W8(0,"BT.room.votes.length&&BT.room.votes[0].join()==='777,2'",'투표 집계');await f[0].fill('#gvIn','10001');await f[0].click('[data-a=gvote]');ok('범위 안내','10,000' in await f[0].inner_text('#gbE'))
        await f[0].click('#gbP button:has-text("윤우")');await W8(1,"BT.room.inf===true",'윤우만 무한');ok('민지는 아님',not await j(2,"BT.room.inf"));ok('회원은 이벤트 버튼 없음',await f[1].locator('[data-a=gall],[data-ge]').count()==0)
        await asyncio.sleep(2);await W[0].screenshot(path='/tmp/g2.png');await W[1].screenshot(path='/tmp/g3.png')
        await f[0].click('#gbS');
        for i in range(3):await W8(i,"!!(BT&&BT.phase==='play')",f'{i+1}번 시작',16)
        ok('투표 1등 스테이지',await j(1,"G.n")==777);ok('같은 판',len({await j(i,"G.board.flat().map(t=>t&&t.t).join()") for i in range(3)})==1)
        ok('아이템 표시',[await j(i,"document.querySelector('#items b').textContent") for i in range(3)]==['∞','∞','2'],[await j(i,"document.querySelector('#items b').textContent") for i in range(3)])
        await f[1].click('#items [data-it=hammer]');await j(1,"aimAt(G.board.flat().findIndex(t=>t&&t.t>=0))");await asyncio.sleep(2);ok('무한이면 안 줄어듦',await j(1,"prog.items.hammer")==2)
        await j(0,"G.score=3000");await j(1,"G.score=9000");await j(2,"G.score=6000");await asyncio.sleep(4)
        t=[await j(i,"$('#vsX').textContent") for i in range(3)];ok('실시간 순위',t==['3위 / 3명','1위 / 3명','2위 / 3명'],t);await W[2].screenshot(path='/tmp/g4.png')
        for i in range(3):await j(i,"BT.endAt=Date.now()")
        for i in range(3):await W8(i,"BT&&BT.phase==='result'",f'{i+1}번 결과')
        ok('등수',['1위' in await f[1].inner_text('#card'),'2위' in await f[2].inner_text('#card')]==[True,True]);await W[1].screenshot(path='/tmp/g5.png')
        await asyncio.sleep(3.8);await f[1].click('#gbA');await W8(1,"!!$('#gbS')&&BT.room.host",'한 번 더: 먼저 누른 사람이 방장');await f[2].click('#gbA');await W8(1,"BT.room.n===2",'친구 돌아옴');ok('이벤트 초기화',not await j(1,"BT.room.inf"))
        await f[2].click('[data-a=bcancel]');await W8(1,"BT.room.n===1",'나가기')
        await b.close()
    print('fails',F)
asyncio.run(main())
