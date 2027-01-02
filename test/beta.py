"""정식 앱 설정의 [베타 앱 설치하기] 와 베타 앱 안에서의 업데이트 목록"""
import asyncio
from playwright.async_api import async_playwright
F=0
def ok(n,c,x=''):
    global F;F+=0 if c else 1;print('OK ' if c else 'FAIL',n,x if not c else '')
S=open('/home/claude/glass.html').read();P='https://appassets.androidplatform.net/index.html'
R='https://raw.githubusercontent.com/youngchoulchoi-cpu/happymusic/main/'
import json,re
V=re.search(r"const WEB_VERSION='([^']+)'",S)[1]
M={'version':V,'web':'web/x.html','native':'7.2','app6':'7.2','app6Url':R+'apk/HappyMusic-v7.2.apk','apkUrl':R+'apk/HappyMusic-v7.2.apk','notes':{'ko':'a','en':'a'},'beta':'8.1','betaUrl':R+'apk/HappyMusic-Beta-v8.1.apk','betaSha':'AB'}
async def pg(b,pkg,app,bver,man=M,can=True):
    c=await b.new_context(viewport={'width':390,'height':840});g=await c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)))
    async def rt(r):
        u=r.request.url
        if u==P:return await r.fulfill(body=S,content_type='text/html; charset=utf-8')
        if 'update.json' in u:return await r.fulfill(body=json.dumps(man),headers={'access-control-allow-origin':'*'})
        await r.abort()
    await c.route('**/*',rt)
    await g.add_init_script("localStorage.tt2_onboarded='true';localStorage.tt2_updAuto='false';window.CL=[];window.BV='"+bver+"';window.ST='none';window.Android=new Proxy({saveWeb:h=>true,bootOk(){},platform:()=>'android',pkg:()=>'"+pkg+"',appVersion:()=>'"+app+"',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,canInstall:()=>"+('true' if can else 'false')+",requestInstallPermission(){CL.push('perm')},downloadUpdate:u=>{CL.push(u);return 5},updateStatus:()=>ST,installUpdate:()=>{CL.push('inst');return true},pkgVersion:p=>p==='com.happymusic.beta'?BV:'',openApp:p=>{CL.push('open '+p);return true},openExternal:u=>CL.push('ext '+u)},{get:(o,k)=>k in o?o[k]:undefined})")
    await g.goto(P);await g.wait_for_timeout(2500);await g.evaluate("updUI()");return g
T=lambda g,i:g.evaluate("i=>document.getElementById(i).textContent",i)
async def man(g):
    await g.evaluate("updCheckBtn.click()");await g.wait_for_timeout(1200);return json.loads(await g.evaluate("localStorage.tt2_updMan"))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    g=await pg(b,'com.happymusic.app','7.2','');ok('정식 앱에 베타 칸 보임',await g.evaluate("!betaBox.hidden&&!updBox.hidden"));ok('단추 글자',await T(g,'betaBtn')=='베타 앱 설치하기',await T(g,'betaBtn'))
    await g.evaluate("betaBtn.click()");await g.wait_for_timeout(500);ok('베타 파일을 받음',(await g.evaluate("CL"))==[M['betaUrl']],await g.evaluate("CL"))
    await g.evaluate("ST='2,50,100'");await g.wait_for_timeout(800);ok('진행률',' 50%' in await T(g,'betaM'),await T(g,'betaM'));await g.evaluate("ST='8,100,100'");await g.wait_for_timeout(800);ok('설치 창',(await g.evaluate("CL"))[-1]=='inst' and '설치' in await T(g,'betaM'))
    await g.evaluate("BV='8.0';document.dispatchEvent(new Event('visibilitychange'))");ok('깔리면 열기로 바뀜',await T(g,'betaBtn')=='베타 앱 열기',await T(g,'betaBtn'));await g.evaluate("betaBtn.click()");ok('베타 열기',(await g.evaluate("CL"))[-1]=='open com.happymusic.beta');ok('정식 앱 업데이트는 그대로',(await man(g))['app6']=='7.2');ok('오류 없음',not g.er,g.er[:2])
    g=await pg(b,'com.happymusic.app','7.2','',can=False);await g.evaluate("betaBtn.click()");await g.wait_for_timeout(200);ok('설치 허용부터 물어봄',(await g.evaluate("CL"))==['perm'])
    g=await pg(b,'com.happymusic.app','7.2','',man={k:v for k,v in M.items() if k[:4]!='beta'});await g.evaluate("betaBtn.click()");await g.wait_for_timeout(500);ok('베타 주소가 없으면 안내만',not await g.evaluate("CL.length") and await T(g,'betaM')!='' and not await g.evaluate("betaBtn.disabled"))
    g=await pg(b,'com.happymusic.beta','8.0','');ok('베타 앱 안내',await T(g,'betaBtn')=='정식 앱 열기' and 'BETA' in await T(g,'updVer'),await T(g,'updVer'));m=await man(g);ok('베타는 베타 파일로 업데이트',m['app6']=='8.1' and m['app6Url']==M['betaUrl'],m);ok('옛 앱 옮기기 안 뜸',await g.evaluate("document.getElementById('mvBtn').hidden&&document.getElementById('agentBox').hidden"))
    await g.evaluate("betaBtn.click()");ok('정식 앱 열기',(await g.evaluate("CL"))[-1]=='open com.happymusic.app');await g.evaluate("window.__tk&&__tk.tkDeepLink('happymusicbeta://google?x=1')");ok('베타 오류 없음',not g.er,g.er[:2])
    g=await pg(b,'com.turntable.player','5.35','');ok('옛 앱에도 오류 없음',not g.er,g.er[:2])
    await b.close()
asyncio.run(main());print('fails',F)
