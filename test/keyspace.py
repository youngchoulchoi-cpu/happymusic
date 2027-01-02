"""글 쓰는 중 스페이스로 노래가 켜지지 않는지 (웹 폰·PC)"""
import asyncio
src=open('/home/claude/happymusic/test/webfull100.py').read();exec(src.split("VIS=")[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for nm,w in(('폰',390),('PC',1280)):
        c=await b.new_context(viewport={'width':w,'height':800},locale='ko-KR',service_workers='block',is_mobile=w<500,has_touch=w<500);g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
        await g.add_init_script("if(parent===window){localStorage.setItem('w.12345678.tt2_onboarded','true');window.__n=0;const P=HTMLMediaElement.prototype,o=P.play;P.play=function(){if(this.id||document.contains(this)||1)__n++;return o.apply(this,arguments)};window.__HMW={uid:'12345678-aaaa',name:'t',token:'x',err:{net:''},rpc:async f=>({ok:false}),clear(){},hash:'',pk:{}}}")
        await g.goto(U+'app.html');await g.wait_for_timeout(2500);n=lambda:g.evaluate("__n")
        await g.keyboard.press('Space');await g.wait_for_timeout(400);a=await n();print(nm,'홈에서 스페이스 → 재생 호출',a)
        await g.evaluate("document.getElementById('talkCard').click()");await g.wait_for_timeout(500);await g.evaluate("document.querySelector('#tkBar').hidden=false;document.querySelector('#tkIn').focus()");await g.keyboard.type('hi there s r');await g.wait_for_timeout(300)
        ok(nm+' 메시지 칸에 띄어쓰기가 들어감',await g.input_value('#tkIn')=='hi there s r',await g.input_value('#tkIn'));ok(nm+' 노래 안 켜짐',await n()==a,await n())
        if w<500:
            await g.evaluate("document.activeElement.blur();window.__L=[...Array(60)].map((_,i)=>'<p>글 '+i+'</p>').join('')");cd=await c.new_cdp_session(g)
            async def sw(d):
                for k,y in[('touchStart',450)]+[('touchMove',450+d*q) for q in range(1,9)]+[('touchEnd',None)]:await cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if y is None else [{'x':200,'y':y}]});await g.wait_for_timeout(16)
                await g.wait_for_timeout(500)
            Y=lambda:g.evaluate("[scrollY,document.querySelector('#tkMain').scrollTop]");await sw(-40);await sw(40);ok('폰 내용이 짧을 때 뒤가 안 움직임',(await Y())[0]==0,await Y())
            await g.evaluate("document.querySelector('#tkMain').innerHTML=__L");await sw(-40);y=await Y();ok('폰 해피톡은 스크롤되고 뒤는 그대로',y[0]==0 and y[1]>100,y);await g.evaluate("document.querySelector('#tkMain').scrollTop=1e6");await sw(-40);ok('폰 끝까지 내려도 뒤는 그대로',(await Y())[0]==0,await Y())
        await g.evaluate("document.activeElement.blur()");await g.keyboard.press('Space');await g.wait_for_timeout(200);ok(nm+' 해피톡이 열려 있으면 단축키 안 됨',await n()==a)
        await g.evaluate("document.querySelector('#tkX').click()");await g.wait_for_timeout(300)
        if w<500:await sw(-40);ok('폰 닫으면 홈은 다시 스크롤됨',(await Y())[0]>50,await Y())
        await g.evaluate("()=>{for(const h of ['<textarea id=zz></textarea>','<div id=zy contenteditable=true></div>'])document.body.insertAdjacentHTML('beforeend',h)}")
        for i in('#zz','#zy'):
            await g.evaluate("i=>document.querySelector(i).focus()",i);await g.keyboard.type('a b')
        await g.wait_for_timeout(200);ok(nm+' 다른 글쓰기 칸도',await n()==a and await g.input_value('#zz')=='a b',await n());ok(nm+' 오류 없음',not er,er[:2]);await c.close()
    await b.close()
asyncio.run(main());print('fails',F)
