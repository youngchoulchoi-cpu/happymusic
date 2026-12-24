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
    async def user(n,w=390,h=844):
        c=await b.new_context(viewport={'width':w,'height':h},locale='ko-KR')
        async def rt(r):
            u=U.urlparse(r.request.url)
            if u.hostname!='talk.test':return await (r.continue_() if u.scheme=='file' or u.scheme=='blob' else r.abort())
            if net['off']:return await r.abort()
            st,x=await asyncio.to_thread(handle,n,r.request.method,u.path,u.query,r.request.post_data) if '/auth/' not in u.path else (200,'{}')
            await r.fulfill(status=st,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'},body=x)
        await c.route('**/*',rt);g=await c.new_page();g.on('pageerror',lambda e:er.append(n+': '+str(e)))
        await g.add_init_script(f"""window.Android=new Proxy({{appVersion:()=>'5.35',sdk:()=>34,saveWeb:()=>true,platform:()=>'android',scan:()=>'[]',hasPerm:()=>true,hasAllFiles:()=>true,isNight:()=>false,share:x=>window.__sh=x}},{{get:(o,k)=>k in o?o[k]:undefined}});
          localStorage.tt2_onboarded='1';localStorage.tt2_updAuto='false';localStorage.tt2_tkCfg=JSON.stringify({{url:'https://talk.test',key:'sb_publishable_testtesttest'}});localStorage.tt2_tkSes=JSON.stringify({{access_token:'{n}',refresh_token:'r',expires_at:9999999999,email:'{n}@x',uid:'{U_[n]}'}})""")
        await g.goto('file:///home/claude/glass.html');await g.wait_for_function('window.__ready===true');await g.evaluate("__tk.openTalk('chats')");await g.wait_for_selector('#tkMain .tkIt');return g
    M=lambda g:g.inner_text('#tkMain')
    async def W(g,x,n,ms=9000):
        try:await g.wait_for_function("x=>document.getElementById('tkMain').innerText.includes(x)",arg=x,timeout=ms);ok(n,True)
        except Exception:ok(n,False,await M(g))
    B=await user('bo');C=await user('ci');t=await M(B)
    ok('chat list: my chat on top, no all-chat, no strangers','나와의 채팅' in t and '전체 채팅' not in t and '철수' not in t,t);await B.screenshot(path='/tmp/w/t_list.png')
    await B.click('[data-room]');await B.wait_for_timeout(500);await B.fill('#tkIn','장보기 목록');await B.click('#tkSend');await W(B,'장보기 목록','note to myself saved');ok('my chat has no menu button',await B.is_hidden('#tkMo'));await B.click('#tkX')
    # 친구 추가
    await C.click('[data-tv=members]');await C.wait_for_function("/[A-Z0-9]{4} [A-Z0-9]{4}/i.test(document.getElementById('tkMC').textContent)");cc=(await C.inner_text('#tkMC')).replace(' ','');await C.screenshot(path='/tmp/w/t_friend.png')
    await C.click('[data-a=codesh]');ok('share sends the code',cc in await C.evaluate('window.__sh'))
    await B.click('[data-tv=members]');await B.wait_for_selector('#tkFC');await B.fill('#tkFC','ZZZZZZZZ');await B.click('#tkFAddF [type=submit]');await W(B,'맞는 사람이 없어요','wrong code message')
    await B.fill('#tkFC',cc.lower());await B.wait_for_timeout(11000);ok('typing is not wiped by the refresh',await B.input_value('#tkFC')==cc.lower());await B.click('#tkFAddF [type=submit]');await W(B,'친구 1명','friend added');ok('friend is listed','철수' in await M(B));await W(C,'보라','the other side sees me too',14000)
    # 1:1
    await B.click('.tkFr [data-dm]');await B.wait_for_timeout(600);await B.fill('#tkIn','안녕 철수');await B.click('#tkSend');await C.click('[data-tv=chats]');await W(C,'안녕 철수','1:1 message arrives',14000)
    # 단톡방: 다인도 친구로
    q(f"select hm_link('{U_['bo']}','{U_['da']}')")
    await B.click('#tkX');await B.click('#tkRef');await B.wait_for_timeout(500);await B.click('[data-a=newg]');await B.click('#tkNewGF [type=submit]');await W(B,'한 명 이상','must pick someone')
    await B.fill('#tkGN','주말 모임');await B.click('.tkPk:has-text("철수")');await B.screenshot(path='/tmp/w/t_new.png');await B.click('#tkNewGF [type=submit]');await W(B,'보라님이 철수님을 초대했어요','group made, notice shown')
    ok('header: name + 2 people',await B.inner_text('#tkTitle')=='주말 모임' and '2명' in await B.inner_text('#tkSubT'),await B.inner_text('#tkSubT'))
    await W(C,'주말 모임','group appears for the invited friend',14000);await C.click('.tkIt:has-text("주말 모임")');await C.wait_for_timeout(500);await C.fill('#tkIn','토요일 어때?');await C.click('#tkSend');await W(B,'토요일 어때?','group message arrives');ok('sender name shown in the group','철수' in await M(B))
    await B.click('#tkMo');await B.click('[data-a=ginv]');t=await M(B);ok('invite list leaves out people already in','다인' in t and '철수' not in t,t);await B.click('.tkPk');await B.click('#tkGInvF [type=submit]');await W(B,'다인님을 초대했어요','invited later');await B.wait_for_timeout(400);await B.screenshot(path='/tmp/w/t_room.png')
    D=await user('da');await D.click('.tkIt:has-text("주말 모임")');await W(D,'다인님을 초대했어요','newcomer opens the group');ok('newcomer sees nothing from before','토요일' not in await M(D))
    await D.click('#tkMo');await D.wait_for_selector('.tkMem');t=await M(D);ok('info: stranger marked, no kick/rename for guests','친구 아님' in t and '내보내기' not in t and not await D.query_selector('#tkRenF'),t)
    await B.click('#tkMo');await B.wait_for_selector('#tkRenF');await B.screenshot(path='/tmp/w/t_info.png');await B.fill('#tkRN','토요 모임');await B.click('#tkRenF [type=submit]');await B.wait_for_function("document.getElementById('tkRN').placeholder==='토요 모임'");ok('host renames',True)
    k=B.locator('.tkMem:has-text("다인") [data-kick]');await k.click();await k.click();await B.wait_for_function("!document.getElementById('tkMain').innerText.includes('다인')");await D.click('#tkX');
    try:await D.wait_for_selector('[data-tv=chats].on',timeout=15000);await D.wait_for_function("!document.getElementById('tkMain').innerText.includes('모임')",timeout=12000);ok('removed person is taken out of the room',True)
    except Exception:ok('removed person is taken out of the room',False,await M(D))
    await B.click('#tkX');await B.wait_for_timeout(500);ok('back: info -> room',await B.is_visible('#tkBar'))
    await C.click('#tkMo');l=C.locator('[data-a=leave]');await l.click();await l.click();await C.wait_for_selector('[data-tv=chats].on');ok('leave the group','모임' not in await M(C));await W(B,'철수님이 나갔어요','others see who left')
    # 차단
    await B.click('#tkX');await B.click('[data-tv=members]');await B.locator('.tkFr:has-text("철수") [data-fmo]').click();z=B.locator('.tkAct [data-act=blk]');await z.click();await z.click();await B.wait_for_function("!document.querySelector('.tkList:last-of-type')||!document.getElementById('tkMain').innerText.includes('철수')");ok('blocked friend disappears',True)
    await C.click('[data-tv=chats]');await C.click('.tkIt:has-text("보라")');await C.wait_for_timeout(400);await C.fill('#tkIn','차단됨?');await C.click('#tkSend');await C.wait_for_selector('.bb.fail');ok('blocked person cannot send',True)
    await B.click('[data-a=blocked]');await W(B,'철수','blocked list');await B.click('[data-unblk]');await W(B,'차단한 사람이 없어요','unblock')
    # 관리자 · 오프라인
    Z=await user('ad');await Z.click('[data-tv=members]');await Z.wait_for_timeout(500);ok('admin friends list: nobody added = nobody shown','친구 0명' in await M(Z));await Z.click('[data-tv=admin]');await W(Z,'보라','admin tab still manages members');await Z.click('[data-tv=chats]');await Z.wait_for_timeout(300);ok('admin: no other chats','모임' not in await M(Z))
    net['off']=True;await B.click('#tkX');await B.click('[data-tv=chats]');await B.click('.tkIt:has-text("나와의 채팅")');await W(B,'장보기 목록','offline: my notes still readable')
    ok('no page errors',not er,er);await b.close()
asyncio.run(main());print('fails',F)
