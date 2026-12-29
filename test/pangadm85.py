# 도파민 팡팡 관리자 무제한 시험: python3 pangadm85.py
import asyncio,os,http.server,threading,functools
from playwright.async_api import async_playwright
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','games')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/host':
            s.send_response(200);s.send_header('content-type','text/html;charset=utf-8');s.end_headers()
            s.wfile.write(b"<body style='margin:0'><script>window.S=[];var R=location.hash;window.__pangNet={me:async()=>({id:'u',nick:'t',role:window.ROLE}),submit:async(...a)=>{S.push(a)}}</script>")
        elif s.path=='/pangpang.html':
            h=open(D+'/pangpang.html',encoding='utf8').read().replace('window.__pangRecheck=','window.__t=c=>eval(c);window.__pangRecheck=',1).encode()
            s.send_response(200);s.send_header('content-type','text/html;charset=utf-8');s.end_headers();s.wfile.write(h)
        else:super().do_GET()
F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else x)
async def main():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',8993),functools.partial(H,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for role in('admin','member'):
            c=await b.new_context(viewport={'width':390,'height':844});g=await c.new_page();g.on('pageerror',lambda e:ok('오류',False,str(e)[:300]))
            await g.goto('http://127.0.0.1:8993/host')
            await g.evaluate("r=>{ROLE=r;const f=document.createElement('iframe');f.src='/pangpang.html';f.style='border:0;width:390px;height:844px';document.body.append(f)}",role)
            await g.wait_for_timeout(2500);f=g.frames[1]
            j=lambda e:f.evaluate("c=>{const r=__t(c);return r instanceof Promise?null:r}",e)
            await j("prog.tips=new Proxy({},{get:()=>1});closeModal()");A=role=='admin'
            await j("showMap(100)");ok(role+' 5,001 스테이지',await j("!document.querySelector('#grid button').disabled")==A)
            ok(role+' 코인',await j("$('#coinM').textContent")==('∞' if A else '100'))
            if A:await g.screenshot(path='/tmp/pa_map.png');await j("document.querySelector('#grid button').click()")
            else:await j("startLevel(1)")
            await g.wait_for_timeout(1500)
            n0=await j("JSON.stringify([prog.items,prog.coins,G.moves])")
            await j("closeModal();G.busy=false;for(const i of[1,2,3])useItem('moves')");await g.wait_for_timeout(300)
            m=await j("[prog.items.moves,G.moves]");import json;o=json.loads(n0)
            ok(role+' +5 이동 3번',m==([2,o[2]+15] if A else [0,o[2]+10]),(m,o))
            ok(role+' 아이템 표시',await j("document.querySelector('#items b').textContent")==('∞' if A else '2'))
            if A:
                await j("closeModal();useItem('hammer');aimAt(30)");await g.wait_for_timeout(2500);ok('망치 안 줄어듦',await j("prog.items.hammer")==2)
                await g.screenshot(path='/tmp/pa_game.png')
                await j("lose()");ok('이어하기 무제한',"(∞개)" in await f.inner_text('#card'))
                await j("document.querySelector('[data-a=cont]').click()");ok('이어하기 후',await j("prog.items.moves")==2)
            await j("closeModal();G.busy=true;G.moves=0;G.score=99999999;win()");await g.wait_for_timeout(2500)
            r=await j("[prog.max,Object.keys(prog.stars).join(),prog.best||0]")
            ok(role+' 기록',r==([1,'',0] if A else [2,'1',99999999]),r);ok(role+' 랭킹 전송',(await g.evaluate("S.length")==0)==A)
            if A:await j("document.querySelector('[data-a=map]').click()");await g.wait_for_timeout(300);ok('지도는 하던 곳으로',await j("page")==100)
        await b.close()
    print('fails',F)
asyncio.run(main())
