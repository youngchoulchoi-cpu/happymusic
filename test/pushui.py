# 해피톡 2 화면 시험: 두 사람이 진짜 Postgres 위에서 친구 추가 → 단톡방 → 나가기까지
import asyncio,json,re,subprocess
exec(open('/home/claude/test/talksql.py').read().split("q(';'.join(")[0])
U_=U
import urllib.parse as U
def A(u,s):return q(f"set role authenticated;set t.uid='{U_[u]}';{s}")
from playwright.async_api import async_playwright
TB={'hm_people','hm_rooms','hm_blocked','hm_admin_people'};JS={'hm_me','hm_join','hm_status','hm_friend_add','hm_storage_used'}
def lit(v):return 'null' if v is None else ('true' if v is True else 'false' if v is False else str(v) if isinstance(v,(int,float)) else "array["+','.join(lit(x) for x in v)+"]::uuid[]" if isinstance(v,list) else "'"+str(v).replace("'","''")+"'")
def handle(u,m,path,qs,body):
    if path.startswith('/rest/v1/rpc/'):
        f=path.split('/')[-1];a=','.join(f'{k}=>{lit(v)}' for k,v in (json.loads(body) if body else {}).items());x=A(u,(f"select coalesce(json_agg(z),'[]') from {f}({a}) z" if f in TB else f"select to_json({f}({a}))" ))
        return (400,json.dumps({'message':x[4:]})) if x.startswith('ERR') else (200,x or 'null')
    t=path.split('/')[-1]
    if m=='POST':
        b=json.loads(body);x=A(u,f"with i as (insert into {t}({','.join(b)}) values({','.join(lit(v) for v in b.values())}) returning *) select json_agg(i) from i");return (403,json.dumps({'message':x[4:],'code':'42501'})) if x.startswith('ERR') else (201,x)
    w=[];o='';
    for k,v in U.parse_qsl(qs):
        if k=='order':c,d=v.split('.');o+=f' order by {c} {d}'
        elif k=='limit':o+=f' limit {int(v)}'
        elif k!='select':
            op,z=v.split('.',1);w.append(f"{k} {dict(eq='=',lt='<',gt='>').get(op,op)} "+("'"+z+"'" if op in('eq','lt','gt') else z.replace('.',' ')) if op!='not' else f'{k} is not null')
    x=A(u,f"select coalesce(json_agg(z),'[]') from (select * from {t}{' where '+' and '.join(w) if w else ''}{o}) z");return (400,json.dumps({'message':x})) if x.startswith('ERR') else (200,x)
async def main():
  q('truncate auth.users cascade; truncate hm_rooms cascade; truncate hm_invites cascade; truncate hm_tries;')
  for v in U_.values():q(f"insert into auth.users values('{v}')")
  A('ad',"select hm_join('관리자')");code=A('ad','select hm_create_invite(100,7)')
  for n in('bo','ci','da'):A(n,f"select hm_join('{dict(bo='보라',ci='철수',da='다인')[n]}','{code}')")
  q(f"delete from hm_friends");
  async with async_playwright() as p:
    b=await p.chromium.launch();er=[];net={'off':False}
    async def user(n,w=390,h=844,extra=''):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR')
        async def rt(r):
            u=U.urlparse(r.request.url)
            if u.hostname!='talk.test':return await (r.continue_() if u.scheme=='file' or u.scheme=='blob' else r.abort())
            if net['off']:return await r.abort()
            st,x=await asyncio.to_thread(handle,n,r.request.method,u.path,u.query,r.request.post_data) if '/auth/' not in u.path else (200,'{}')
            await r.fulfill(status=st,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'},body=x)
        await c.route('**/*',rt);g=await c.new_page();g.on('pageerror',lambda e:er.append(n+': '+str(e)))
        await g.add_init_script(f"""window.__X={{}};{extra};window.Android=new Proxy({{appVersion:()=>'5.35',sdk:()=>34,saveWeb:()=>true,platform:()=>'android',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,isNight:()=>false,share:x=>window.__sh=x,...window.__X}},{{get:(o,k)=>k in o?o[k]:undefined}});
          localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';localStorage.tt2_tkCfg=JSON.stringify({{url:'https://talk.test',key:'sb_publishable_testtesttest'}});localStorage.tt2_tkSes=JSON.stringify({{access_token:'{n}',refresh_token:'r',expires_at:9999999999,email:'{n}@x',uid:'{U_[n]}'}})""")
        await g.goto('file:///home/claude/glass.html');await g.wait_for_function('window.__ready===true');await g.evaluate("__tk.openTalk('chats')");await g.wait_for_selector('#tkMain .tkIt');return g

    NEW="""window.__c=[];const P=JSON.parse(sessionStorage.P||'{"on":false,"tok":"","err":""}'),S=()=>sessionStorage.P=JSON.stringify(P);window.__P=P;
      window.__X={pkg:()=>'com.happymusic.app',appVersion:()=>'6.0',pkgVersion:p=>'',pushInfo:()=>JSON.stringify(P),pushOn:u=>{__c.push('on:'+u);P.on=true;if(MODE==='ok')P.tok='tok-new-'+'z'.repeat(30);else P.err='NO';S();setTimeout(()=>onPushTok(),50)},pushOff:()=>{__c.push('off');P.on=false;P.tok='';S()},talkSvc:j=>{__c.push('svc:'+JSON.parse(j).on);return true}}"""
    q("delete from hm_push;delete from hm_priv.conf where k='ready'")
    B=await user('bo',extra="var MODE='ok';"+NEW);await B.wait_for_timeout(1500);c=await B.evaluate('__c')
    ok('server not ready: phone keeps the old waiting mode',q('select count(*) from hm_push')=='0' and 'svc:true' in c,c)
    q("insert into hm_priv.conf values('ready','1')");await B.evaluate('__c.length=0;1');await B.reload();await B.wait_for_function('window.__ready===true');await B.evaluate("__tk.openTalk('chats')");await B.wait_for_timeout(2500);c=await B.evaluate('__c')
    ok('server ready: phone registers by itself, waiting mode off',q(f"select user_id from hm_push where token like 'tok-new-%'")==U_['bo'] and c[-1]=='svc:false',c)
    await B.click('#tkMeB');await B.wait_for_timeout(600);x=await B.inner_text('#tkMain');ok('my page: push note, no waiting switch',await B.locator('#tkPBg').count()==0 and '푸시로 바로' in x,x[-500:]);await B.screenshot(path='/tmp/w/p_me.png')
    await B.click('#tkPNtf');await B.wait_for_timeout(900);c=await B.evaluate('__c');ok('notifications off -> removed from the server',q('select count(*) from hm_push')=='0' and c[-1]=='off',c)
    await B.click('#tkPNtf');await B.wait_for_timeout(1200);ok('notifications on -> registered again',q('select count(*) from hm_push')=='1')
    await B.evaluate("window.confirm=()=>true;1");x=await B.evaluate("[...document.querySelectorAll('#tkMain button,#tkMe button')].map(b=>b.id+'|'+b.dataset.a+'|'+b.textContent)");print(x)
    await B.evaluate("__tk.tkLogout&&__tk.tkLogout()");await B.wait_for_timeout(900);print('logout',q('select count(*) from hm_push'),await B.evaluate('[__c.slice(-3),localStorage.tt2_tkPushReg]'))
    q('delete from hm_push');C=await user('ci',extra="var MODE='bad';"+NEW);await C.wait_for_timeout(1500);c=await C.evaluate('__c');ok('phone without Google push -> old waiting mode',q('select count(*) from hm_push')=='0' and 'svc:true' in c,c)
    # 예전 앱에서 이사
    OLD="""localStorage.tt2_updMan=JSON.stringify({app6:'6.0',app6Url:'https://raw.githubusercontent.com/youngchoulchoi-cpu/happymusic/main/apk/HappyMusic-v6.0.apk'});window.__c=[];window.__inst=1;window.__z=0;
      window.__X={pkgVersion:p=>p==='com.happymusic.app'?(window.__inst?'6.0':''):'5.35',talkSvc:j=>{__c.push('svc:'+JSON.parse(j).on);return true},fmZip:(a,z)=>{__c.push(a);__z=5e6;return true},fmRm:()=>{__z=0;return true},fmList:p=>p.includes('Download')?JSON.stringify(__z?[{n:'HappyMusic-move.zip',s:__z}]:[]):JSON.stringify(['app_webview','shared_prefs','files','cache'].map(n=>({n}))),openApp:p=>{__c.push('open:'+p);return true},appInfo:p=>__c.push('info:'+p)}"""
    D=await user('bo',extra=OLD);await D.evaluate("document.getElementById('tkX')&&0;history.length");await D.evaluate("document.getElementById('talk').hidden=true;document.getElementById('mvCard').scrollIntoView();1");await D.wait_for_timeout(1500)
    ok('old app shows the move card',await D.is_visible('#mvCard'));await D.screenshot(path='/tmp/w/m_card.png');await D.evaluate("document.getElementById('mvCard').click()");await D.wait_for_timeout(600);await D.screenshot(path='/tmp/w/m_1.png')
    await D.click('#mvP');await D.wait_for_timeout(800);await D.screenshot(path='/tmp/w/m_2.png');await D.wait_for_timeout(7000);await D.screenshot(path='/tmp/w/m_3.png');c=await D.evaluate('__c');ok('packs only the 4 data folders',any('app_webview' in x and 'cache"' not in x for x in c) and c[-1]=='svc:false',c)
    await D.evaluate("__tk.openTalk('chats')");ok('talk is closed in the old app after packing',await D.is_hidden('#talk'))
    await D.click('#mvO');await D.click('#mvX');c=await D.evaluate('__c');ok('open new / delete old buttons',c[-2:]==['open:com.happymusic.app','info:com.turntable.player'],c)
    await D.click('#mvU');await D.wait_for_timeout(500);await D.evaluate("__tk.openTalk('chats')");await D.wait_for_timeout(500);ok('undo brings talk back and removes the file',await D.is_visible('#talk') and await D.evaluate('__z')==0)
    ok('no page errors',er==[],er);await b.close()
  print('fails',F)
asyncio.run(main())
