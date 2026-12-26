import subprocess,asyncio,http.server,threading,json,os,sys
from playwright.async_api import async_playwright
KEY=os.environ['K'];F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:300],flush=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory='/home/claude/site',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/'
CF="window.turnstile={render:function(q,o){var f=document.createElement('iframe');f.src='https://challenges.cloudflare.com/x';f.width=300;f.height=65;document.querySelector(q).appendChild(f);window.__o=o;setTimeout(function(){MODE},500);return 'w1'},remove:function(){}}"
SES={'ok':True,'uid':'11111111-2222','name':'시험','token':'t','key':KEY,'exp':4102444800}
async def RDY(g,t=20):
    for _ in range(t*5):
        try:
            if await g.evaluate('()=>window.__ready===true'):return
        except Exception as e:
            if 'context' not in str(e) and 'navigat' not in str(e):raise
        await asyncio.sleep(.2)
    raise Exception('app did not open '+str(await g.evaluate("()=>document.body.innerText.slice(0,200)")))
async def ALT(g):
    await g.click('altcha-widget input[type=checkbox]');t=0
    while not await g.evaluate("()=>document.querySelector('altcha-widget input[name=altcha]')?.value||''"):
        await asyncio.sleep(.1);t+=1
        assert t<200,'altcha not solved'
    return t/10
async def CAP(g):
    await g.wait_for_selector('#capS:not([hidden])',timeout=9000);await g.wait_for_timeout(300);await g.evaluate("()=>{window.__t0=performance.now()}");await g.locator('cap-widget').click()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    async def new(st):
        c=await b.new_context(viewport={'width':390,'height':760},locale='ko-KR',color_scheme='dark',service_workers='block');st['calls']=[]
        async def r_(r):
            u=r.request.url;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'}
            if 'turnstile/v0/api.js' in u:
                if st.get('nojs'):return await r.abort()
                return await r.fulfill(content_type='text/javascript',body=CF.replace('MODE',st.get('mode',"o.callback('tok')")))
            if 'challenges.cloudflare.com/x' in u:return await r.fulfill(content_type='text/html',body='<body style="font:14px sans-serif">확인 창</body>')
            if 'web-human' in u:
                if r.request.method=='OPTIONS':return await r.fulfill(status=204,headers=h)
                if st.get('off'):return await r.abort()
                t=json.loads(r.request.post_data)['t'];st['calls'].append(('human',t));return await r.fulfill(headers=h,body=json.dumps(st['ans'] if t else st.get('ans0',{'ok':False,'err':'none'})))
            if 'web-altcha' in u:
                N=lambda *a:subprocess.run(['node','/tmp/alt/cli.mjs',*a],capture_output=True,text=True).stdout.strip()
                if r.request.method=='OPTIONS':return await r.fulfill(status=204,headers=h)
                if r.request.method=='GET':
                    if st.get('altdown'):return await r.abort()
                    return await r.fulfill(headers=h,body=N('new'))
                d=json.loads(r.request.post_data);good=N('check',d['payload'])=='1' and not st.pop('altbad',False);st['calls'].append(('alt',d['pass'],good));return await r.fulfill(headers=h,body=json.dumps({'ok':True,'pass':d['pass']} if good else {'ok':False,'err':'bad'}))
            if 'web-cap/' in u:
                h['access-control-allow-headers']='content-type, x-hm-ses'
                N=lambda *a:subprocess.run(['node','/tmp/cap/core/cli.mjs',*a],capture_output=True,text=True).stdout.strip()
                if r.request.method=='OPTIONS':return await r.fulfill(status=204,headers=h)
                if u.endswith('/challenge'):return await r.fulfill(headers=h,body=N('new'))
                v=json.loads(N('check',r.request.post_data));st['calls'].append(('cap',r.request.headers.get('x-hm-ses'),v['success'],v.get('reason')))
                if st.pop('capbad',False):v={'success':False}
                if v['success']:st['capped']=True
                return await r.fulfill(status=200 if v['success'] else 403,headers=h,body=json.dumps(v))
            if '/rpc/' in u:
                if r.request.method=='OPTIONS':return await r.fulfill(status=204,headers=h)
                if st.get('off'):return await r.abort()
                d=json.loads(r.request.post_data);st['calls'].append((u.split('/')[-1],d.get('p_pass')));q=st.get('need')
                if q:st['need']=False;return await r.fulfill(headers=h,body='{"ok":false,"err":"human"}')
                z=dict(SES)
                if not st.get('capped'):z.pop('key');z['need']='cap'
                if u.endswith('signup'):z['recovery']='AAAAA-BBBBB-CCCCC-DDDDD'
                return await r.fulfill(headers=h,body=json.dumps(z))
            if '127.0.0.1' in u or u.startswith('blob:'):return await r.continue_()
            await r.abort()
        await c.route('**/*',r_);g=await c.new_page();g.E=[];g.on('pageerror',lambda e:g.E.append(str(e)[:150]));g.on('console',lambda m:g.E.append(m.text[:150]) if 'Security Policy' in m.text else None);return c,g
    vis=lambda g,i:g.is_visible('#'+i)
    async def login(g):
        await g.fill('#id','siheom');await g.fill('#pw','abcd12345');await g.check('#keep');await ALT(g);await g.click('#go')
    st={'ans':{'ok':True,'pass':'P1'}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#hum:not([hidden])');await g.wait_for_selector('#ts iframe');await g.wait_for_timeout(150);await g.screenshot(path='/tmp/w/h1.png')
    ok('check screen first, login hidden',not await vis(g,'m'));await g.wait_for_selector('#m:not([hidden])');await login(g);await CAP(g);await g.screenshot(path='/tmp/w/c2.png');await RDY(g)
    ok('login sends the pass and app opens',('webacc_login','P1') in st['calls'],st['calls']);ok('no errors, no policy blocks',not g.E,g.E)
    st['calls'].clear();await g.reload();await g.wait_for_selector('#hum:not([hidden])');ok('checked again on every visit',True);await RDY(g);ok('logged-in visit: check then app',[x[0] for x in st['calls']][:2]==['human','webacc_check'],st['calls'])
    st['off']=True;st['nojs']=True;await g.reload();await RDY(g,30);ok('no internet: logged-in device still opens',True);await c.close()
    st={'ans':{'ok':False,'err':'bot'}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#humR:not([hidden])');ok('bot is refused, login stays hidden',not await vis(g,'m'));await g.screenshot(path='/tmp/w/h2.png');st['ans']={'ok':True,'pass':'P2'};await g.click('#humR');await g.wait_for_selector('#m:not([hidden])');ok('retry works',True)
    st['need']=True;await login(g);await g.wait_for_selector('#hum:not([hidden])');await g.wait_for_selector('#m:not([hidden])');ok('expired pass: asks again',True,'');await ALT(g);await g.click('#go');await CAP(g);await g.screenshot(path='/tmp/w/c2.png');await RDY(g);ok('then logs in',True);await c.close()
    st={'nojs':True,'ans':{}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#humR:not([hidden])',timeout=20000);ok('check window blocked: message + retry','광고' in await g.inner_text('#humS'));st['ans0']={'ok':True,'off':True};await g.click('#humR');await g.wait_for_selector('#m:not([hidden])',timeout=20000);ok('switch off: opens without check',True);await c.close()
    st={'mode':"o['error-callback']('110200')",'ans':{}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#humR:not([hidden])');ok('error shows its number','110200' in await g.inner_text('#humS'));await c.close()
    st={'ans':{'ok':True,'pass':'P9'}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await g.wait_for_timeout(500);await g.screenshot(path='/tmp/w/a1.png')
    await g.fill('#id','siheom');await g.fill('#pw','abcd12345');await g.click('#go');ok('login refused until checked','사람이에요' in await g.inner_text('#msg') and not [x for x in st['calls'] if x[0]=='webacc_login'],st['calls'])
    st['altbad']=True;t=await ALT(g);await g.wait_for_timeout(700);print('   solve seconds',t);await g.screenshot(path='/tmp/w/a2.png');await g.click('#go');await g.wait_for_timeout(1500);ok('wrong answer refused, asks again','다시' in await g.inner_text('#msg') and not [x for x in st['calls'] if x[0]=='webacc_login'],await g.inner_text('#msg'))
    await g.click('#tUp');await g.fill('#pw2','abcd12345');await g.click('#go');ok('sign-up also needs it','사람이에요' in await g.inner_text('#msg'));await ALT(g);await g.screenshot(path='/tmp/w/a3.png');await g.click('#go');await g.wait_for_selector('#rec:not([hidden])');await g.check('#recOk');await g.click('#recGo');await CAP(g);await g.screenshot(path='/tmp/w/c2.png');await RDY(g);ok('sign-up goes through with pass',('webacc_signup','P9') in st['calls'] and [x[0] for x in st['calls']][-5:]==['alt','webacc_signup','cap','webacc_check'][-5:] or [x[0] for x in st['calls']][-4:]==['alt','webacc_signup','cap','webacc_check'],st['calls']);ok('no errors, no blocks',not g.E,g.E);await c.close()
    st={'ans':{'ok':True,'pass':'P9'}};c,g=await new(st);await g.set_viewport_size({'width':320,'height':640});await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await g.wait_for_timeout(300);ok('fits 320px',await g.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'));await g.screenshot(path='/tmp/w/a4.png');await c.close()
    st={'ans':{'ok':True,'pass':'P9'}};c,g=await new(st);await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await login(g);await g.wait_for_selector('#capS:not([hidden])');await g.wait_for_timeout(500);await g.screenshot(path='/tmp/w/c1.png');ok('after login: Cap step, app closed',not await g.evaluate('()=>!!window.__ready') and not await vis(g,'m'))
    await g.reload();await g.wait_for_selector('#capS:not([hidden])',timeout=15000);ok('reload cannot skip Cap',True)
    st['capbad']=True;await CAP(g);await g.wait_for_timeout(4000);ok('refused answer: asks again',await vis(g,'capS') and '다시' in await g.inner_text('#capP'),await g.inner_text('#capP'));await g.screenshot(path='/tmp/w/c3.png')
    import time;t=time.time();await g.locator('cap-widget').click();await RDY(g,40);ok('then opens',True);print('   cap seconds',round(time.time()-t,1));ok('server really checked the answer',[x for x in st['calls'] if x[0]=='cap'][-1][1:3]==('t',True),st['calls']);ok('no errors, no blocks (Cap)',not g.E,g.E)
    await g.reload();await RDY(g);ok('next visit: no Cap again',True);await c.close()
    st={'ans':{'ok':True,'pass':'P9'}};c,g=await new(st);await g.set_viewport_size({'width':320,'height':600});await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await login(g);await g.wait_for_selector('#capS:not([hidden])');await g.wait_for_timeout(400);ok('Cap fits 320px',await g.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'));await g.screenshot(path='/tmp/w/c4.png');await g.click('#capX');await g.wait_for_selector('#m:not([hidden])',timeout=15000);ok('can switch account',True);await c.close()
    await b.close()
  from PIL import Image
  o=Image.new('RGB',(1590,760));[o.paste(Image.open(f'/tmp/w/c{i}.png').convert('RGB'),((i-1)*400,0)) for i in(1,2,3,4)];o.save('/tmp/w/m.png')
asyncio.run(main());print('fails',F)
