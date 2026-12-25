import asyncio,json
from playwright.async_api import async_playwright
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:500],flush=True)
J=open('/tmp/update.json').read()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();er=[]
    async def new(page,vers,me,extra=''):
        c=await b.new_context(viewport={'width':390,'height':844},color_scheme='dark',locale='ko-KR')
        async def rt(r):
            u=r.request.url
            if 'update.json' in u:await r.fulfill(status=200,headers={'access-control-allow-origin':'*'},body=J)
            elif u.startswith(('file:','blob:','data:')):await r.continue_()
            else:await r.abort()
        await c.route('**/*',rt);g=await c.new_page();g.on('pageerror',lambda e:er.append(str(e)))
        await g.add_init_script("window.__c=[];const V=%s;window.Android=new Proxy({pkgVersion:p=>V[p]||'',appVersion:()=>'%s',sdk:()=>34,canInstall:()=>true,downloadUpdate:u=>{__c.push('dl:'+u);return 5},updateStatus:()=>'8,1,1',installUpdate:()=>{__c.push('install');return true},openApp:p=>{__c.push('open:'+p);return true},appInfo:p=>__c.push('info:'+p),openExternal:u=>__c.push('ext:'+u),saveWeb:()=>true,scan:()=>'[]',platform:()=>'android',hasPerm:()=>true,hasAllFiles:()=>true%s},{get:(o,k)=>k in o?o[k]:undefined});localStorage.tt2_onboarded='1';localStorage.tt2_mvLater='1';"%(json.dumps(vers),me,extra))
        await g.goto('file://'+page);await g.wait_for_timeout(1200);return g
    N,O,A1,A2='com.happymusic.app','com.turntable.player','com.turntable.updater','com.happymusic.updater';NEW='/home/claude/agent2/assets/index.html';U='HappyMusic-v6.1.apk'
    g=await new(NEW,{N:'6.1',A1:'1.0'},'2.0');ok('6.1 installed: up to date',await g.inner_text('#stT')=='최신 버전이에요' and await g.inner_text('#vCur')=='6.1');ok('old helper cleanup offered, old app not',await g.is_visible('#oldAg') and await g.is_hidden('#oldGo'));await g.screenshot(path='/tmp/w/ag1.png');await g.click('#open');await g.click('#oldAg');c=await g.evaluate('__c');ok('open/cleanup targets',c==['open:'+N,'info:'+A1],c)
    ok('notes short, button on screen',(await g.locator('#go').bounding_box())['y']<600 and len((await g.inner_text('#notes')).split('\n'))==3);await g.click('#nMore');ok('show all notes',len((await g.inner_text('#notes')).split('\n'))>10)
    g=await new(NEW,{N:'6.0',O:'5.35'},'2.0');ok('6.0 -> 6.1','6.0 → 6.1' in await g.inner_text('#stT') and await g.is_visible('#oldGo'));await g.click('#go');await g.wait_for_timeout(900);c=await g.evaluate('__c');ok('installs 6.1',c[0].endswith(U) and c[-1]=='install',c)
    g=await new(NEW,{O:'5.35'},'2.0');ok('only the old app: asks to switch, warns not to delete','새 해피뮤직' in await g.inner_text('#stT') and '지우지 마세요' in await g.inner_text('#msg'));await g.screenshot(path='/tmp/w/ag2.png')
    g=await new(NEW,{},'2.0');await g.click('#go');await g.wait_for_timeout(900);ok('nothing installed: installs 6.1',(await g.evaluate('__c'))[0].endswith(U))
    g=await new('/tmp/ag/assets/index.html',{N:'6.1'},'1.0');ok('old helper: offers helper 2.0 and never the old app',await g.is_visible('#selfCard') and await g.inner_text('#vNew')=='6.1');await g.click('#selfGo');await g.wait_for_timeout(300);await g.evaluate("document.getElementById('go').disabled=false;document.getElementById('go').click()");await g.wait_for_timeout(300);c=await g.evaluate('__c');ok('old helper downloads',any('UpdateAgent-2.0' in x for x in c) and any(U in x for x in c) and not any('5.35' in x for x in c),c)
    # 해피뮤직 쪽
    S="__ev=1";G='/home/claude/glass.html'
    g=await new(G,{O:'5.35',A1:'1.0'},'5.35');ok('old HappyMusic 5.35: no endless update popup',not await g.evaluate("document.getElementById('updSheet').classList.contains('on')"));ok('old HappyMusic: helper 1.0 still seen','1.0' in await g.evaluate("document.getElementById('agentSt').textContent"))
    g=await new(G,{N:'6.1',A1:'1.0'},'6.1',",pkg:()=>'com.happymusic.app',pushInfo:()=>'{}'");x=await g.evaluate("[document.getElementById('agentSt').textContent,document.getElementById('agentBtn').textContent]");ok('new HappyMusic: offers helper 2.0','받기' in x[1],x);await g.evaluate("document.getElementById('agentBtn').click()");c=await g.evaluate('__c');ok('downloads helper 2.0',any('UpdateAgent-2.0' in x for x in c),c)
    g=await new(G,{N:'6.1',A2:'2.0'},'6.1',",pkg:()=>'com.happymusic.app',pushInfo:()=>'{}'");await g.evaluate("document.getElementById('agentBtn').click()");c=await g.evaluate('__c');ok('opens helper 2.0','open:'+A2 in c,c);ok('6.1: no popup',not await g.evaluate("document.getElementById('updSheet').classList.contains('on')"))
    ok('no page errors',er==[],er);await b.close()
  print('fails',F)
asyncio.run(main())
