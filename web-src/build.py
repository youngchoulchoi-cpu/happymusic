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
CDN='https://cdnjs.cloudflare.com https://cdn.jsdelivr.net'
CSP=f'''<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' blob: {CDN}; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: blob: https://fonts.gstatic.com; img-src 'self' data: blob: https:; media-src 'self' data: blob: https:; connect-src 'self' data: blob: {API} https://lrclib.net https://api.open-meteo.com https://api.bigdatacloud.net https://fonts.googleapis.com https://fonts.gstatic.com {CDN}; worker-src 'self' blob:; frame-src 'self' blob: data:; object-src 'none'; base-uri 'self'; form-action 'self'"><meta name="referrer" content="no-referrer">'''
HEAD='''<meta name="description" content="내 음악 파일을 인터넷 창에서 바로 듣는 해피뮤직 웹 버전">
<meta property="og:title" content="해피뮤직"><meta property="og:description" content="내 음악을 웹에서 바로 듣기 · 가사 · 플레이리스트">
<meta property="og:image" content="https://youngchoulchoi-cpu.github.io/happymusic/icon-512.png">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">
<meta name="theme-color" content="#eceef3">'''
a='<link rel="icon" href="data:,">';assert s.count(a)==1;s=s.replace(a,CSP+HEAD+'<script>'+rd('shim.js')+'</script>')
s,n=re.subn(r'(<html lang=\\"ko\\">\\n<head>)(\\n *<meta charset)',lambda m:m[1]+'<script>try{parent.__hmwWrap(window)}catch(e){}<\\/script>'+m[2],s);assert n==2,n      # 동영상·시계 도구 안쪽 화면도 계정별 저장
i=s.rindex('</body>');s=s[:i]+'<script>'+rd('acct.js')+'</script>\n'+s[i:]
os.makedirs(out,exist_ok=True)
iv=os.urandom(12);open(out+'/app.enc','wb').write(iv+AESGCM(base64.b64decode(os.environ['HMW_KEY'])).encrypt(iv,gzip.compress(s.encode(),9),None))
g=rd('login.html').replace('__CSP__',CSP).replace('__HEAD__',HEAD+'''<script>if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('sw.js').catch(function(){})})</script>''').replace('__API__',API).replace('__KEY__',KEY).replace('__VER__',v);assert '__' not in re.sub(r'__HMW','',g)
open(out+'/index.html','w',encoding='utf8').write(g)
json.dump({'name':'해피뮤직','short_name':'해피뮤직','start_url':'./','scope':'./','display':'standalone','background_color':'#eceef3','theme_color':'#eceef3','lang':'ko','icons':[{'src':f'icon-{k}.png','sizes':f'{k}x{k}','type':'image/png'} for k in(192,512)]},open(out+'/manifest.webmanifest','w'),ensure_ascii=False)
open(out+'/sw.js','w').write('''// 인터넷이 되면 항상 새 화면, 안 되면 저장해 둔 화면
const C='hm-web';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','manifest.webmanifest','icon-192.png','app.enc?v=%s'])))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const put=async(q,r)=>{const c=await caches.open(C),k=q.mode==='navigate'?'./':q.url;if(k.includes('app.enc'))for(const o of await c.keys())if(o.url.includes('app.enc')&&o.url!==k)await c.delete(o);await c.put(k,r)};
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||!u.pathname.startsWith(new URL('./',location).pathname))return;
  e.respondWith(fetch(e.request,e.request.mode==='navigate'?{}:{cache:'no-cache'}).then(r=>{if(r.ok)e.waitUntil(put(e.request,r.clone()));return r}).catch(()=>caches.match(e.request.mode==='navigate'?'./':e.request).then(m=>m||Response.error())))});
'''%v)
open(out+'/.nojekyll','w').close()
open(out+'/README.md','w').write(f'# 해피뮤직 웹 버전 {v}\n\nhttps://youngchoulchoi-cpu.github.io/happymusic/\n\n이 가지(gh-pages)는 자동으로 만든 웹 화면만 담아요.\n')
print(v,os.path.getsize(out+'/app.enc'),os.path.getsize(out+'/index.html'))
