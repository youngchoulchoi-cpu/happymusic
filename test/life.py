"""생활 기능 6개 + 노래 퀴즈 + 날씨 맞춤 + 겹쳐 넘기기"""
import asyncio,json,base64
from playwright.async_api import async_playwright
F=0
def ok(n,c,x=''):
    global F;F+=0 if c else 1;print('PASS' if c else 'FAIL',n,x if not c else '',flush=True)
S=open('/home/claude/glass.html').read();P='https://appassets.androidplatform.net/index.html'
PX=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAYAAACNMs+9AAAAFUlEQVR42mNk+M9Qz0AEYBxVSF+FABJADveWkH6oAAAAAElFTkSuQmCC')
async def pg(b,nat=True):
    c=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',has_touch=True);g=await c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)))
    async def rt(r):
        if r.request.url==P:return await r.fulfill(body=S.replace('window.__lf={','window.__ev=s=>eval(s);window.__lf={',1),content_type='text/html; charset=utf-8')
        await r.abort()
    await c.route('**/*',rt)
    await g.add_init_script("localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';"+("window.R={};window.Android=new Proxy({platform:()=>'android',pkg:()=>'com.happymusic.app',appVersion:()=>window.NV||'7.4',sdk:()=>window.NS||34,openSettings:()=>{window.OS_=1},notifyOk:null,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,notifyPerm:()=>window.NP!==false,remSet:(k,v)=>{R[k]=JSON.parse(v)},share:x=>{window.SH=x}},{get:(o,k)=>k==='notifyOk'?(window.NV==='7.3'?undefined:()=>window.NO!==false):k in o?o[k]:undefined})" if nat else ''))
    await g.goto(P);await g.wait_for_timeout(2500);return g
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);g=await pg(b);W=g.wait_for_timeout;T=lambda:g.inner_text('#lfB');E=g.evaluate
    shot=lambda n:g.screenshot(path=f'/tmp/lf_{n}.png')
    async def op(k):await E("k=>{__ev('closeAll')();__lf.open(k)}",k);await W(450)
    L=lambda k,v=None:E("([k,v])=>{const b=[...document.querySelectorAll('#lfB [data-l=\"'+k+'\"]')].find(x=>v==null||x.dataset.v===String(v));b.click()}",[k,v])
    await E("__ev('fdBuild')()");ok('생활 폴더',await E("!!document.getElementById('fold_life')"));await E("fold_life.click()");await W(500);ok('생활 아이콘 6개',await E("fd_life.querySelectorAll('.ap').length")==6,await E("fd_life.querySelectorAll('.ap').length"));await shot('folder')
    await E("[...fd_life.querySelectorAll('.ap')][0].click()");await W(500);ok('아이콘으로 열림','장보기' in await g.inner_text('#lfT'))
    await g.fill('#shI','계란');await g.press('#shI','Enter');await g.fill('#shI','<b>우유');await g.press('#shI','Enter');ok('장보기 추가','계란' in await T() and '<b>우유' in await T());await L('ck');ok('체크',await g.locator('#lfB .li.dn').count()==1);await L('sh');ok('글자로 보내기','우유' in await E('SH') and '계란' not in await E('SH'));await shot('shop');await L('clr');ok('산 것 지움','계란' not in await T())
    await op('med');await g.fill('#mdN','비타민');await L('ta');ok('이름 안 지워짐',await g.input_value('#mdN')=='비타민');await g.click('#lfB form button:not([type])');r=await E('R.med');ok('알람 2개 (숫자 번호·매일·미래)',len(r)==2 and all(isinstance(x['i'],int) and x['r']=='d' and x['t']>0 for x in r) and len({x['i'] for x in r})==2 and await E("R.med.every(x=>x.t>Date.now())"),r);ok('2번 남음','2번 남았' in await T());await L('ck');ok('먹음 기록','1번 남았' in await T() and '에 먹었어요' in await T());await shot('med');await L('del');await W(150);await g.click('#aOk');await W(200);ok('지우면 알람도 꺼짐',await E('R.med.length')==0)
    await op('bill');await g.fill('#blT','50000');await L('pl');ok('3명',"16,600원" in await T() and '200원' in await T(),await T());await L('u',1000);ok('1000원 단위','16,000원' in await T() and '2,000원' in await T());await shot('bill');ok('글자',"한 사람 16,000원" in await E("__lf.MOD.bill.txt()"))
    await op('dday');D=await E("(()=>{const d=new Date();d.setDate(d.getDate()+10);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()")
    await g.fill('#ddN','기말고사');await g.fill('#ddD',D);await g.click('#lfB form button');ok('D-10','D-10' in await T());ok('생일은 매년',await E("(()=>{const d=new Date();d.setDate(d.getDate()+3);return __lf.MOD.dday.diff({d:'2010-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),y:1})})()")==3);ok('지난 날',await E("(()=>{const d=new Date();d.setDate(d.getDate()-5);return __lf.MOD.dday.diff({d:d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()})})()")==-5);await shot('dday');await E("__ev('closeAll')()");await W(400);ok('홈에 보임',await E("(()=>{const h=document.querySelector('.ddH');return h&&!h.hidden&&h.offsetHeight>30&&h.textContent.includes('D-10')})()"));await shot('home')
    await op('focus');await L('on');ok('시작',(await T()).find('집중하는 중')>=0 and await E('R.focus.length===1&&R.focus[0].i>0'));await W(1300);ok('줄어듦',await g.inner_text('#foT')<'25:00');await shot('focus');await L('pa');ok('멈춤',await E('R.focus.length')==0);await L('go');await E("__lf.MOD.focus.st.e=Date.now()-10;__lf.MOD.focus.chk()");ok('끝나면 쉬는 시간','쉬는 중' in await T() and '25분' in await T(),await T());await L('st')
    await op('park');await g.set_input_files('#pkP',{'name':'a.png','mimeType':'image/png','buffer':PX});await W(900);await g.fill('#pkF','지하 2층 B-14');await g.click('#lfB form button');await W(200);ok('주차 저장','지하 2층 B-14' in await T() and await g.locator('#lfB img').count()==1);ok('사진은 저장칸에 안 섞임',await E("!Object.keys(localStorage).some(k=>/data:image|jpeg/.test(localStorage[k])&&k.includes('park'))"));await shot('park');await op('bill');await op('park');await W(400);ok('다시 열어도 사진',await g.locator('#lfB img').count()==1);await L('del');await W(150);await g.click('#aOk');await W(400);ok('지움',await g.locator('#lfB img').count()==0)
    await op('park');await g.fill('#pkF','3층 A');await g.set_input_files('#pkP',{'name':'a.png','mimeType':'image/png','buffer':PX});await W(900);ok('사진 찍어도 적던 글 안 지워짐',await g.input_value('#pkF')=='3층 A');await g.click('#lfB form button');await W(200);await g.fill('#pkM','메모만');await g.click('#lfB form button');await W(200);ok('메모만 고쳐도 층이 남음','3층 A' in await T() and '메모만' in await T());await E("(()=>{const p=JSON.parse(localStorage.tt2_park);p.ph=1;localStorage.tt2_park=JSON.stringify(p);__lf.MOD.park.put('5층','')})()");await W(500);ok('새로 세우면 예전 사진은 지움',await g.locator('#lfB img').count()==0)
    ok('먼 해의 기념일',await E("__lf.MOD.dday.diff({d:(new Date().getFullYear()+2)+'-12-31',y:1})")>365)
    nt=lambda ver,sdk,perm,okv=None:E("([v,s,p,o])=>{Android.appVersion;window.NV=v;window.NS=s;window.NP=p;window.NO=o;__ev('ntC=null');return __ev('ntfOk()')}",[ver,sdk,perm,okv])
    ok('옛 앱: 허용이면 켜짐으로',await nt('7.3',34,False)==True);ok('옛 앱: 허용 안 했으면 꺼짐으로',await nt('7.3',34,True)==False);ok('안드로이드 12 이하는 그대로',await nt('7.3',31,True)==True and await nt('7.3',31,False)==False);ok('새 앱은 그대로',await nt('7.4',34,True,True)==True and await nt('7.4',34,False,False)==False)
    await E("localStorage.tt2_med=JSON.stringify([{i:'a',n:'비타민',h:['08:00']}])");await op('med');ok('꺼졌으면 단추','알림 켜기' in await T());await E("NO=true;window.dispatchEvent(new Event('focus'))");await W(200);ok('켜면 안내가 사라짐','알림' not in (await T()).split('절전')[0].replace('알림이 늦','') or '꺼져' not in await T(),await T());await E("localStorage.removeItem('tt2_med')");await nt('7.4',34,True,True)
    await op('quiz');await shot('quiz0');await L('sec',3);await L('go');await W(1500);ok('소리 남',await E("__lf.MOD.quiz.st.pl"));await W(3200);ok('3초 뒤 멈춤',not await E("__lf.MOD.quiz.st.pl"))
    n=await E("__lf.MOD.quiz.st.l.length");kinds=await E("__lf.MOD.quiz.st.l.map(c=>c.art)");ok('제목·가수 섞임',True in kinds and False in kinds,kinds)
    for i in range(n):
        v=await E("(()=>{const q=__lf.MOD.quiz.st,c=q.l[q.i];return c.op.indexOf(c.ans)})()");await L('ans',v)
        if i==0:await shot('quiz1');ok('정답','정답이에요' in await T())
        await L('nx');await W(150)
    ok('만점',f'{n*10}점' in await T(),await T());await E("__ev('closeAll')()")
    await op('mood');ok('아직 없음','아직 어울리는' in await T());await E("localStorage.tt2_wx=JSON.stringify({t:Date.now(),data:{current:{weather_code:61}}})");ok('비 → 잔잔',await E("__lf.MOD.mood.now().m[0]==='calm'&&__lf.MOD.mood.now().t.startsWith('비 오는')"));await g.select_option('#mdL select >> nth=0','calm');await op('mood');ok('어울리는 노래','1곡 틀기' in await T(),await T());await shot('mood');await L('play');await W(800);ok('틀어짐',await E("!__ev('audio').paused"))
    await E("__ev('closeAll')()");await E("document.querySelector('[data-fade=\"1\"]').click()");await E("fadeR.value=3;fadeR.dispatchEvent(new Event('input'))");ok('3초로 정함',await E("__fade.sec")==3 and '3초' in await g.evaluate("fadeSel.textContent"))
    await E("(()=>{const l=__ev('tracks');__ev('playFrom')(l,l[0].id)})()");await W(2500);a=await E("__ev('cur')");await E("__ev('audio').currentTime=__ev('audio').duration-7");ov=0;sw=0
    for i in range(60):
        x=await E("({c:__ev('cur'),p:!__ev('audio').paused,t:__fade.tail()?!__fade.tail().paused:false,v:__fade.gain()})")
        if x['c']!=a:
            sw=1
            if x['p'] and x['t']:ov+=1
        await W(150)
    ok('다음 곡으로 넘어감',sw);ok('두 곡이 겹침',ov>=6,ov);ok('겹친 뒤 소리 원래대로',abs(await E("__fade.gain()")-1)<.05 and not await E("!__fade.tail().paused"),await E("__fade.gain()"))
    ok('오류 없음',not g.er,g.er[:3]);h=await pg(b,False);await h.evaluate("__lf.open('med')");await h.wait_for_timeout(300);ok('PC·웹은 기록만 안내','안드로이드 앱에서만' in await h.inner_text('#lfB'));ok('오류 없음 2',not h.er,h.er[:2]);await b.close()
asyncio.run(main());print('fails',F)
