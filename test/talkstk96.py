# 해피톡 이모티콘: 고르기, 보내기, 보이기 (가짜 서버)
import asyncio,json,datetime
from playwright.async_api import async_playwright
F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:300],flush=True)
async def main():
    M=[];now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
    def add(s,b):M.append(dict(id=len(M)+1,room_id='r1',sender=s,body=b,file_path=None,file_name=None,file_size=None,file_type=None,deleted=False,created_at=now(),sys=False));return M[-1]
    add('t2','안녕하세요');add('t2','(해피콘) 콩이 안녕!');add('t2','🎉🎉');add('t2','(해피콘) 없는 이름');add('t2','😀 글자랑')
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for nm,vp,dk in(('폰',(390,844),0),('어두움',(360,640),1),('PC',(1200,780),0)):
            c=await b.new_context(locale='ko-KR',service_workers='block',viewport={'width':vp[0],'height':vp[1]},color_scheme='dark' if dk else 'light');g=await c.new_page();g.on('pageerror',lambda e:'pushOn' in str(e) or ok('오류',False,e))
            async def rt(r):
                u=r.request.url;m=r.request.method;h={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'}
                if 'appassets' in u:return await r.fulfill(body=open('/home/claude/glass.html',encoding='utf8').read(),content_type='text/html;charset=utf-8')
                if 'supabase.co' not in u:return await r.abort()
                if m=='OPTIONS':return await r.fulfill(status=204,headers=h)
                if 'token?grant' in u:x={'access_token':'eyJgood','refresh_token':'r','expires_in':3600,'user':{'id':'t1','email':'me@x.kr'}}
                elif 'hm_messages' in u and m=='POST':x=[add('t1',json.loads(r.request.post_data)['body'])]
                elif 'hm_messages' in u:x=[y for y in M if 'id=gt.' not in u or y['id']>int(u.split('id=gt.')[1].split('&')[0])];x=x[::-1] if 'id.desc' in u else x
                elif 'hm_me' in u:x={'id':'t1','nick':'나','role':'member','status':'active'}
                elif 'hm_people' in u:x=[{'id':'t1','nick':'나','role':'member','status':'active'},{'id':'t2','nick':'민지','role':'member','status':'active','friend':True}]
                elif 'hm_settings' in u:x=[{'members_can_invite':False,'max_file_mb':20}]
                elif 'hm_rooms' in u:x=[{'id':'r1','kind':'group','name':'우리 방','users':['t1','t2'],'last_id':M[-1]['id'],'last_body':M[-1]['body'],'last_sender':M[-1]['sender'],'last_at':M[-1]['created_at']}]
                elif 'hm_status' in u:x={'has_admin':True}
                else:x=None
                await r.fulfill(headers=h,body=json.dumps(x))
            await c.route('**/*',rt);await g.add_init_script("localStorage.tt2_updMan=JSON.stringify({talkUrl:'https://rcntvjtlmrircjcynuiv.supabase.co',talkKey:'sb_publishable_x'});localStorage.tt2_onboarded='true';"+("localStorage.tt2_theme='\"dark\"';" if dk else '')+"window.Android=new Proxy({pkg:()=>'com.happymusic.app',platform:()=>'android',appVersion:()=>'6.8',sdk:()=>34,scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,pushInfo:()=>'{}'},{get:(o,k)=>k in o?o[k]:undefined})")
            await g.goto('https://appassets.androidplatform.net/index.html');await g.wait_for_timeout(2300);await g.evaluate("window.__tk.openTalk('auth')");await g.wait_for_selector('#tkAE');await g.fill('#tkAE','me@x.kr');await g.fill('#tkAP','abcdef12');await g.click('#tkAuthGo')
            await g.wait_for_timeout(1500)
            if await g.locator('[data-a=pklater]').count():await g.click('[data-a=pklater]')
            await g.click('#tkMain .tkList .tkIt');await g.wait_for_selector('.tkMsgs .tkM')
            n0=await g.locator('.hkB').count();ok(nm+' 받은 이모티콘',n0>=1 and await g.locator('.emB').count()==1 and await g.locator('.bb:has-text("없는 이름")').count()==1 and await g.locator('.bb:has-text("글자랑")').count()==1,n0)
            await g.click('#tkStB');await g.wait_for_timeout(300);ok(nm+' 창 열림 12개',await g.locator('#tkStG [data-stk]').count()==12,await g.locator('#tkStG [data-stk]').count());await g.click('[data-stt=toast]');await g.wait_for_timeout(200);await g.screenshot(path=f'/tmp/st_{nm}.png')
            n1=len(M);await g.click('[data-stk="toast.love"]');await g.wait_for_timeout(900);await g.screenshot(path=f'/tmp/sq_{nm}.png');ok(nm+' 물어봄',(await g.inner_text('.tkStQ h3'))=='정말 이 이모티콘을 보낼까요?' and [x.strip() for x in await g.locator('.tkStQ button').all_inner_texts()]==['보내기','취소'] and len(M)==n1)
            await g.click('.tkStQ [data-q="0"]');await g.wait_for_timeout(200);ok(nm+' 취소',len(M)==n1 and await g.locator('.tkStQ').count()==0);await g.click('[data-stk="toast.love"]');await g.evaluate("window.onAndroidBack()");ok(nm+' 뒤로 = 취소',len(M)==n1 and await g.locator('.tkStQ').count()==0 and await g.is_visible('#tkSt'))
            await g.click('[data-stk="toast.love"]');await g.click('.tkStQ [data-q="1"]');await g.wait_for_timeout(700);ok(nm+' 한 번만',len(M)==n1+1);ok(nm+' 보냄',M[-1]['body']=='(해피콘) 빵이 사랑해' and await g.locator('.tkM.mine .hkB').count()>=1,M[-1]);bx=await g.locator('.tkM.mine .hkB svg').last.bounding_box();ok(nm+' 크게 보임',bx['width']>120 and bx['height']>120,bx);ok(nm+' 창 그대로',await g.is_visible('#tkSt'))
            await g.fill('#tkIn','안녕',force=True) if 0 else None
            await g.click('[data-stt=rec]');ok(nm+' 최근',await g.locator('#tkStG [data-stk="toast.love"]').count()==1);await g.screenshot(path=f'/tmp/sv_{nm}.png');await g.click('[data-stt=emo]');await g.click('[data-ste="🎉"]');await g.click('[data-ste="❤️"]');ok(nm+' 이모지 넣기',await g.input_value('#tkIn')=='🎉❤️')
            await g.click('#tkSend');await g.wait_for_timeout(600);ok(nm+' 이모지 크게',M[-1]['body']=='🎉❤️' and await g.locator('.emB').count()>=2);await g.screenshot(path=f'/tmp/su_{nm}.png')
            await g.click('.tkM.mine .hkB');ok(nm+' 누르면 복사 없음',await g.locator('.tkAct').count()==1 and await g.locator('[data-act=copy]').count()==0);await g.click('[data-act=x]')
            await g.evaluate("window.onAndroidBack()");ok(nm+' 뒤로: 창만 닫힘',await g.is_hidden('#tkSt') and await g.is_visible('#tkBar'));await c.close();del M[5:]
        await b.close()
    print('fails',F)
asyncio.run(main())
