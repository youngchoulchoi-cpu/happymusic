"""해피 런처: 화면 크기마다 아이콘이 잘리거나 겹치지 않는지, 끌어 놓기 자리가 맞는지"""
import asyncio,sys
from playwright.async_api import async_playwright
P=sys.argv[1] if len(sys.argv)>1 else '/home/claude/hmkb/assets/launcher.html';F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:300])
CHK="""(w)=>{const W=document.getElementById(w).getBoundingClientRect(),o=[],b=[];for(const pg of document.querySelectorAll('#'+(w==='dPagesWrap'?'dPages':'pages')+' .page:first-child')){for(const e of pg.querySelectorAll('.it,.wg')){const q=e.classList.contains('wg')?[...e.children]:[e.querySelector('.ico'),e.querySelector('.lb')];for(const x of q){const r=x.getBoundingClientRect();if(!r.height)continue;if(r.bottom>W.bottom+1||r.top<W.top-1||r.right>W.right+1)o.push([x.className,Math.round(r.bottom-W.bottom)]);b.push([e,r])}}}
 let ov=0;for(let i=0;i<b.length;i++)for(let j=i+1;j<b.length;j++)if(b[i][0]!==b[j][0]){const p=b[i][1],q=b[j][1];if(p.left<q.right-1&&q.left<p.right-1&&p.top<q.bottom-1&&q.top<p.bottom-1)ov++}return{o,ov,n:b.length}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for n,w,h,d in(('사진 속 가상기기',1010,585,1.3),('폰 세로',360,780,3),('작은 폰',360,640,2),('폰 가로',780,360,3),('태블릿 가로',1280,800,2),('태블릿 세로',800,1280,2),('접는폰 안쪽',690,830,2.5)):
            for g in((4,5),(5,6)):
                c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=d);g1=await c.new_page();er=[];g1.on('pageerror',lambda e:er.append(str(e)))
                await g1.add_init_script("try{localStorage.setItem('hl_cfg',JSON.stringify({hc:%d,hr:%d,dc:5,dr:6}));localStorage.setItem('hl_hint','1')}catch(e){}"%g)
                await g1.route('**/*',lambda r:r.fulfill(body=open(P).read().replace("APPS=m}","for(let i=0;m.size<48;i++)m.set('x'+i+'/M',{k:'x'+i+'/M',p:'x'+i,c:'M',l:'테스트 앱 '+i,v:0});APPS=m}",1),content_type='text/html; charset=utf-8'))
                await g1.goto('https://x.test/');t=f'{n} {g[0]}x{g[1]}'
                r=await g1.evaluate(CHK,'pagesWrap');ok(t+' 홈',not r['o'] and not r['ov'] and r['n']>4,r)
                if g==(4,5):await g1.screenshot(path=f'/tmp/hl_{w}x{h}_h.png')
                # 모든 아이콘 가운데를 짚으면 저장된 자리와 같아야 함
                m=await g1.evaluate("()=>[...document.querySelectorAll('#pages .page:first-child .it')].map(e=>{const r=e.querySelector('.ico').getBoundingClientRect(),c=cellFrom(r.left+r.width/2,r.top+r.height/2),a=c&&itemAt(L.pages[0],c.x,c.y);return a&&(a.k===e.dataset.k||a.id===e.dataset.fid)})");ok(t+' 끌어 놓는 자리',len(m)>2 and all(m),m)
                await g1.evaluate("openDrawer()");await g1.wait_for_timeout(450);r=await g1.evaluate(CHK,'dPagesWrap');ok(t+' 앱 목록',not r['o'] and not r['ov'] and r['n']>9,r)
                if g==(4,5):await g1.screenshot(path=f'/tmp/hl_{w}x{h}_d.png')
                ok(t+' 앱 빠짐없이',await g1.evaluate("document.querySelectorAll('#dPages .it').length===APPS.size"))
                await g1.set_viewport_size({'width':h,'height':w});await g1.wait_for_timeout(200);r=await g1.evaluate(CHK,'dPagesWrap');ok(t+' 돌린 뒤',not r['o'] and not r['ov'],r);ok(t+' 오류 없음',not er,er);await c.close()
        await b.close()
asyncio.run(main());print('fails',F)
