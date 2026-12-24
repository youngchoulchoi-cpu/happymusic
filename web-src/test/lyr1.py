# 가사 자동 찾기·저장·오프라인. 가사 내용은 전부 시험용 가짜 문장
import asyncio,json,http.server,threading,functools,os,urllib.parse as U
from playwright.async_api import async_playwright
os.makedirs('/tmp/w',exist_ok=True)
F=0
def ok(n,c,e=''):
    global F;F+=not c;print('PASS' if c else 'FAIL',n,'' if c else str(e)[:300],flush=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory='/home/claude',**k)
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path!='/glass.html':return s.send_error(404)
        # 시험용: 페이지 안쪽 변수에 손이 닿게 하는 구멍 하나만 추가
        h=open('/home/claude/glass.html',encoding='utf8').read().replace(' window.__lyr={',' window.__ev=x=>eval(x);window.__lyr={',1).encode()
        s.send_response(200);s.send_header('content-type','text/html; charset=utf-8');s.send_header('content-length',str(len(h)));s.end_headers();s.wfile.write(h)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/glass.html'
def rec(t,a,d,sync=True,plain=True,**k):return dict(id=1,trackName=t,artistName=a,albumName='x',duration=d,instrumental=False,plainLyrics='시험 한 줄\n시험 두 줄' if plain else None,syncedLyrics='[00:01.00]시험 한 줄\n[00:02.50]시험 두 줄' if sync else None,**k)
DB=[rec('밤 노래','가수하나',60),rec('밤 노래','다른가수',200),rec('Blue Sky','IU',61),rec('긴 노래','가수둘',75),rec('다음 곡','가수셋',60)]
class PG:
    def __init__(s,p):s.p=p
    def __getattr__(s,k):return getattr(s.p,k)
    async def evaluate(s,x):
        x=x.strip();x='('+x+')()' if x.startswith(('()=>','async()=>')) else x
        return await s.p.evaluate('x=>window.__ev(x)',x)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    cx=await b.new_context(viewport={'width':390,'height':844},locale='ko-KR',service_workers='block')
    st={'n':0,'mode':'ok','q':[]}
    async def lr(r):
        st['n']+=1;q=dict(U.parse_qsl(U.urlparse(r.request.url).query));st['q'].append(q)
        if st['mode']=='down':return await r.abort()
        if st['mode']=='500':return await r.fulfill(status=503,body='x')
        key=(q.get('q') or q.get('track_name','')+' '+q.get('artist_name','')).lower().split()
        res=[x for x in DB if all(w in (x['trackName']+' '+x['artistName']).lower() for w in key)]
        await r.fulfill(status=200,headers={'access-control-allow-origin':'*','content-type':'application/json'},body=json.dumps(res))
    await cx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1') or r.request.url.startswith('blob:') else r.abort())
    await cx.route('https://lrclib.net/**',lr)
    pg=PG(await cx.new_page());errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    async def boot():
        await pg.goto(URL);await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{try{LS.set('ob',1)}catch(e){};const o=document.getElementById('ob');if(o)o.hidden=true;
          const wav=(sec)=>{const n=8000*sec,b=new DataView(new ArrayBuffer(44+n));const w=(o,s)=>[...s].forEach((c,i)=>b.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');b.setUint32(4,36+n,true);w(8,'WAVEfmt ');b.setUint32(16,16,true);b.setUint16(20,1,true);b.setUint16(22,1,true);b.setUint32(24,8000,true);b.setUint32(28,8000,true);b.setUint16(32,1,true);b.setUint16(34,8,true);w(36,'data');b.setUint32(40,n,true);for(let i=0;i<n;i++)b.setUint8(44+i,128);return new Blob([b],{type:'audio/wav'})};
          const mk=(id,title,artist,d,pre)=>({id,title,artist,album:'앨',dur:d,added:1,kind:'file',src:URL.createObjectURL(pre?new Blob([pre,wav(d)]):wav(d))});
          const tx=new TextEncoder().encode('파일 속 시험 가사 한 줄');const fr=new Uint8Array(10+4+1+tx.length);fr.set([85,83,76,84,0,0,0,5+tx.length,0,0,3,107,111,114,0]);fr.set(tx,15);const hd=new Uint8Array(10+fr.length);hd.set([73,68,51,3,0,0,0,0,0,fr.length]);hd.set(fr,10);
          tracks=[mk('a','밤 노래 (Official MV)','가수하나',60),mk('b','Blue Sky','아이유',60),mk('c','긴 노래','가수둘',60),mk('d','없는 노래','아무개',60),mk('e','파일 노래','가수파일',60,hd),mk('f','가수셋 - 다음 곡','알 수 없는 아티스트',60),mk('g','통화 메모','아무개',60)];queue=tracks.map(x=>x.id);renderAll();}""")
    go=lambda i:pg.evaluate(f"go('{i}',true)")
    box=lambda:pg.inner_text('#lyrBox')
    say=lambda:pg.inner_text('#lyrSt')
    async def sheet(i,w=2600):
        await pg.evaluate("closeAll()");await go(i);await pg.wait_for_timeout(w);await pg.evaluate("document.getElementById('lyrBtn').onclick()");await pg.wait_for_timeout(500)
    await boot()
    # 1. 틀기만 해도 저장
    await go('a');await pg.wait_for_timeout(2600)
    r=await pg.evaluate("__lyr.stored(byId('a'))");ok('song starts -> lyrics saved without opening the sheet',r and r.get('v','').startswith('[00:01.00]') and r['s']=='net',(r,st))
    ok('dot on lyrics button',await pg.evaluate("document.getElementById('lyrBtn').classList.contains('has')"))
    n=st['n'];await sheet('a',300);ok('sheet shows synced lyrics from storage, no new request for it','시험 한 줄' in await box() and '저장한 가사' in await say() and await pg.evaluate("document.getElementById('lyrBox').classList.contains('sync')"),(await box(),await say()))
    await pg.screenshot(path='/tmp/w/on.png')
    await sheet('b');ok('artist spelled differently (아이유/IU) but same title+length -> found','시험' in await box(),await box())
    await sheet('c');ok('length 15s off -> plain text, no wrong timing','시험' in await box() and not await pg.evaluate("document.getElementById('lyrBox').classList.contains('sync')"),await box())
    n=st['n'];await sheet('d');ok('not found message','찾지 못했어요' in await box(),await box())
    n=st['n'];await sheet('d');ok('not-found is remembered (no repeat requests for it)',not[q for q in st['q'][n:] if '없는' in json.dumps(q,ensure_ascii=False)])
    n=st['n'];await sheet('e');ok('lyrics inside the file are used first','파일 속' in await box() and '파일 안' in await say() and not[q for q in st['q'][n:] if '파일 노래' in json.dumps(q,ensure_ascii=False)],(await box(),await say()))
    await sheet('f');ok('unknown artist: "가수 - 제목" file name','시험' in await box(),await box())
    # 2. 앱을 껐다 켜고 오프라인
    st['mode']='down';await boot();await cx.set_offline(True);n=st['n']
    await sheet('a',300);ok('restart + offline -> saved lyrics shown','시험 한 줄' in await box(),await box())
    ok('offline: online buttons disabled, manual entry available',await pg.is_disabled('#lyrAuto') and await pg.is_disabled('#lyrNet') and await pg.is_disabled('#lyrAll') and await pg.is_enabled('#lyrEdit'))
    await pg.evaluate("tracks.push({...tracks[3],id:'h',title:'오프 노래',artist:'가수하나'})");DB.append(rec('오프 노래','가수하나',60))
    await sheet('h',300);ok('offline, nothing saved -> clear message','오프라인이에요' in await box() and st['n']==n,await box());await pg.screenshot(path='/tmp/w/off.png')
    await pg.click('#lyrEdit');await pg.fill('#lyrIn','내가 쓴 시험 가사');await pg.screenshot(path='/tmp/w/edit.png');await pg.click('#lyrSave');await pg.wait_for_timeout(400)
    ok('offline manual entry saved and shown','내가 쓴' in await box() and '직접 입력' in await say(),await box())
    await cx.set_offline(False);st['mode']='ok';await pg.wait_for_timeout(300)
    await sheet('h');ok('online again: own lyrics are not overwritten','내가 쓴' in await box(),await box())
    await pg.click('#lyrDel');await pg.wait_for_timeout(500);ok('delete works and does not refetch by itself','내가 쓴' not in await box() and '저장된 가사가 없어요' in await box(),await box())
    await pg.click('#lyrAuto');await pg.wait_for_timeout(600);ok('"find again" brings it','시험 한 줄' in await box(),await box())
    # 3. 오프라인 -> 연결되면 자동
    await pg.evaluate("tracks.push({...tracks[3],id:'i',title:'연결 노래',artist:'가수하나'})");DB.append(rec('연결 노래','가수하나',60))
    await cx.set_offline(True);await sheet('i',300);await cx.set_offline(False);await pg.wait_for_timeout(900);ok('connection returns -> found automatically','시험' in await box(),await box())
    st['mode']='500';await pg.evaluate("tracks.push({...tracks[3],id:'j',title:'고장 노래',artist:'가수하나'})");DB.append(rec('고장 노래','가수하나',60));await sheet('j');ok('server trouble -> message, not remembered as missing','연결할 수 없어요' in await box() and not await pg.evaluate("__lyr.stored(byId('j'))"),await box())
    st['mode']='ok';await sheet('j');ok('then works next time','시험' in await box(),await box())
    # 4. 끄기 / 편집 중 곡 바뀜
    await pg.evaluate("document.getElementById('lyrAutoSw').click()");await pg.evaluate("tracks.push({...tracks[3],id:'k',title:'끈 노래',artist:'가수하나'})");DB.append(rec('끈 노래','가수하나',60));n=st['n']
    await sheet('k');ok('switch off -> no automatic requests',st['n']==n and '저장된 가사가 없어요' in await box(),await box())
    await pg.click('#lyrEdit');await pg.fill('#lyrIn','쓰는 중');await go('a');await pg.wait_for_timeout(500);ok('song changes while typing: text kept',await pg.is_visible('#lyrIn') and await pg.input_value('#lyrIn')=='쓰는 중')
    await pg.click('#lyrSave');await pg.wait_for_timeout(400);ok('saved to the song being edited',(await pg.evaluate("__lyr.stored(byId('k'))"))['v']=='쓰는 중' and '시험 한 줄' in await box())
    await pg.evaluate("document.getElementById('lyrAutoSw').click()")
    await sheet('d');ok('view: paste/save/delete buttons hidden',not await pg.is_visible('#lyrPaste') and not await pg.is_visible('#lyrSave') and not await pg.is_visible('#lyrDel') and await pg.is_visible('#lyrAuto'))
    await pg.click('#lyrNet');await pg.wait_for_timeout(500);await pg.evaluate('closeWeb()');await pg.wait_for_timeout(700);ok('back from web search -> typing box with paste',await pg.is_visible('#lyrIn') and await pg.is_visible('#lyrPaste') and not await pg.is_visible('#lyrAuto'))
    # 5. 전체 받기
    await pg.evaluate("tx('readwrite',o=>o.clear())");await pg.close();pg=PG(await cx.new_page());pg.on('pageerror',lambda e:errs.append(str(e)));await boot();
    await pg.evaluate("audio.pause()");await sheet('a',100);await pg.click('#lyrAll');await pg.wait_for_timeout(4000);x=await pg.inner_text('#lyrAllSt');ok('all songs: progress and result','끝났어요' in x,x);await pg.locator('#lyrAllSt').scroll_into_view_if_needed();await pg.screenshot(path='/tmp/w/all.png')
    big=await pg.evaluate("""async()=>{tracks=[...Array(300)].map((_,i)=>({...tracks[0],id:'z'+i,title:'묶음'+i,artist:'가수하나'}));__lyr.runAll();await new Promise(r=>setTimeout(r,900));__lyr.runAll();await new Promise(r=>setTimeout(r,900));return document.getElementById('lyrAllSt').textContent}""");ok('stop button stops',big.split('/')[0].strip().isdigit() and int(big.split('/')[0])<60,big)
    # 6. 고르기 규칙
    g=await pg.evaluate("""()=>{const P=__lyr.pick,r=(t,a,d,x)=>({trackName:t,artistName:a,duration:d,plainLyrics:'p',...x});return[
      P([r('Night','Other',200)],{t:'Night',a:'Me'},60),P([r('Night','Other',61)],{t:'Night',a:''},60),P([r('Night','Other',70)],{t:'Night',a:''},60),P([r('Nightmare','Me',61)],{t:'Night',a:'Me'},60),P([r('Night','Me',180)],{t:'Night',a:'Me'},60),
      P([{trackName:'Night',artistName:'Me',duration:60,instrumental:true}],{t:'Night',a:'Me'},60),P(null,{t:'x',a:''},0),P([r('Through the Night (밤편지)','IU (아이유)',282.9,{syncedLyrics:'[00:01]p'})],{t:'밤편지',a:'아이유'},253),__lyr.guesses({title:'01. 하늘 (Feat. 누구) [MV].mp3',artist:'가수'})]}""")
    ok('wrong songs refused, right ones accepted',g[0] is None and g[1]=={'v':'p'} and g[2] is None and g[4] is None and g[5]=={'inst':1} and g[6] is None and g[7]=={'v':'p'} and g[8][0]=={'t':'하늘','a':'가수'},g);print('  partial title:',g[3])
    ok('only title/artist sent',all(set(q)<={'q','track_name','artist_name'} for q in st['q']))
    pc=await b.new_context(viewport={'width':1280,'height':800},locale='en-US');q=PG(await pc.new_page());q.on('pageerror',lambda e:errs.append(str(e)));await q.goto(URL);await q.wait_for_timeout(1200);v=await q.evaluate("WEB_VERSION+t('lyrAll')");ok('PC/English opens',v.startswith('5.9.62'),v);print('  ',v)
    ok('no page errors',not errs,errs);await b.close()
asyncio.run(main());print('fails',F)
