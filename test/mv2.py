import json,time
from cdp import *
w=conn('com.turntable.player')
ev(w,"localStorage.setItem('tt2_updMan',JSON.stringify({app6:'6.0',app6Url:'https://raw.githubusercontent.com/x/y.apk'}));localStorage.setItem('tt2_onboarded','1');setTimeout(()=>location.reload(),200)")
time.sleep(45);w=conn('com.turntable.player')
print(ev(w,"JSON.stringify([document.getElementById('mvCard').hidden,document.getElementById('mvBtn').hidden,document.getElementById('mvCard').innerText])"))
ev(w,"document.getElementById('mvCard').click()");time.sleep(3)
print(ev(w,"document.getElementById('mvB').innerText+' | '+document.getElementById('mvP').disabled"))

t=time.time();ev(w,"document.getElementById('mvP').click()")
for i in range(40):
    time.sleep(3)
    if not ev(w,"__mv.busy"):break
print(round(time.time()-t),'s',ev(w,"document.getElementById('mvB').innerText"),ev(w,"localStorage.tt2_mvDone"))
print(ev(w,"Android.fmList('/storage/emulated/0/Download')"))

print(ev(w,"Android.openApp('com.happymusic.app')"))
