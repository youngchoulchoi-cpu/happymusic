# (먼저 games-src/block/dev.sh 로 시험용 파일을 만들고 BLK_DEV=dev.html 로 실행)
# 해피 블록 월드 시험: 혼자(점프 타워를 끝까지 깰 수 있는지, 코인, 술래, 블록), 같이(가짜 서버로 둘이서)
import asyncio,json,os,re,sys,time,uuid
import websockets
from playwright.async_api import async_playwright
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','games','block.html'),encoding='utf8').read()
F=0
def ok(n,c,x=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(x)[:400],flush=True)
class S:
    def __init__(s):s.rooms={};s.mem={};s.friends={('A','C'),('C','A')};s.req=set();s.inv={};s.msgs=[];s.ws={};s.nows=False
    def inbox(s,u):return{'reqs':[{'id':a,'nick':N[a]}for a,b in s.req if b==u],'inv':[{'id':a,'nick':N[a],'room':r,'world':s.rooms[r]['world'],'at':1}for(a,b),r in s.inv.items()if b==u and r in s.rooms]}
    def view(s,r,u):
        R=s.rooms[r];m=[k for k,v in s.mem.items()if v['room']==r]
        return{'ok':True,**R,'now':int(time.time()*1000),'relay':any(s.mem[k]['relay']for k in m),'members':[{'id':k,'nick':N[k],'look':s.mem[k]['look'],'friend':(u,k)in s.friends,'mute':False}for k in m],**s.inbox(u)}
    def rpc(s,u,f,a):
        if f=='blk_home':return{'ok':True,'code':'ABCD2345','friends':[{'id':b,'nick':N[b],'room':s.mem.get(b,{}).get('room'),'world':s.rooms[s.mem[b]['room']]['world']if b in s.mem else None,'n':1}for a2,b in s.friends if a2==u],'rooms':{},**s.inbox(u)}
        if f=='blk_enter':
            s.mem.pop(u,None);m=a['p_mode'];r=None
            if m=='code':r=next((k for k,v in s.rooms.items()if v['code']==a['p_code']),None)
            elif m=='room':r=a['p_room']if a['p_room']in s.rooms else None
            elif m=='pub':r=next((k for k,v in s.rooms.items()if v['pub']and v['world']==a['p_world']),None)
            if not r:
                if m in('code','room'):return{'ok':False,'err':'no_room'}
                r=str(uuid.uuid4());s.rooms[r]={'id':r,'code':'%04d'%(1000+len(s.rooms)),'world':a['p_world'],'pub':m=='pub','host':u,'owner':u}
            s.mem[u]={'room':r,'look':a['p_look'],'relay':False};return s.view(r,u)
        if f=='blk_beat':
            if s.mem.get(u,{}).get('room')!=a['p_room']:return{'ok':False,'err':'out'}
            s.mem[u]['relay']=a['p_relay'];s.mem[u]['look']=a['p_look']or s.mem[u]['look'];R=s.rooms[a['p_room']]
            if R['host']not in s.mem:R['host']=u
            return s.view(a['p_room'],u)
        if f=='blk_world':s.rooms[a['p_room']]['world']=a['p_world'];return s.view(a['p_room'],u)
        if f=='blk_leave':s.mem.pop(u,None);return None
        if f=='blk_req':
            if(a['p_user'],u)in s.req:s.friends|={(u,a['p_user']),(a['p_user'],u)};return{'ok':True,'st':'friend'}
            s.req.add((u,a['p_user']));return{'ok':True,'st':'sent'}
        if f=='blk_ans':
            s.req.discard((a['p_user'],u))
            if a['p_yes']:s.friends|={(u,a['p_user']),(a['p_user'],u)}
            return{'ok':True}
        if f=='blk_invite':s.inv[(u,a['p_user'])]=s.mem[u]['room'];return{'ok':True}
        if f=='blk_relay':
            n=len(s.msgs);[s.msgs.append((a['p_room'],u,m))for m in a['p_msgs']];q=a['p_since']
            return{'ok':True,'since':len(s.msgs),'msgs':[]if q<0 else[{**m,'id':w}for r,w,m in s.msgs[q:]if r==a['p_room']and w!=u]}
        if f=='hm_friend_add':return{'id':'C','nick':N['C']}
N={'A':'윤우','B':'민지','C':'서준'};SV=S()
async def wsh(w):
    tp=None
    try:
        async for t in w:
            m=json.loads(t)
            if m['event']=='phx_join':
                if SV.nows:await w.send(json.dumps({'topic':m['topic'],'event':'phx_reply','ref':m['ref'],'payload':{'status':'error','response':{'reason':'Unauthorized'}}}));continue
                tp=m['topic'];SV.ws.setdefault(tp,set()).add(w);await w.send(json.dumps({'topic':tp,'event':'phx_reply','ref':m['ref'],'payload':{'status':'ok'}}))
            elif m['event']=='broadcast':
                for o in list(SV.ws.get(tp,())):
                    if o is not w:await o.send(json.dumps({'topic':tp,'event':'broadcast','ref':None,'payload':m['payload']}))
    except Exception:pass
    finally:
        if tp:SV.ws[tp].discard(w)
AUTO="""()=>{const b=W.bl.filter(b=>b.t!=='k'&&b.sx>=1.2&&b.sy<1.01&&b.sz>1),TT=Date.now;let vt=1e6;Date.now=()=>vt;let i=0,stuck=0,die=0,cp=0,nx=0,nz=0;const R=[];G.cp=0;spawn();me.x=0;me.z=0;
 for(let f=0;f<60*60*12&&i<b.length-1;f++){vt+=1000/60;animWorld();if(me.on&&me.on.t==='m'){me.x+=me.on.dx;me.y+=me.on.dy}const c=b[i],n=b[i+1],lk=W.bl.find(q=>q.t==='k'&&Math.abs(q.y-n.y-n.sy)<.1&&Math.hypot(q.x-n.x,q.z-n.z)<4),dx=n.x-(lk?Math.sign(lk.x-n.x)*1.35:0)+nx-me.x,dz=n.z+nz-me.z,d=Math.hypot(dx,dz)||1;let mx=dx/d,mz=dz/d,j=false;
  if(me.gnd){const lava=W.bl.find(q=>q.t==='k'&&Math.abs(q.y-c.y-c.sy)<.1&&Math.hypot(q.x-c.x,q.z-c.z)<4);const px=me.x+mx*.35,pz=me.z+mz*.35,off=Math.abs(px-c.x)>c.sx/2+.2||Math.abs(pz-c.z)>c.sz/2+.2;const lv=lava&&Math.abs(me.x+mx*.75-lava.x)<lava.sx/2+HW&&Math.abs(me.z+mz*.75-lava.z)<lava.sz/2+HW;if(n.t==='v'){const q=(vt+n.ph)%4200;if(off&&q>1700){mx=mz=0}}if(off&&!(n.t==='v'&&mx===0))j=true;if(lv)j=true}else if(d<.5){mx=mz=0}
  const e=step(me,mx,mz,j,1/60);if(e.cp&&e.cp.n>G.cp){G.cp=e.cp.n;me.floor=e.cp.y+e.cp.sy;cp=e.cp.n}if(e.bounce&&b[i+1].t==='b'){i++;stuck=0}if(me.on){const k=b.indexOf(me.on);if(k>i){i=k;stuck=0}}
  if(e.die){die++;stuck++;const k=b.findIndex(q=>q.n===G.cp);R.push(i+':'+b[i+1].t);if(stuck>200)return{fail:i,t:b[i+1].t,cp,R:R.slice(-3),die};i=Math.max(0,k);spawn();const q=Math.min(1.1,stuck*.1);nx=(Math.random()-.5)*2*q;nz=(Math.random()-.5)*2*q}}
 Date.now=TT;return{i,n:b.length,cp,die}}"""
async def main():
    srv=await websockets.serve(wsh,'127.0.0.1',8996)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests'])
        async def page(u,w=390,h=844,touch=False):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=touch,locale='ko-KR');g=await c.new_page();g.on('pageerror',lambda e:ok(f'오류 {u}',False,e.stack or e));g.on('console',lambda m:print('  log',u,m.text[:200])if m.type=='error'else 0)
            async def rp(f,a):return SV.rpc(u,f,a)
            await c.expose_function('__rpc',rp)
            await c.route('http://t.local/**',lambda r:r.fulfill(body=H if 'game' in r.request.url else '<body style="margin:0">',content_type='text/html; charset=utf-8'))
            await g.goto('http://t.local/');await g.evaluate("u=>{window.__blkNet=u?{me:async()=>({id:u.id,nick:u.n}),login(){},rpc:(f,a)=>__rpc(f,a),conn:async()=>({url:'http://127.0.0.1:8996',key:'k',token:'t'})}:null;const f=document.createElement('iframe');f.src='/game';f.style='border:0;width:100vw;height:100vh;display:block';document.body.append(f)}",{'id':u,'n':N[u]}if u else None)
            await g.wait_for_timeout(2500);g.f=g.frames[1];return g
        T=lambda g,x:g.f.evaluate('x=>__t(x)',x)
        only=sys.argv[1:]or['solo','net','relay']
        if'solo'in only:
            g=await page(None);await g.screenshot(path='/tmp/bk_home.png');await g.f.click('#wl [data-w=tower]');await g.wait_for_timeout(300);await g.screenshot(path='/tmp/bk_go.png');await g.f.click('#solo');await g.wait_for_timeout(1500);await g.screenshot(path='/tmp/bk_tower.png')
            r=await T(g,'('+AUTO+')()');ok('점프 타워 끝까지 깰 수 있음',r.get('cp')==10,r);print('   ',r)
            await g.wait_for_timeout(800);await g.screenshot(path='/tmp/bk_top.png');await g.f.click('#out')
            for w in('coin','tag'):
                await T(g,"pick='%s';start(pick)"%w);await g.wait_for_timeout(9000);await g.screenshot(path=f'/tmp/bk_{w}.png');s=await T(g,"({n:bots.length,got:bots.map(b=>b.got),it:G.it,c:G.coins.length,y:bots.map(b=>b.y.toFixed(1)),pl:G.play})");ok('봇 '+w,s['n']==3 and(s['c']==60 and sum(s['got'])>0 if w=='coin'else bool(s['it'])),s)
                await T(g,"leave()")
            await T(g,"start('build')");await g.wait_for_timeout(1200);await T(g,"cam0.pit=.9");await g.wait_for_timeout(500);await g.mouse.click(330,420);await g.wait_for_timeout(300);await g.mouse.click(60,420);await g.wait_for_timeout(1200);n=await T(g,"W.vox.size");ok('블록 놓기',n>=1,n);await g.screenshot(path='/tmp/bk_build.png');await T(g,"leave();start('build')");await g.wait_for_timeout(500);ok('마을 저장',await T(g,"W.vox.size")==n)
            x0=await T(g,"[me.x,me.z]");await g.mouse.click(300,300);await g.keyboard.down('w');await g.wait_for_timeout(1200);await g.keyboard.press('Space');await g.keyboard.up('w');x1=await T(g,"[me.x,me.z]");ok('움직임',abs(x1[1]-x0[1])>1,(x0,x1))
            await T(g,"leave();P.coin=500;save()");await g.f.click('#bD');await g.f.click('[data-l=h5]');await g.f.click('[data-l=f1]');await g.f.click('[data-l=s4]');await g.wait_for_timeout(500);ok('꾸미기',await T(g,"P.look.h===5&&P.coin===350"));await g.screenshot(path='/tmp/bk_dress.png')
            await g.f.click('#dr [data-x]');await g.f.click('#wl [data-w=coin]');await g.f.click('#pub');await g.wait_for_timeout(300);ok('로그인 안내',await g.f.is_visible('#lg'));await g.close()
        async def duo(tag):
            A=await page('A');B=await page('B',1100,700);await T(A,"enter('priv',{p_world:'build'})");await A.wait_for_timeout(1800);await T(A,"vset(2,0,2,4,1);vset(2,1,2,5,1)");code=await T(A,"room.code")
            await B.f.fill('#code',code);await B.f.click('#cf button');await B.wait_for_timeout(5000 if tag else 3000);st=[await T(x,"net.st")for x in(A,B)];ok(tag+'연결',st==(['relay','relay']if tag else['on','on']),st)
            ok(tag+'늦게 와도 블록 보임',await T(B,"[...W.vox].length")==2,await T(B,"[...W.vox]"));await T(B,"vset(3,0,2,6,1)");await T(A,"Object.assign(me,{x:-3,z:5,y:.1})");await T(B,"Object.assign(me,{x:1,z:6,y:.1})");await A.wait_for_timeout(3500)
            ok(tag+'친구 블록',await T(A,"W.vox.get('3,0,2')")==6);q=await T(B,"[...others.values()].map(o=>[o.g.position.x,o.g.position.z,o.g.visible])[0]");ok(tag+'친구 위치',q and abs(q[0]+3)<.3 and q[2],q)
            await A.f.click('#bC');await A.f.fill('#ci','안녕 <b>민지</b>');await A.keyboard.press('Enter');await A.wait_for_timeout(1800);l=await B.f.inner_text('#log');ok(tag+'채팅','안녕 <b>민지</b>'in l,l);await B.screenshot(path=f'/tmp/bk_net{1 if tag else 0}.png')
            return A,B
        if'net'in only:
            A,B=await duo('')
            await A.f.click('#bP');await A.wait_for_timeout(700);await A.f.click('[data-q=B]');await A.wait_for_timeout(300);await A.screenshot(path='/tmp/bk_ppl.png');await T(B,"net.beat=0");await B.wait_for_timeout(1000);ok('요청 알림',await B.f.is_visible('#dot'));await B.f.click('#bP');await B.f.click('[data-y=A]');await B.wait_for_timeout(800);ok('친구 됨',('A','B')in SV.friends)
            await A.f.click('[data-i=C]');await A.wait_for_timeout(300);C=await page('C');await C.f.click('#bF');await C.wait_for_timeout(800);await C.screenshot(path='/tmp/bk_fr.png');await C.f.click('#frL [data-r] >> nth=0');await C.wait_for_timeout(2500);ok('초대로 들어옴',await T(C,"room&&room.members.length")==3)
            await A.f.click('[data-c=tag]');await A.wait_for_timeout(3000);ok('맵 같이 바뀜',[await T(x,"G.k")for x in(A,B,C)]==['tag']*3)
            await T(A,"Object.assign(me,{x:9,y:.1,z:0})");await T(B,"Object.assign(me,{x:-9,y:.1,z:0})");await T(C,"Object.assign(me,{x:-9,y:.1,z:9})");await A.wait_for_timeout(600);await T(A,"setIt('A',true)");await A.wait_for_timeout(2900);await T(B,"Object.assign(me,{x:9.6,y:.1,z:0})");await A.wait_for_timeout(1500);r=[await T(x,"[G.it,G.play,G.left]")for x in(A,B,C)];ok('술래 넘어감',all(x[0]==r[0][0]and x[0]!=None for x in r)and(r[0][0]=='B'or not r[0][1]),r)
            await A.screenshot(path='/tmp/bk_tagn.png');await T(A,"ask('blk_world',{p_room:room.id,p_world:'coin'}).then(r=>{send({e:'w'});setRoom(r)});0");await A.wait_for_timeout(2500);await T(A,"take(3,'A',1)");await A.wait_for_timeout(700);ok('같은 코인 자리',await T(A,"G.coins[7].x")==await T(C,"G.coins[7].x"));ok('코인 사라짐',await T(B,"G.taken.has(3)")and await T(C,"G.taken.has(3)"))
            await T(A,"leave()");await T(B,"net.beat=0");await B.wait_for_timeout(1200);ok('나가면 방장 넘어감',await T(B,"room.host")!='A'and await T(B,"others.size")==1);await T(B,"window.__blkPause()");ok('닫으면 방에서 나감',await B.wait_for_timeout(300)is None and'B'not in SV.mem);await T(B,"window.__blkResume()");await B.wait_for_timeout(2500);ok('다시 열면 돌아옴',await T(B,"run&&room.members.length===2&&net.st"),'x')
            for x in(A,B,C):await x.close()
        if'relay'in only:
            SV.nows=True;A,B=await duo('느린 연결 ');await A.close();await B.close()
        await b.close()
    print('fails',F)
H=H.replace('</script></body>','</script></body>')
if os.environ.get('BLK_DEV'):H=open(os.environ['BLK_DEV'],encoding='utf8').read()
asyncio.run(main())
