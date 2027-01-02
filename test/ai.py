"""해피 AI: 하단바 · 명령 알아듣기 · 서버 답/오류 · 화면 크기별 모습"""
import asyncio,json
from playwright.async_api import async_playwright
F=0
def ok(n,c,x=''):
    global F;F+=0 if c else 1;print('OK ' if c else 'FAIL',n,x if not c else '')
S=open('/home/claude/glass.html').read();P='https://appassets.androidplatform.net/index.html'
CMD=[('노래 틀어줘',1),('30분 뒤에 꺼줘',1),('1시간 반 뒤에 노래 꺼줘',1),('타이머 취소해줘',1),('다음 곡',1),('다음 곡 틀어줘',1),('이전 곡',1),('노래 멈춰줘',1),('지금 나오는 노래 뭐야?',1),('섞어서 틀어줘',1),('이 노래 반복해줘',1),('다크 모드 켜줘',1),('밝은 모드로 바꿔줘',1),('몇 시야',1),('오늘 무슨 요일이야',1),('봄날 틀어줘',1),('아이유 노래 틀어줘',1),('여름 오후 틀어줘',1),('lumen 노래 틀어줘',1),('뭐 할 수 있어?',1),
 ('비 오는 날 노래 추천',0),('비 오는 날 듣기 좋은 노래 추천해줘',0),('다음 주에 뭐 하지?',0),('반복문이 뭐야?',0),('무지개는 왜 생겨?',0),('시계는 누가 만들었어?',0),('수박은 과일이야 채소야?',0),('영어로 사과가 뭐야?',0),('10분 동안 할 운동 알려줘',0),('검은 구멍이 뭐야',0),('안녕',0)]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for w,h in((390,844),(344,760),(800,1100)):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR',has_touch=True);g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));st={'r':{'t':'빗소리랑 **잘** 어울리는 재즈예요.','left':40}};got=[]
        async def rt(r):
            u=r.request.url
            if u==P:return await r.fulfill(body=S,content_type='text/html; charset=utf-8')
            if 'happy-ai' in u:
                if r.request.method=='POST':got.append(r.request.post_data_json)
                return await r.fulfill(status=200 if 't' in st['r'] else 429,body=json.dumps(st['r']),headers={'access-control-allow-origin':'*','access-control-allow-headers':'*'})
            await r.abort()
        await c.route('**/*',rt)
        await g.add_init_script("localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';window.Android=new Proxy({platform:()=>'android',pkg:()=>'com.happymusic.app',appVersion:()=>'7.2',scan:()=>JSON.stringify([{id:1,title:'봄날',artist:'방탄소년단',album:'a',duration:200000,uri:'x:1',path:'/Music/a.mp3'},{id:2,title:'밤편지',artist:'아이유',album:'b',duration:200000,uri:'x:2',path:'/Music/b.mp3'}]),hasPerm:()=>true,hasAllFiles:()=>true,parrotListen:()=>{window.__L=1},parrotSay:x=>{(window.SAY=window.SAY||[]).push(x)}},{get:(o,k)=>k in o?o[k]:undefined})")
        await g.goto(P);await g.wait_for_timeout(2500)
        bx=await g.evaluate("['dHome','mini','dAi','dSearch','mTitle'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return[Math.round(r.left),Math.round(r.right),Math.round(r.width)]})")
        ok(f'{w} 순서 홈·플레이어·AI·검색, 안 겹침',bx[0][1]<=bx[1][0] and bx[1][1]<=bx[2][0] and bx[2][1]<=bx[3][0] and bx[3][1]<=w,bx);ok(f'{w} 제목 자리',bx[4][2]>=60,bx);print(w,'플레이어',bx[1][2],'제목',bx[4][2])
        await g.screenshot(path=f'/tmp/ai_{w}_home.png');await g.evaluate("dAi.click()");await g.wait_for_timeout(600);ok(f'{w} 창 열림',await g.evaluate("aiSheet.classList.contains('on')&&aiGo.getBoundingClientRect().bottom<=innerHeight&&document.documentElement.scrollWidth<=innerWidth"))
        if w==390:
            print('곡',await g.evaluate("document.querySelectorAll('[data-play]').length"))
            for q,want in CMD:
                a=await g.evaluate("q=>__ai.local(q)",q);ok(('명령 ' if want else 'AI로 ')+q,bool(a)==bool(want),a);print('   ',q,'→',(a or 'AI').split('\n')[0])
            await g.fill('#aiIn','비 오는 날 노래 추천');await g.press('#aiIn','Enter');await g.wait_for_timeout(500);ok('AI 답 표시',await g.evaluate("[...document.querySelectorAll('.aiM.a')].pop().textContent")=='빗소리랑 잘 어울리는 재즈예요.');ok('보낸 내용엔 질문만',set(got[0])=={'id','m'} and got[0]['m']==[{'r':'u','t':'비 오는 날 노래 추천'}],got)
            await g.evaluate("__ai.send('왜?')");await g.wait_for_timeout(400);ok('앞 대화 이어짐',len(got[1]['m'])==3);st['r']={'err':'day'};await g.evaluate("__ai.send('또?')");await g.wait_for_timeout(400);ok('횟수 안내',"횟수" in await g.evaluate("aiLog.lastChild.textContent"))
            n=await g.evaluate("document.querySelectorAll('.aiSay').length");ok('AI 답마다 듣기',n==2,n)
            await g.evaluate("document.querySelector('.aiSay').click()");ok('읽기 시작',await g.evaluate("SAY[0]==='빗소리랑 잘 어울리는 재즈예요.'&&document.querySelector('.aiSay').textContent==='멈추기'"),await g.evaluate("SAY"));await g.evaluate("document.querySelector('.aiSay').click()");ok('다시 누르면 멈춤',await g.evaluate("SAY[1]===''&&document.querySelector('.aiSay').textContent==='듣기'"))
            for q,w2 in (('운동할 때 들을 노래 모아줘','운동할 때'),('비 오는 날 듣기 좋은 노래로 플레이리스트 만들어줘','비 오는 날'),('신나는 노래 골라줘','신나는'),('잠잘 때 플레이리스트 만들어줘','잠잘 때'),('플레이리스트 만들어줘',''),('플레이리스트 열어줘',None),('비 오는 날 노래 추천',None),('노래 틀어줘',None)):
                a=await g.evaluate("q=>__ai.plAsk(q)",q);ok('모으기 '+q,a==w2,a)
            got.clear();await g.evaluate("void __ai.send('운동할 때 들을 노래 모아줘')");await g.wait_for_timeout(300);ok('먼저 동의를 물음',await g.evaluate("!aDlg.hidden") and not got);await g.screenshot(path='/tmp/ai_ask.png');await g.evaluate("aNo.click()");await g.wait_for_timeout(200);ok('거절하면 안 보냄',not got and '보내지 않았' in await g.evaluate("aiLog.lastChild.textContent"))
            st['r']={'n':[2,1,99],'left':30,'t':None};await g.evaluate("void __ai.send('운동할 때 들을 노래 모아줘')");await g.wait_for_timeout(200);await g.evaluate("aOk.click()");await g.wait_for_timeout(600)
            ok('제목·가수만 보냄',len(got)==1 and set(got[0])=={'id','pl'} and set(got[0]['pl'])=={'q','l'},got);P0=await g.evaluate("JSON.parse(localStorage.tt2_pls)");ok('목록 만들어짐',P0[0]['name']=='✨ 운동할 때' and len(P0[0]['ids'])==2,P0);await g.screenshot(path='/tmp/ai_pl.png')
            await g.evaluate("[...document.querySelectorAll('.aiT button')].filter(b=>b.textContent==='목록 보기').pop().click()");await g.wait_for_timeout(700);ok('목록 보기',await g.evaluate("listSheet.classList.contains('on')&&lTitle.textContent==='✨ 운동할 때'"));await g.evaluate("onAndroidBack();dAi.click()");await g.wait_for_timeout(400)
            await g.evaluate("aiMic.click();__parrotStt('몇 시야','')");await g.wait_for_timeout(200);ok('말로 하기','지금은' in await g.evaluate("aiLog.lastChild.textContent"));await g.evaluate("__ai.send('설정 열어줘')");await g.wait_for_timeout(700);ok('설정 열기',await g.evaluate("settings.classList.contains('on')&&!aiSheet.classList.contains('on')"));await g.evaluate("onAndroidBack();dAi.click()");await g.wait_for_timeout(500);ok('뒤로 가기로 닫힘',await g.evaluate("onAndroidBack()&&!aiSheet.classList.contains('on')"));await g.evaluate("dAi.click()");await g.evaluate("aiNew.click()");await g.wait_for_timeout(600);await g.screenshot(path='/tmp/ai_390_chat.png')
        ok(f'{w} 오류 없음',not er,er[:2]);await c.close()
    await b.close()
asyncio.run(main());print('fails',F)
