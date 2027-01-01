# 맨 아래 링크(약관·개인정보·고객지원 메일): 앱, PC, 웹 로그인, 웹 로그인 뒤. pk 시험 서버 환경에서 실행 (K=열쇠)
import re,sys,urllib.parse
src=open('/home/claude/pk/nv82.py').read();i=src.index("    c=await ctx(viewport={'width':390,'height':840});w=await c.new_page()")
body='''
    def mail(u):
        q=urllib.parse.urlparse(u);d=urllib.parse.parse_qs(q.query);return q.path,d['subject'][0],d['body'][0]
    H='#home'
    for nm,ini,url in(('앱',AN,'https://appassets.androidplatform.net/index.html'),('PC',PC,'http://127.0.0.1:47831/')):
        H='#home' if nm=='앱' else '.dFoot'
        c=await ctx(viewport={'width':390 if nm=='앱' else 1280,'height':840});g=await c.new_page();g.on('pageerror',lambda e:'pushOn' in str(e) or print('PE',str(e)[:200]));await g.add_init_script(ini);await g.goto(url);await g.wait_for_timeout(2500);await g.screenshot(path=f'/tmp/ft0_{nm}.png');print(nm,await g.evaluate("[...document.querySelectorAll('.view')].map(x=>x.id+x.hidden)+' '+document.documentElement.className+' '+getComputedStyle(document.querySelector('#home .ft')).display+document.querySelector('#home').getBoundingClientRect().width"))
        await g.evaluate("scrollTo(0,1e6)");await g.wait_for_timeout(500);await g.screenshot(path=f'/tmp/ft_{nm}.png')
        for k in('terms','privacy'):
            await g.click(H+f' [data-ft={k}]');await g.wait_for_timeout(150);x=await g.evaluate('window.__ext&&window.__ext.pop()');ok(nm+' '+k,x==S+'/happymusic/'+k+'/',x)
        if nm=='앱':await g.click(H+' [data-ft=mail]');await g.wait_for_timeout(200);x=await g.evaluate('window.__ext.pop()')
        else:
            await g.evaluate("document.addEventListener('click',e=>{if(e.target.dataset.ft)e.preventDefault()})");await g.click(H+' [data-ft=mail]');x=await g.get_attribute(H+' [data-ft=mail]','href')
        a=mail(x);ok(nm+' 메일 양식',a[0]=='dev.happymusic.app@outlook.kr' and '문의 종류' in a[2] and '5.9.88' in a[2],a);print(a[1],a[2]) if nm=='앱' else print(a[2][-90:])
        await g.evaluate("document.querySelector('#settings .ft')&&1");ok(nm+' 설정에도',await g.locator('#settings .ft a').count()==3);await c.close()
    H='#home';c=await ctx(viewport={'width':390,'height':840});w=await c.new_page();w.on('pageerror',lambda e:print('PE',str(e)[:200]));w.on('console',lambda m:m.type=='error' and print('CE',m.text[:220]))
    await w.goto(S+'/happymusic/');await w.wait_for_selector('#kk');await w.evaluate("scrollTo(0,1e6)");await w.wait_for_timeout(400);await w.screenshot(path='/tmp/ft_login.png')
    await w.evaluate("document.addEventListener('click',e=>{if(e.target.id==='ml')e.preventDefault()})");await w.click('#ml');a=mail(await w.get_attribute('#ml','href'));ok('웹 로그인 메일',a[0]=='dev.happymusic.app@outlook.kr' and '웹 로그인 화면 5.9.88' in a[2],a)
    for k,n in(('terms','이용약관'),('privacy','개인정보처리방침')):
        await w.goto(S+'/happymusic/'+k+'/');ok('웹 '+k,n in await w.inner_text('h1'));await w.screenshot(path=f'/tmp/ft_{k}.png')
    await w.goto(S+'/happymusic/');R('reset');await w.click('#kk');await w.wait_for_selector('#uni:not([hidden])',timeout=40000);await w.click('#uN');await w.wait_for_selector('#awB',timeout=20000);await w.wait_for_timeout(1200);await w.evaluate("scrollTo(0,1e6)");await w.wait_for_timeout(400);await w.screenshot(path='/tmp/ft_web.png')
    async with c.expect_page() as pi:await w.click(H+' [data-ft=terms]')
    ok('웹 새 탭으로 약관',(await pi.value).url.endswith('/terms/'));await w.click(H+' [data-ft=mail]');ok('웹 메일','웹 5.9.88' in mail(await w.get_attribute(H+' [data-ft=mail]','href'))[2])
    print('fails',F);sv.kill()
asyncio.run(main())
'''
exec(compile(src[:i]+body.lstrip('\n'),'t','exec'))
