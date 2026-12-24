from cdp import *
w=conn('com.happymusic.app');print(w.url)
print(ev(w,"typeof __mv+' '+localStorage.zz_test+' '+localStorage.tt2_mvEnd+' '+localStorage.tt2_mvDone+' '+[...document.querySelectorAll('.sheet.on')].map(x=>x.id).join()+' '+document.getElementById('mvB').innerText"))
print(ev(w,"""(async()=>{const db=await new Promise((r,j)=>{const q=indexedDB.open('zzdb',1);q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error)});const g=k=>new Promise((r,j)=>{const q=db.transaction('s').objectStore('s').get(k);q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error)});const a=await g('a'),b=await g('b');return a.length+' '+b.size+' '+(await new Response(b).text()).length})()"""))
print(ev(w,"Android.fmList('/storage/emulated/0/Download')+Android.fmRead('/data/data/com.happymusic.app/files/mv_ok.txt',10)"))
