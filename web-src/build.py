# 웹 버전 만들기: glass.html → site/ (GitHub Pages 용)
#   index.html = 로그인 화면,  app.enc = 앱 화면(압축 후 AES-256-GCM 으로 잠금, 열쇠는 로그인한 사람에게만 서버가 줌)
# 사용: HMW_KEY=<base64 열쇠> python3 build.py glass.html site
import re,os,json,sys,gzip,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
src,out=sys.argv[1],sys.argv[2];D=os.path.dirname(os.path.abspath(__file__));rd=lambda f:open(D+'/'+f,encoding='utf8').read()
API='https://rcntvjtlmrircjcynuiv.supabase.co';KEY=json.load(open(os.environ.get('HMW_MAN',D+'/../happymusic/update.json')))['talkKey']
assert KEY.startswith('sb_publishable_') or json.loads(base64.urlsafe_b64decode(KEY.split('.')[1]+'=='))['role']=='anon','공개 키만 넣을 수 있음'
s=open(src,encoding='utf8').read();v=re.search(r"const WEB_VERSION='([^']+)'",s)[1]
L=s.split('\n');n=len(L);L=[x for x in L if not x.startswith('TOOL_SRC.peng=')];assert len(L)==n-1;s='\n'.join(L)
import subprocess,hashlib,tempfile
# 바깥에서 불러오는 것은 뷰어가 쓰는 딱 이 파일들만
C='https://cdnjs.cloudflare.com/ajax/libs/';LIB=' '.join([C+'pdf.js/3.11.174/pdf.min.js',C+'pdf.js/3.11.174/pdf.worker.min.js',C+'jszip/3.10.1/jszip.min.js',C+'xlsx/0.18.5/xlsx.full.min.js',C+'mammoth/1.6.0/mammoth.browser.min.js','https://cdn.jsdelivr.net/npm/pptx-preview@1.0.5/dist/pptx-preview.umd.js'])
def scripts(h):return re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',h,re.S)
def sha(t):return "'sha256-"+base64.b64encode(hashlib.sha256(t.encode()).digest()).decode()+"'"
HEAD='''<meta name="description" content="내 음악 파일을 인터넷 창에서 바로 듣는 해피뮤직 웹 버전">
<meta property="og:title" content="해피뮤직"><meta property="og:description" content="내 음악을 웹에서 바로 듣기 · 가사 · 플레이리스트">
<meta property="og:image" content="https://youngchoulchoi-cpu.github.io/happymusic/icon-512.png">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">
<meta name="theme-color" content="#eceef3">'''
# 동영상·시계 도구: 버튼에 붙은 코드를 떼어 내고(끼워 넣은 코드와 구별하려고) 계정별 저장 켜기, 시계 안 미니게임 빼기
li=next(k for k,x in enumerate(L) if x.startswith('const TOOL_SRC='));
with tempfile.TemporaryDirectory() as td:
    open(td+'/t.js','w').write(L[li]+'\nprocess.stdout.write(JSON.stringify(TOOL_SRC))');T=json.loads(subprocess.run(['node',td+'/t.js'],capture_output=True,text=True,check=True).stdout)
assert sorted(T)==['clock','player']
for k in T:
    h=T[k];h=h.replace(' oncontextmenu="return false"','');h=re.sub(r'\sonclick="(\w+)\(([^)"]*)\)"',lambda m:f' data-oc="{m[1]}({m[2]})"',h);assert not re.search(r'<[^<>]*\son\w+="',h),k
    n=h.count('<head>');assert n>=1;h=h.replace('<head>','<head><script>try{parent.__hmwWrap(window)}catch(e){}document.addEventListener("click",function(e){var t=e.target.closest&&e.target.closest("[data-oc]"),m=t&&/^(\\w+)\\(\'?([\\w.-]*)\'?\\)$/.exec(t.getAttribute("data-oc"));if(m&&typeof window[m[1]]==="function")window[m[1]](m[2]===""?undefined:/^\\d+(\\.\\d+)?$/.test(m[2])&&t.getAttribute("data-oc").indexOf("\'")<0?+m[2]:m[2])})</script>',1)
    if k=='clock':assert 'id="game-open-btn"' in h;h=h.replace('</head>','<style>#game-open-btn{display:none!important}</style></head>',1)
    T[k]=h
h=open(D+'/../happymusic/games/emoji.html',encoding='utf8').read();n=h.count('<head>');assert n==1;T['emj']=h.replace('<head>','<head><script>try{parent.__hmwWrap(window)}catch(e){}</script>',1)
L[li]='const TOOL_SRC='+json.dumps(T,ensure_ascii=False).replace('</','<\\/').replace('<!--','<\\!--')+';'
s='\n'.join(L)
a='<link rel="icon" href="data:,">';assert s.count(a)==1;s=s.replace(a,'@@CSP@@'+HEAD+'<script>'+rd('shim.js')+'</script>')
i=s.rindex('</body>');s=s[:i]+'<script>'+rd('guard.js')+'</script><script>'+rd('acct.js')+'</script>\n'+s[i:]
os.makedirs(out,exist_ok=True)
SW="""if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('sw.js').catch(function(){})})"""
g=rd('login.html').replace('__CSP__','@@CSP@@').replace('__HEAD__',HEAD+'<script>'+SW+'</script>').replace('__GUARD__',rd('guard.js')).replace('__API__',API).replace('__KEY__',KEY).replace('__TS__',os.environ.get('HMW_TS','0x4AAAAAAHCKHYYZuCrHvTOO'))
ver=v+'-'+hashlib.sha256((s+''.join(sorted(T.values()))).encode()).hexdigest()[:8];g=g.replace('__VER__',ver);assert not re.search(r'__[A-Z]+__',g);ax=rd('vendor/altcha.js');assert '</script' not in ax and g.count('@@ALTCHA@@')==1;g=g.replace('@@ALTCHA@@',ax);cx=rd('vendor/cap.js');assert '</script' not in cx and g.count('@@CAP@@')==1;g=g.replace('@@CAP@@',cx)
import shutil
for w in('cap-sha-0.0.8.wasm','cap-hashwx-0.0.8.wasm'):shutil.copy(D+'/vendor/'+w,out)
H=sorted({sha(x) for h in [s,g,*T.values()] for x in scripts(h) if x.strip()});print(len(H),'개 코드만 허용')
CSP=f"""<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src {' '.join(H)} {LIB} https://challenges.cloudflare.com; script-src-attr 'none'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: blob: https://fonts.gstatic.com; img-src 'self' data: blob: https:; media-src 'self' data: blob: https:; connect-src 'self' data: blob: {API} https://lrclib.net https://api.open-meteo.com https://api.bigdatacloud.net https://fonts.googleapis.com https://fonts.gstatic.com {LIB}; worker-src 'self' blob:; frame-src 'self' blob: data: https://challenges.cloudflare.com; object-src 'none'; base-uri 'none'; form-action 'none'"><meta name="referrer" content="no-referrer">"""
assert s.count('@@CSP@@')==1 and g.count('@@CSP@@')==1;s=s.replace('@@CSP@@',CSP);g=g.replace('@@CSP@@',CSP.replace("script-src 'sha256","script-src 'wasm-unsafe-eval' 'sha256").replace('content="no-referrer"','content="strict-origin"'))
import glob
for o in glob.glob(out+'/app*.enc'):os.remove(o)
APP=f'app-{ver}.enc';iv=os.urandom(12);open(out+'/'+APP,'wb').write(iv+AESGCM(base64.b64decode(os.environ['HMW_KEY'])).encrypt(iv,gzip.compress(s.encode(),9),None))
open(out+'/index.html','w',encoding='utf8').write(g)
json.dump({'name':'해피뮤직','short_name':'해피뮤직','start_url':'./','scope':'./','display':'standalone','background_color':'#eceef3','theme_color':'#eceef3','lang':'ko','icons':[{'src':f'icon-{k}.png','sizes':f'{k}x{k}','type':'image/png'} for k in(192,512)]},open(out+'/manifest.webmanifest','w'),ensure_ascii=False)
open(out+'/sw.js','w').write('''// 인터넷이 되면 항상 새 화면, 안 되면 저장해 둔 화면
const C='hm-web';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','manifest.webmanifest','icon-192.png','app-%s.enc'])))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const put=async(q,r)=>{const c=await caches.open(C),k=q.mode==='navigate'?'./':q.url;if(k.includes('.enc'))for(const o of await c.keys())if(o.url.includes('.enc')&&o.url!==k)await c.delete(o);await c.put(k,r)};
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||/\\/(invite|passkey|google|privacy|terms|social)\\//.test(u.pathname)||u.origin!==location.origin||!u.pathname.startsWith(new URL('./',location).pathname))return;
  e.respondWith(fetch(e.request,e.request.mode==='navigate'?{}:{cache:'no-cache'}).then(r=>{if(r.ok)e.waitUntil(put(e.request,r.clone()));return r}).catch(()=>caches.match(e.request.mode==='navigate'?'./':e.request).then(m=>m||Response.error())))});
'''%ver)
for pg in('invite','passkey','google','social'):
    h=rd(pg+'.html').replace('__API__',API);sc=re.findall(r'<script>(.*?)</script>',h,re.S);assert len(sc)==1
    os.makedirs(out+'/'+pg,exist_ok=True);open(out+f'/{pg}/index.html','w',encoding='utf8').write(h.replace('__SHA__','sha256-'+base64.b64encode(hashlib.sha256(sc[0].encode()).digest()).decode()))
for pg in('privacy','terms'):os.makedirs(out+'/'+pg,exist_ok=True);shutil.copy(D+f'/{pg}.html',out+f'/{pg}/index.html')
open(out+'/.nojekyll','w').close()
open(out+'/README.md','w').write(f'# 해피뮤직 웹 버전 {v}\n\nhttps://youngchoulchoi-cpu.github.io/happymusic/\n\n이 가지(gh-pages)는 자동으로 만든 웹 화면만 담아요.\n')
print(v,APP,os.path.getsize(out+'/'+APP),os.path.getsize(out+'/index.html'))
