# 대결에서 아이템: 관리자 무한, 회원은 가진 만큼. python3 pangbt91.py
import re
s=open(__file__.replace('pangbt91','pangadm85')).read()
net="""bt:(()=>{const v=()=>({id:1,code:'1234',seed:7,stage:3,status:B.d?'done':'play',a_nick:'t',b_nick:'op',a_score:B.s,b_score:500,a_done:!!B.d,b_done:!!B.d,start_at:new Date(B.t+2500).toISOString(),now:new Date().toISOString(),me:'a'}),B={s:0,t:Date.now()};return {quick:async()=>(B.t=Date.now(),B.d=0,v()),get:async()=>v(),push:async(i,x,d)=>(B.s=x,B.d=d,v()),leave:async()=>v()}})(),submit:"""
s=s.replace("submit:",net,1);a=s.index("            await j(\"showMap(100)\")") if "            await j(\"showMap(100)\")" in s else None
a=s.index('await j("showMap(100)")');b=s.index("        await b.close()")
s=s[:a]+'''await j("window.__r=0;btGo('quick')");await g.wait_for_timeout(4200)
            ok(role+' 대결 중',await j("!!(G&&G.battle&&BT.phase==='play')"));ok(role+' 아이템 3개 보임',await j("!$('#items').hidden&&document.querySelectorAll('#items button').length")==3);ok(role+' 표시',await j("document.querySelector('#items b').textContent")==('∞' if A else '2'))
            await g.screenshot(path=f'/tmp/pb_{role}.png');await f.evaluate("()=>__t('G.score=0')");n=0
            for i in range(3):
                for _ in range(40):
                    if not await j("G.busy"):break
                    await g.wait_for_timeout(150)
                await f.click('#items [data-it=hammer]');
                if await j("G.aim")=='hammer':n+=1;await j("aimAt(30+%d)"%i)
                await g.wait_for_timeout(300)
            ok(role+' 망치 쓴 횟수',n==(3 if A else 2),n);ok(role+' 남은 망치',await j("prog.items.hammer")==(2 if A else 0))
            for _ in range(40):
                if not await j("G.busy"):break
                await g.wait_for_timeout(150)
            await f.click('#items [data-it=cross]');await j("aimAt(20)");await g.wait_for_timeout(2500);ok(role+' 십자폭탄 점수',await j("G.score")>0);await f.click('#items [data-it=shuffle]');await g.wait_for_timeout(1500);ok(role+' 상점 안 뜸',await j("$('#modal').hidden"))
            await j("$('#items [data-it=hammer]').click()");await j("btTimeUp(false)");await g.wait_for_timeout(3500);ok(role+' 결과',await j("BT.phase")=='result' and not await j("G.aim"));await g.screenshot(path=f'/tmp/pr_{role}.png')
            await j("btLeave();BT=null;closeModal();startLevel(2)");await g.wait_for_timeout(600);ok(role+' 일반은 4개',await j("document.querySelectorAll('#items button').length")==4)
'''+s[b:]
exec(compile(s,'t','exec'))
