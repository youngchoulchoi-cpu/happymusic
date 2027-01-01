# 해피 문서 인쇄: 크롬으로 실제 PDF 를 만들어 쪽 수와 모양 확인 (python3 docprint65.py docs.html 저장폴더)
import asyncio,sys,os
from playwright.async_api import async_playwright
A,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR');g=await c.new_page();g.on('pageerror',lambda e:print('오류',e))
        await g.add_init_script("window.print=()=>{window.__pr=(window.__pr||0)+1}")
        await g.goto('file://'+os.path.abspath(A));await g.wait_for_timeout(600);us=await g.evaluate("[...SAMPLES.keys()]");print(us)
        for u in us:
            await g.evaluate("u=>openDoc(u)",u);await g.wait_for_timeout(1500);k=await g.evaluate("V&&V.kind");vis=await g.is_visible('#vPrint')
            if k in(None,'msg','pdf'):print(u,k,vis);await g.evaluate("leaveViewer()");continue
            await g.evaluate("__pr=0");await g.click('#vPrint');await g.wait_for_timeout(700)
            if await g.evaluate("document.getElementById('sheet').classList.contains('on')"):await g.click('#sheet [data-m=all]')
            await g.wait_for_timeout(1500);n=await g.evaluate("__pr");land=k=='slides'
            f=O+'/'+''.join(x if x.isalnum()else'_'for x in u)+'.pdf';await g.pdf(path=f,format='A4',landscape=land,print_background=True,margin=dict(top='0',bottom='0',left='0',right='0'));await g.screenshot(path=f[:-4]+'_scr.png')
            r=os.popen(f'pdfinfo "{f}" | grep Pages').read().split()[-1];print('PASS'if n==1 else'FAIL',u,k,'화면 쪽',await g.evaluate("V.count?V.count():V.pages.length"),'인쇄 쪽',r);await g.evaluate("leaveViewer()")
        await b.close()
asyncio.run(main())
