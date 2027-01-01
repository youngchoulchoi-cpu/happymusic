"""들어올 때 검사 → 업데이트 순서 (가짜 서버)"""
import asyncio,json
from playwright.async_api import async_playwright
H=open('/home/claude/glass.html').read();import re
V=re.search(r"const WEB_VERSION='([^']+)'",H)[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();bad=0
        for nm,found,act in(('통과',[],None),('건너뛰기',1,'skip'),('검사 중 건너뛰기',0,'early'),('멈춤',0,'hang'),('끔',0,'off'),('화면 변조 복구',0,'fix'),('가짜 업데이트 거부',0,'fake')):
            c=await b.new_context(viewport={'width':390,'height':840});g=await c.new_page();man=[];errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
            F=[{'id':'com.e','file':False,'label':'국민은행 보안','pkg':'com.e','lv':2,'name':'','why':['fake'],'adm':False}] if found else []
            await g.add_init_script("localStorage.tt2_onboarded='true';"+("localStorage.tt2_avStart='false';" if act=='off' else '')+"window.__saved=0;window._q=0;window.AV={state:()=>JSON.stringify({found:"+json.dumps(F)+",trust:[]}),quick(){_q++;"+("" if act in('early','hang') else "setTimeout(()=>{__av('av:p:1:2:x');setTimeout(()=>__av('av:done'),200)},300)")+"},tamper:()=>'',webSha:()=>sessionStorage.saved?'':'"+('ABC' if act=='fix' else '')+"',cancel(){},remove(){},trust(){}};window.Android=new Proxy({platform:()=>'android',pkg:()=>'com.happymusic.app',appVersion:()=>'6.9',sdk:()=>34,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,saveWeb:h=>{sessionStorage.saved='1';return true}},{get:(o,k)=>k in o?o[k]:undefined})")
            async def rt(r):
                u=r.request.url
                if 'x.test' in u:return await r.fulfill(body=H,content_type='text/html; charset=utf-8')
                if 'update.json' in u:man.append(1);ver=V if act=='fix' else '9.9.9';import hashlib;good=hashlib.sha256((H if act=='fix' else H.replace("WEB_VERSION='"+V+"'","WEB_VERSION='9.9.9'")).encode()).hexdigest().upper();return await r.fulfill(body=json.dumps({'webSha':'0'*64 if act=='fake' else good,'version':ver,'native':'6.9','app6':'6.9','web':'web/'+ver+'.html','notes':{'ko':'새'}}),headers={'access-control-allow-origin':'*'})
                if act=='fix' and V+'.html' in u:return await r.fulfill(body=H,headers={'access-control-allow-origin':'*'})
                if '9.9.9.html' in u:return await r.fulfill(body=H.replace("WEB_VERSION='"+V+"'","WEB_VERSION='9.9.9'"),headers={'access-control-allow-origin':'*'})
                await r.abort()
            await c.route('**/*',rt);await g.goto('https://x.test/');r=[]
            await g.wait_for_timeout(250);r.append(len(man)==0 or act=='off')
            if act=='skip':await g.wait_for_selector('.avBad [data-g=skip]');await g.wait_for_timeout(1500);await g.screenshot(path='/tmp/av_gate.png');r.append(len(man)==0);await g.click('[data-g=skip]')
            if act=='early':await g.click('[data-g=skip]')
            if act=='hang':await g.wait_for_timeout(14000);r.append(len(man)==0)
            await g.wait_for_timeout(3000);r+=[len(man)>0,(await g.evaluate("sessionStorage.saved")=='1')==(act!='fake'),(await g.evaluate("_q")==0) or act=='fake'];await g.wait_for_timeout(1500)
            r.append(not await g.evaluate("document.documentElement.classList.contains('chk')"));ok=all(r) and not errs;bad+=not ok;print('PASS' if ok else 'FAIL',nm,r,errs[:2])
        await b.close();print('fails',bad)
asyncio.run(main())
