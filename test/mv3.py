import json,time
from cdp import *
w=conn('com.happymusic.app');print(w.url)
print(ev(w,"document.readyState+' '+typeof __mv+' '+localStorage.zz_test+' '+Android.pkg()+' '+Android.pushInfo()+' '+Android.pkgVersion('com.turntable.player')"))
print(ev(w,"[...document.querySelectorAll('.sheet.on')].map(x=>x.id).join()+' card '+document.getElementById('mvCard').hidden+' '+document.getElementById('mvCard').innerText"))
ev(w,"localStorage.tt2_onboarded='1';__mv.render();1")
print(ev(w,"document.getElementById('mvB').innerText"))
try: ev(w,"document.getElementById('mvI').click()")
except Exception as e: print('x',e)
