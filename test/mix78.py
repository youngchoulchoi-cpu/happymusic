# 예전 로그인 화면 + 새 앱 화면이 섞였을 때 / 정상일 때
import asyncio,sys,http.server,threading,json,subprocess,os
from playwright.async_api import async_playwright
KEY=os.environ['K'];IDX,ROOT=sys.argv[1],sys.argv[2]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path.split('?')[0]=='/' and H.n<int(os.environ.get('OLDN','99')):
            H.n+=1;d=open(IDX,'rb').read();s.send_response(200);s.send_header('content-type','text/html; charset=utf-8');s.end_headers();s.wfile.write(d);return
        super().do_GET()
H.n=0
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c=await b.new_context(viewport={'width':412,'height':753},locale='ko-KR',service_workers='block')
    async def r_(r):
        u=r.request.url
        if '/rpc/' in u:await r.fulfill(status=200,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','content-type':'application/json'},body=json.dumps({'ok':True,'uid':'11111111-2222','name':'시험','token':'t','key':KEY,'exp':4102444800,'days':30}))
        elif '127.0.0.1' in u or u.startswith('blob:'):await r.continue_()
        else:await r.abort()
    await c.route('**/*',r_);g=await c.new_page();E=[];g.on('console',lambda m:E.append(m.text[:110]) if 'script' in m.text.lower() and 'Security' in m.text else None);g.on('pageerror',lambda e:E.append(str(e)[:120]))
    await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await g.fill('#id','siheom');await g.fill('#pw','abcd12345');await g.click('#go');await g.wait_for_timeout(5000);
    if await g.locator('#id').count() and await g.is_visible('#id'):print('다시 로그인 화면');await g.fill('#id','siheom');await g.fill('#pw','abcd12345');await g.click('#go')
    await g.wait_for_timeout(7000)
    print(await g.evaluate("[!!window.__ready,document.documentElement.classList.contains('web-ed'),(document.documentElement.outerHTML.match(/WEB_VERSION='([^']+)/)||[])[1]]"),E[:3]);await g.screenshot(path='/tmp/w/mix.png');await b.close()
asyncio.run(main())
