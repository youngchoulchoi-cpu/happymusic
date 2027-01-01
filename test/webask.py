OK=[]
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
                elif 'web_talk_see' in u:OK.append('see');x={'ok':True,'web':'happy01','num':42}
                elif 'web_talk_ok' in u:OK.append(json.loads(r.request.post_data)['p_code']);x={'ok':True}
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
            await g.evaluate("window.__tk.closeTalk();window.__bk=0;window.AV={toBack(){__bk++;return true}};window.__tk.tkDeepLink('happymusic://weblogin?c='+'ab'.repeat(24))");await g.wait_for_timeout(1200);print(OK,await g.evaluate("[JSON.stringify(__tk.TK.webReq||null),JSON.stringify(__tk.TK.me||null),document.getElementById('talk').hidden,document.getElementById('tMsg').textContent]"))
            T=await g.inner_text('.tkStQ',timeout=3000);ok(nm+' 확인 창','happy01' in T and '42' in T,T);await g.screenshot(path=f'/tmp/wk_{nm}.png');ok(nm+' 누르기 전엔 승인 안 됨',OK==['see'],OK)
            await g.click('.tkStQ [data-q="1"]');await g.wait_for_timeout(700);ok(nm+' 승인하고 닫힘',OK==['see','ab'*24] and await g.is_hidden('#talk') and await g.evaluate('__bk')==1,OK);OK.clear()
            await g.evaluate("window.__tk.tkDeepLink('happymusic://weblogin?c='+'cd'.repeat(24))");await g.wait_for_timeout(900);await g.click('.tkStQ [data-q="0"]');await g.wait_for_timeout(300);ok(nm+' 취소하면 승인 안 됨',OK==['see'],OK);OK.clear()
            await c.close();del M[5:]
        await b.close()
    print('fails',F)
asyncio.run(main())
