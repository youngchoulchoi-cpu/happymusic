"""웹 버전(암호 푼 실제 결과물 + 보안 규칙 그대로)에서 기능이 다 열리는지"""
import asyncio,http.server,threading,glob,gzip,base64,os,re
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from playwright.async_api import async_playwright
S='/home/claude/site';K=base64.b64decode(re.search(r'K="([^"]+)"',open('/home/claude/pk/runnv.sh').read())[1]);e=open(glob.glob(S+'/app-*.enc')[0],'rb').read();APP=gzip.decompress(AESGCM(K).decrypt(e[:12],e[12:],None))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=S,**k)
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path.startswith('/app.html'):s.send_response(200);s.send_header('content-type','text/html; charset=utf-8');s.end_headers();s.wfile.write(APP);return
        super().do_GET()
v=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=v.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{v.server_port}/'
F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:300],flush=True)
VIS="()=>[...document.querySelectorAll('[id$=Card]')].filter(e=>{if(e.hidden||getComputedStyle(e).display==='none')return false;return !!e.closest('.fdSheet,#home,#libr,main,.home')}).map(e=>e.id)"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-gl=swiftshader'])
    for nm,w,h in(('폰',390,844),('PC',1360,900)):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR',service_workers='block');g=await c.new_page();er=[];g.on('pageerror',lambda x:er.append(str(x)));g.on('console',lambda m:er.append('CSP '+m.text[:200]) if 'Content Security Policy' in m.text else None)
        await c.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith(('blob:','data:')) else r.abort())
        await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__HMW={uid:'12345678-aaaa',name:'t',token:'x',E:{},err:{},rpc:()=>new Promise(()=>{}),clear(){},hash:'',pk:{}}}")
        await g.goto(U+'app.html');await g.wait_for_timeout(2500)
        ids=await g.evaluate(VIS);print(nm,ids);ok(nm+' 해피톡 없음','talkCard' not in ids and not await g.locator('#talkCard:visible').count())
        fd=await g.evaluate("[...document.querySelectorAll('[data-apf]')].filter(e=>e.offsetWidth).map(e=>e.innerText.trim().replace(/\\n/g,' '))");print(' 폴더',fd);await g.screenshot(path=f'/tmp/wb_{nm}.png',full_page=False)
        for i in [x for x in ids if x not in('plCard',)]:
            n=len(er);await g.evaluate("i=>document.getElementById(i).click()",i);await g.wait_for_timeout(2600 if i in('blkCard','ethCard','tghCard','pangCard','pengCard') else 1100)
            o=await g.evaluate("[['tool','game','rps','g2','star','sup'].filter(i=>document.getElementById(i)&&!document.getElementById(i).hidden),[...document.querySelectorAll('.sheet.on')].map(x=>x.id)]")
            ok(f'{nm} {i} 열림',bool(o[0] or o[1]) and len(er)==n,(o,er[n:n+3]))
            if nm=='폰' and i in('pangCard','blkCard','starCard','diaryCard'):await g.screenshot(path=f'/tmp/wb_{i}.png')
            if i=='pangCard':
                f=next(x for x in g.frames if 'pangpang' in x.url);ok(nm+' 팡팡 로그인 안 물음',await f.evaluate("document.querySelector('#gate').hidden&&getComputedStyle(document.querySelector('#rankBtn')).display==='none'"))
            for _ in range(4):await g.evaluate("window.onAndroidBack&&window.onAndroidBack()")
            await g.wait_for_timeout(200)
        n=len(er);await g.evaluate("document.getElementById('gear').click()");await g.wait_for_timeout(700);ok(nm+' 설정 열림',await g.evaluate("document.getElementById('settings').classList.contains('on')") and len(er)==n,er[n:]);await g.screenshot(path=f'/tmp/wb_set_{nm}.png')
        ok(nm+' 오류 없음',not er,er[:6]);await c.close()
    await b.close()
asyncio.run(main());print('fails',F)
