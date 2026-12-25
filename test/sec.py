import time,subprocess,re,html
from cdp import *
def sh(c):return subprocess.run([A,'shell',c],capture_output=True,text=True,timeout=120).stdout
def ui():
    sh('uiautomator dump /sdcard/u.xml');x=sh('cat /sdcard/u.xml');return ' | '.join(html.unescape(t) for t in re.findall(r' text="([^"]+)"',x)),x
import urllib.request
def pages():
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}));return [x['url']+' «'+x['title']+'»' for x in json.loads(op.open('http://127.0.0.1:9333/json').read()) if 'appassets' not in x['url']]
def run(w,k,n=9):
    sh('logcat -c');ev(w,f"__pro.openWeb('https://localhost:8088/{k}');1");time.sleep(n)
    st=re.findall(r'START u0 \{[^}]*\}',sh('logcat -d'));t,x=ui();print('==',k,pages(),'\n starts',[s[:150] for s in st],'\n ui',(t[:330] if len(t)<700 else '(no dialog)'),'\n tab',ev(w,"JSON.stringify([__pro.W.tabs[__pro.W.cur],document.getElementById('wWarn').innerText,document.getElementById('wWarn').hidden])"));return x
def tap(x,label):
    m=re.search(r'text="'+label+r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x)
    if not m:print(' no button',label);return
    a=list(map(int,m.groups()));sh(f'input tap {(a[0]+a[2])//2} {(a[1]+a[3])//2}')
sh('am start -n com.happymusic.app/com.turntable.player.MainActivity');time.sleep(45)
w=conn('com.happymusic.app');print(ev(w,"typeof __pro+' '+localStorage.zz_test+' '+Android.appVersion()"))
ev(w,"for(const x of document.querySelectorAll('.sheet.on [data-close]'))x.click();1")
x=run(w,'f');x=run(w,'a');tap(x,'막기') if '막기' in x else tap(x,'BLOCK') or tap(x,'Block');time.sleep(2)
x=run(w,'b');x=run(w,'c')
x=run(w,'d')
for l in('취소','CANCEL','Cancel'):
    if f'text="{l}"' in x:tap(x,l);break
time.sleep(2);print(' downloads',sh('ls /sdcard/Download'))
x=run(w,'h');x=run(w,'g');print(' downloads',sh('ls /sdcard/Download'))
x=run(w,'e')
ev(w,"document.getElementById('wHome').click();1");time.sleep(1);print(ev(w,"document.getElementById('wWarn').hidden+' '+document.querySelectorAll('.wQuick .wQ').length"))
