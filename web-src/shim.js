(function(){var W=window.__HMW;if(!W||!W.uid){location.replace('./');return}var id=W.uid.slice(0,8),P='w.'+id+'.';
// 같은 기기를 여러 사람이 써도 노래·기록이 섞이지 않게 계정마다 따로 저장
function wrap(w){try{var S=w.Storage.prototype,L=w.localStorage,k=function(t,x){x=String(x);return t===L&&x.indexOf('hmw_')!==0?P+x:x};
 var g=S.getItem,s=S.setItem,r=S.removeItem;S.getItem=function(x){return g.call(this,k(this,x))};S.setItem=function(x,v){return s.call(this,k(this,x),v)};S.removeItem=function(x){return r.call(this,k(this,x))};
 var I=w.IDBFactory.prototype,o=I.open,d=I.deleteDatabase;I.open=function(n,v){n=n+'.'+id;return v===undefined?o.call(this,n):o.call(this,n,v)};I.deleteDatabase=function(n){return d.call(this,n+'.'+id)}}catch(e){}}
wrap(window);try{if(localStorage.getItem('tt2_nick')===null)localStorage.setItem('tt2_nick',JSON.stringify(String(W.name||'').slice(0,12)))}catch(e){}Object.defineProperty(window,'__hmwWrap',{value:function(w){wrap(w);window.__hmwK&&window.__hmwK(w)}});W.wipe=function(){try{for(var i=localStorage.length-1;i>=0;i--){var x=localStorage.key(i);if(x.indexOf(P)===0)delete localStorage[x]}['turntable','hmfont','hmgames','hmtalk','hmLyrics'].forEach(function(n){indexedDB.deleteDatabase(n)})}catch(e){}};
try{if(localStorage.getItem('hmw_last')!==id){document.cookie='recent=;max-age=0;path=/';localStorage.setItem('hmw_last',id)}}catch(e){}})();
