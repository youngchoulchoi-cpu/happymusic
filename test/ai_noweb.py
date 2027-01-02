"""웹에는 해피 AI 가 없어야 함"""
import asyncio
src=open('/home/claude/happymusic/test/webfull100.py').read();exec(src.split("VIS=")[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':800},locale='ko-KR',service_workers='block');g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__HMW={uid:'12345678-aaaa',name:'t',token:'x',err:{net:''},rpc:async f=>({ok:false}),clear(){},hash:'',pk:{}}}")
    await g.goto(U+'app.html');await g.wait_for_timeout(2500)
    ok('웹에 AI 없음',await g.evaluate("!document.getElementById('dAi')&&!document.getElementById('aiSheet')&&!window.__ai&&!document.documentElement.classList.contains('hasAi')"))
    x=await g.evaluate("[dHome.offsetWidth,mini.offsetWidth,dSearch.offsetWidth,document.querySelectorAll('.dock>*').length]");ok('하단바 원래대로',x[0]==58 and x[3]==3 and x[1]>190,x)
    await g.evaluate("dSearch.click()");ok('검색 됨',await g.evaluate("!search.hidden"));ok('오류 없음',not er,er[:2]);await b.close()
asyncio.run(main());print('fails',F)
