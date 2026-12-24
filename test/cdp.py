import sys,json,subprocess,urllib.request,websocket,base64
A='/home/claude/sdk/platform-tools/adb'
def pid(p): return subprocess.run([A,'shell','pidof',p],capture_output=True,text=True,timeout=60).stdout.split()
def conn(p,port=9333):
    q=pid(p)[0]
    subprocess.run([A,'forward',f'tcp:{port}',f'localabstract:webview_devtools_remote_{q}'],timeout=60)
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    L=json.loads(op.open(f'http://127.0.0.1:{port}/json',timeout=60).read())
    t=[x for x in L if x['type']=='page'][0]
    ws=websocket.create_connection(t['webSocketDebuggerUrl'],timeout=120,suppress_origin=True,http_no_proxy=['127.0.0.1'])
    ws.url=t['url'];ws.n=0;return ws
def cmd(ws,m,**k):
    ws.n+=1;ws.send(json.dumps(dict(id=ws.n,method=m,params=k)))
    while 1:
        r=json.loads(ws.recv())
        if r.get('id')==ws.n:return r
def ev(ws,x):
    r=cmd(ws,'Runtime.evaluate',expression=x,awaitPromise=True,returnByValue=True).get('result',{})
    return r.get('exceptionDetails') or r.get('result',{}).get('value')
def shot(ws,f):
    d=cmd(ws,'Page.captureScreenshot',format='png').get('result',{}).get('data')
    if d:open(f,'wb').write(base64.b64decode(d))
if __name__=='__main__':
    w=conn(sys.argv[1]);print(w.url)
    for x in sys.argv[2:]:print(json.dumps(ev(w,x),ensure_ascii=False)[:1500])
