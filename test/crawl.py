import asyncio,json,sys,re
from playwright.async_api import async_playwright
B=json.load(open('/tmp/au/bridge.json'))
MODE=sys.argv[1];W=int(sys.argv[2]) if len(sys.argv)>2 else 390;H=int(sys.argv[3]) if len(sys.argv)>3 else 844;LANG=sys.argv[4] if len(sys.argv)>4 else 'ko-KR'
class E(dict):
    def setdefault(s,k,v):
        if k not in s:print('ERR',k,'\n   path',v[-3:],flush=True)
        return dict.setdefault(s,k,v)
songs=[dict(u=f'content://media/external/audio/media/{i}',t=f'노래 {i} 아주 긴 제목 테스트입니다 정말로 길어요',a='가수 이름',al='앨범',d=200000,da=1700000000+i,p=f'/storage/emulated/0/Music/s{i}.mp3') for i in range(1,30)]
spec=dict(scan=json.dumps(songs),appInfoJson='{}',updateStatus='none',platform='android',appVersion='6.1' if MODE=='app' else '5.35',fmList='[]',pushInfo='{"on":true,"tok":"","err":""}',pkgVersion='')
if MODE!='app':
    for k in('pkg','pushOn','pushOff','pushInfo','movePrep','moveGo'):B.pop(k,None)
else:spec['pkg']='com.happymusic.app'
fn=[]
for k,v in B.items():
    r=spec.get(k)
    if r is None:r={'Z':True,'V':None,'I':34 if k=='sdk' else 0,'J':0,'F':0,'D':0}.get(v,'')
    fn.append(f"{json.dumps(k)}:()=>({json.dumps(r)})")
init="window.Android={%s};"%','.join(fn) if MODE in('app','old') else ''
if MODE=='pc':init="window.Android=new Proxy({platform:()=>'win',appVersion:()=>'2.1',sdk:()=>0,scan:()=>'[]',saveWeb:()=>true,hasPerm:()=>true,hasAllFiles:()=>true},{get:(o,k)=>k in o?o[k]:undefined});"
init+="if(!sessionStorage.k){sessionStorage.k=1;localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';localStorage.tt2_mvLater='1'}window.alert=()=>{};window.confirm=()=>true;window.prompt=()=>'시험';window.print=()=>{};window.open=()=>null;window.__rej=[];addEventListener('unhandledrejection',e=>__rej.push(String(e.reason&&e.reason.stack||e.reason).slice(0,300)));"
VIS="""()=>{const o=[];let n=0;document.querySelectorAll('button,[role=button],a[href],input[type=checkbox],select,.lnk,[onclick]').forEach(e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);if(r.width<2||r.height<2||c.visibility==='hidden'||c.pointerEvents==='none'||e.disabled)return;for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);if(s.display==='none'||s.visibility==='hidden'||p.hidden||(p.classList.contains('sheet')&&!p.classList.contains('on')))return}
 const top=[...document.querySelectorAll('.sheet.on')].pop();if(top&&!top.contains(e))return;for(const i of ['tool','talk','cln','sup','web','game','rps','g2','en','star','hw','diary','sys','ytm']){const o=document.getElementById(i);if(!top&&o&&!o.hidden&&o.getBoundingClientRect().width>innerWidth*.8&&!o.contains(e))return}
 const x=Math.min(innerWidth-2,Math.max(1,r.left+r.width/2)),y=r.top+r.height/2;const k=(e.id?'#'+e.id:'')+'|'+[...e.attributes].filter(a=>a.name.startsWith('data-')&&!/i18n/.test(a.name)).map(a=>a.name+'='+a.value).join(',')+'|'+(e.textContent||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,30);e.dataset.zz=n;o.push([n++,k])});return o}"""
SIG="""()=>([...document.querySelectorAll('.sheet.on')].map(x=>x.id).pop()||'')+'/'+['web','game','rps','g2','en','star','talk','sup','cln','tool','hw','diary','sys','ytm'].filter(i=>{const e=document.getElementById(i);return e&&!e.hidden}).join()+'/'+(document.querySelector('.view.on,.view:not([hidden])')||{}).id"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);c=await b.new_context(viewport={'width':W,'height':H},locale=LANG,has_touch=W<900)
    h=open('/home/claude/glass.html',encoding='utf8').read();await c.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h) if r.request.url=='https://appassets.androidplatform.net/index.html' else (r.continue_() if r.request.url.startswith(('blob:','data:')) else r.abort()))
    errs=E();done=set();path=[]
    async def fresh():
        g=await c.new_page();await g.add_init_script(init);g.on('pageerror',lambda e:errs.setdefault(str(e)[:260]+' @'+(re.findall(r'index.html:\d+:\d+',e.stack or '') or ['?'])[0],list(path)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept('시험')))
        await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_function('window.__ready===true',timeout=40000);await g.wait_for_timeout(300);return g
    async def click(g,k):
        l=await g.evaluate(VIS);m=[x for x in l if x[1]==k]
        if not m:return False
        await g.evaluate("n=>{const e=document.querySelector('[data-zz=\"'+n+'\"]');e&&e.click()}",m[0][0]);await g.wait_for_timeout(130);return True
    BAD=re.compile(r'#(updGo|bkRestore|resetWeb)')
    n=0;q=[[]]
    seen=set();g=None
    while q and n<900:
        pre=q.pop(0);path[:]=pre
        if g:await g.close()
        g=await fresh();okp=True
        for k in pre:okp=okp and await click(g,k)
        if not okp:continue
        base=await g.evaluate(SIG);items=[k for _,k in await g.evaluate(VIS)]
        ov=await g.evaluate("[...document.querySelectorAll('.sheet.on *,#web:not([hidden]) *,#talk:not([hidden]) *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>innerWidth+3&&getComputedStyle(e).position!=='absolute'&&!e.closest('[style*=overflow],.chips,.seg')&&(()=>{for(let p=e.parentElement;p;p=p.parentElement)if(/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX))return false;return true})()}).slice(0,3).map(e=>e.tagName+'#'+e.id+'.'+e.className)")
        if ov:print('OVERFLOW',base,pre[-1:],ov,flush=True)
        for k in items:
            kk=re.sub(r'\d+','N',k)
            if (base,kk) in done or BAD.search(k):continue
            done.add((base,kk));path[:]=pre+[k];n+=1
            try:
                if not await click(g,k):
                    await g.close();g=await fresh()
                    for x in pre:await click(g,x)
                    if not await click(g,k):continue
                s=await g.evaluate(SIG)
            except Exception as e:
                print('EXC',path,str(e)[:160],flush=True);await g.close();g=await fresh()
                for x in pre:await click(g,x)
                continue
            if s!=base:
                if s not in seen and len(pre)<4:seen.add(s);q.append(pre+[k])
                r=await g.evaluate('window.__rej||[]')
                for x in r:errs.setdefault('REJ '+x[:200],list(path))
                await g.close();g=await fresh()
                for x in pre:await click(g,x)
        r=await g.evaluate('window.__rej||[]')
        for x in r:errs.setdefault('REJ '+x[:200],list(path))
        print('..',n,len(q),base,flush=True)
    print(MODE,W,LANG,'clicked',n,'screens',len(seen)+1,'errors',len(errs))
    for e,pth in errs.items():print('ERR',e,'\n   path',pth[-3:])
    await b.close()
asyncio.run(main())
