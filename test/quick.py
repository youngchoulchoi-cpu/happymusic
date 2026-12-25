# 해피 인터넷 홈 바로가기 + 보안 (새 앱만)
import asyncio,json
from playwright.async_api import async_playwright
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:400],flush=True)
def AND(new):return "window.__c=[];window.Android=new Proxy({%sappVersion:()=>'6.1',sdk:()=>34,saveWeb:()=>true,platform:()=>'android',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,isNight:()=>false,hasBrowser:()=>true,brOpen:u=>{__c.push('open:'+u);return true},brLoad:u=>__c.push('load:'+u),brCmd:n=>__c.push('cmd'+n),pushInfo:()=>'{}'},{get:(o,k)=>k in o?o[k]:undefined});localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';localStorage.tt2_mvLater='1';"%("pkg:()=>'com.happymusic.app'," if new else '')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();er=[]
    async def new(nw=True,extra=''):
        c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',has_touch=True);await c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','blob:','data:')) else r.abort())
        g=await c.new_page();g.on('pageerror',lambda e:er.append(str(e)));await g.add_init_script("if(!sessionStorage.i){sessionStorage.i=1;"+extra+"}"+AND(nw));await g.goto('file:///home/claude/glass.html');await g.wait_for_function('window.__ready===true');await g.evaluate('__pro.openWeb()');await g.wait_for_timeout(500);return g
    names=lambda g:g.evaluate("[...document.querySelectorAll('.wQuick .wQ:not(.add) span')].map(x=>x.textContent)")
    o=await new(False);ok('old app/PC: home unchanged',await o.locator('[data-qka]').count()==0 and len(await names(o))==8)
    g=await new();n=await names(g);ok('new app: same 8 defaults + add button',len(n)==8 and await g.locator('.wQ.add').count()==1,n);await g.screenshot(path='/tmp/w/q1.png')
    await g.click('.wQ.add');await g.wait_for_timeout(200)
    async def tr(u,nm=''):
        await g.fill('#qkU',u);await g.fill('#qkN',nm);await g.click('#qkS');await g.wait_for_timeout(120);return (await g.inner_text('#qkM')) if await g.is_visible('#qkForm') else 'SAVED'
    for u in('javascript:alert(1)','java\tscript:alert(1)',' JaVaScRiPt:alert(1)','data:text/html,<b>x','file:///sdcard/a.html','content://x/y','intent://a#Intent;end','blob:https://a.com/x','about:blank','vbscript:x'):
        x=await tr(u);ok('blocked '+repr(u),'쓸 수 없는' in x,x)
    x=await tr('https://naver.com@evil.com/login');ok('login-in-address trick blocked','가짜 사이트' in x,x);await g.screenshot(path='/tmp/w/q2.png')
    for u in('hello','https://','http:///x','a b','https://appassets.androidplatform.net/index.html'):
        x=await tr(u);ok('not an address '+repr(u),'다시 확인' in x,x)
    x=await tr('https://m.naver.com');ok('duplicate','이미 있는' in x,x)
    x=await tr('https://nаver.com');ok('look-alike letters warned with the real address','xn--' in x,x);await g.screenshot(path='/tmp/w/q3.png')
    x=await tr('192.168.0.1');ok('warning needs a second tap',await g.inner_text('#qkS')=='그래도 저장');ok('numeric address warned','숫자' in x,x)
    x=await tr('http://example.com:8080/a?b=1#c','<img src=x onerror=window.__xss=1>');ok('host:port saved as https',x=='SAVED',x)
    n=await names(g);ok('name is shown as text only',n[-1]=='<img src=x onerror=windo'[:24] and await g.evaluate('window.__xss')is None and await g.locator('.wQuick img').count()==0,n[-1])
    await g.click('.wQuick .wQ:nth-last-child(2)');await g.wait_for_timeout(300);c=await g.evaluate('__c');ok('tap opens it','open:https://example.com:8080/a?b=1#c' in c,c)
    await g.evaluate("onBrowser({e:'title',u:'http://plain.test/x',t:'평문 사이트',b:false,f:false})");await g.evaluate("onBrowser({e:'finish',u:'http://plain.test/x',t:'평문 사이트',b:false,f:false})");await g.wait_for_timeout(200);ok('http page shows a warning',await g.evaluate("document.getElementById('wLock').classList.contains('bad')") and '암호화되지' in await g.inner_text('#wWarn'));await g.screenshot(path='/tmp/w/q4.png')
    await g.evaluate("onBrowser({e:'title',u:'https://good.test/x',t:'좋은 사이트',b:false,f:false})");await g.click('#wMenuB');await g.click('[data-wact=qkadd]');await g.wait_for_timeout(150);ok('menu fills the current page',await g.input_value('#qkU')=='https://good.test/x' and await g.input_value('#qkN')=='좋은 사이트');await g.click('#qkS');await g.wait_for_timeout(200)
    await g.click('#wHome');await g.wait_for_timeout(200);n=await names(g);ok('added from menu',n[-1]=='좋은 사이트' and len(n)==10,n)
    await g.click('[data-qka=edit]');await g.wait_for_timeout(200);await g.screenshot(path='/tmp/w/q5.png');ok('edit mode: every item can be deleted',await g.locator('[data-qkx]').count()==10)
    bx=await g.locator('[data-qkx="0"]').bounding_box();ok('delete button is easy to press',bx['width']>=28 and bx['y']>0,bx)
    await g.click('[data-qkx="0"]');n=await names(g);ok('deleted',len(n)==9 and n[0]=='Google',n);await g.screenshot(path='/tmp/w/q6.png')
    await g.click('[data-qka=undo]');n=await names(g);ok('undo puts it back in place',n[0]=='NAVER' and len(n)==10,n)
    await g.click('[data-qke="1"]');await g.wait_for_timeout(150);await g.fill('#qkN','구글');await g.click('#qkS');await g.wait_for_timeout(150);n=await names(g);ok('rename',n[1]=='구글' and len(n)==10,n)
    for _ in range(10):await g.click('[data-qkx="0"]')
    ok('can remove all; still removed after restart',await names(g)==[]);await g.reload();await g.wait_for_function('window.__ready===true');await g.evaluate('__pro.openWeb()');await g.wait_for_timeout(400);ok('empty message',await names(g)==[] and '바로가기가 없어요' in await g.inner_text('#wStartP'))
    await g.click('[data-qka=edit]');await g.click('[data-qka=reset]');ok('reset asks once',await names(g)==[]);await g.click('[data-qka=reset]');ok('reset restores 8',len(await names(g))==8)
    bx=await g.locator('.wQuick .wQ').first.bounding_box();await g.mouse.move(bx['x']+30,bx['y']+30);await g.mouse.down();await g.wait_for_timeout(750);await g.mouse.up();await g.wait_for_timeout(200);ok('long press -> edit mode, page not opened',await g.locator('[data-qkx]').count()==8 and await g.is_visible('#wStartP') and not await g.evaluate("document.querySelector('#wPanel:not([hidden])')!=null"))
    # 저장된 값이 오염돼도 (백업 복원 등)
    h=await new(True,"localStorage.tt2_brQk=JSON.stringify([{n:'나쁨',u:'javascript:alert(1)'},{n:'x',u:'https://a@b.com'},null,5,{n:'정상',u:'https://ok.test/'},{u:'https://ok.test'}]);")
    ok('bad saved entries are dropped',await names(h)==['정상'],await names(h));await h.evaluate("(()=>{const b=document.createElement('button');b.dataset.wu='javascript:alert(1)';document.getElementById('wStartP').append(b);b.click()})()");await h.wait_for_timeout(200);c=await h.evaluate('__c');ok('unsafe address never reaches the browser',not any('javascript' in x for x in c),c)
    await h.evaluate("__pro.openWeb('https://bad.test/')");await h.wait_for_timeout(200);await h.evaluate("onBrowser({e:'ssl',u:'https://bad.test/',t:''})");await h.wait_for_timeout(100);ok('bad certificate message','bad.test' in await h.inner_text('#wWarn'));await h.screenshot(path='/tmp/w/q7.png');await h.click('#wHome');ok('warning goes away on home',await h.is_hidden('#wWarn'))
    k=await new(True,"localStorage.tt2_brQk=JSON.stringify(Array.from({length:40},(_,i)=>({n:'s'+i,u:'https://s'+i+'.test/'})));");ok('max 30',len(await names(k))==30);await k.click('.wQ.add');await k.wait_for_timeout(100);ok('31st refused',await k.is_hidden('#wPanel'))
    m=await new(True,"localStorage.tt2_brBm=JSON.stringify([{u:'https://my.test/',t:'내북마크'}]);");ok('bookmarks already on home are kept',(await names(m))[0]=='내북마크')
    ok('no page errors',er==[],er);await b.close()
  print('fails',F)
asyncio.run(main())
