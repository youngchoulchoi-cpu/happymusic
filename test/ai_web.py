"""웹: AI 구슬은 보이고, 누르면 앱 설치 창 → 설치 파일 받기"""
import asyncio
src=open('/home/claude/happymusic/test/webfull100.py').read();exec(src.split("VIS=")[0])
UA={'and':'Mozilla/5.0 (Linux; Android 16; SM-S938N) AppleWebKit/537.36 Chrome/140.0 Mobile Safari/537.36','ios':'Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X) AppleWebKit/605.1.15 Version/19.0 Mobile/15E148 Safari/604.1','win':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/140.0 Safari/537.36'}
WANT={'and':('apk/HappyMusic.apk','안드로이드 앱 설치하기'),'ios':None,'win':('pc/HappyMusic-Setup-','윈도우 앱 설치하기')}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for k,ua in UA.items():
        c=await b.new_context(viewport={'width':390,'height':800},locale='ko-KR',service_workers='block',user_agent=ua,accept_downloads=True);g=await c.new_page();er=[];req=[];g.on('pageerror',lambda e:er.append(str(e)));c.on('request',lambda r:req.append(r.url))
        await c.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(body=b'PK',headers={'content-type':'application/octet-stream'}))
        await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__HMW={uid:'12345678-aaaa',name:'t',token:'x',err:{net:''},rpc:async f=>({ok:false}),clear(){},hash:'',pk:{}}}")
        await g.goto(U+'app.html');await g.wait_for_timeout(2500)
        ok(k+' 구슬 보임, 대화 창 없음',await g.evaluate("dAi.offsetWidth>40&&!document.getElementById('aiSheet')&&!window.__ai"))
        await g.click('#dAi');await g.wait_for_timeout(600);ok(k+' 설치 창',await g.evaluate("aiApp.classList.contains('on')&&aaT.textContent==='해피뮤직 앱 설치하기'"));await g.screenshot(path=f'/tmp/aa_{k}.png')
        w=WANT[k]
        if not w:ok(k+' 받기 단추 없이 안내',await g.evaluate("aaGo.hidden&&aaN.textContent.includes('아이폰')"))
        else:
            ok(k+' 단추 글자',await g.evaluate("aaGo.textContent")==w[1]);
            async with g.expect_download(timeout=8000) as d:await g.click('#aaGo')
            u=(await d.value).url;ok(k+' 파일 받기',w[0] in u and '__' not in u,u);ok(k+' 안내 바뀜','받고 있어요' in await g.evaluate("aaN.textContent"));ok(k+' 화면 그대로',g.url.endswith('app.html'))
        ok(k+' AI 서버에 안 보냄',not [x for x in req if 'happy-ai' in x]);ok(k+' 오류 없음',not er,er[:2]);await c.close()
    await b.close()
asyncio.run(main());print('fails',F)
