(function(){'use strict';
// 웹 보안: 개발자 도구 단축키 막기 · 열림 감지 · 밖에서 끼워 넣은 코드 지우기
var blocked=0,open=false,cbs=[],dead=false,ready,done=new Promise(function(r){ready=r});
function keys(w){w.addEventListener('keydown',function(e){var k=(e.key||'').toLowerCase(),c=e.code||'',m=e.ctrlKey||e.metaKey,x=e.shiftKey||e.altKey;
  if(k==='f12'||(m&&x&&/^Key[IJCKE]$/.test(c))||(m&&!x&&/^Key[US]$/.test(c))){e.preventDefault();e.stopImmediatePropagation()}},true);
 w.addEventListener('contextmenu',function(e){var t=e.target;if(t&&t.closest&&t.closest('input,textarea,.lyrBox,.code'))return;e.preventDefault()},true)}
keys(window);
addEventListener('securitypolicyviolation',function(){blocked++});
function bad(n){var g=n.tagName;if(g==='SCRIPT'||g==='OBJECT'||g==='EMBED'||g==='BASE')return true;if(g==='META')return !!n.httpEquiv;if(g==='IFRAME')return /^(https?:)?\/\//i.test(n.getAttribute('src')||'');return false}
function sweep(n){if(n.nodeType!==1)return;if(bad(n)){n.remove();blocked++;return}if(n.querySelectorAll)n.querySelectorAll('script,object,embed,base,meta[http-equiv],iframe').forEach(function(x){if(bad(x)){x.remove();blocked++}})}
function watch(){if(!dead)new MutationObserver(function(l){l.forEach(function(m){m.addedNodes.forEach(sweep)})}).observe(document.documentElement,{childList:true,subtree:true})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',watch);else watch();
// 개발자 도구가 열려 있을 때만 멈추는 작은 일꾼. 화면은 멈추지 않고, 답이 안 오면 열린 것으로 봄
var w=null,b=0,a=0,sent=0;
function say(v){if(dead)return;ready(v);if(v===open)return;open=v;cbs.forEach(function(f){f(v)})}
try{var u=URL.createObjectURL(new Blob(["onmessage=function(){postMessage(1);debugger;postMessage(2)}"],{type:'text/javascript'}));w=new Worker(u);URL.revokeObjectURL(u);
 w.onerror=function(){w=null;ready(false)};
 w.onmessage=function(e){if(e.data===1){b=sent;var n=sent;setTimeout(function(){if(a>=n)return;setTimeout(function(){if(a<n&&!document.hidden)say(true)},300)},700)}else{a=b;say(false)}};
 var ping=function(){if(!w||dead)return;if(!document.hidden&&a===sent){sent++;w.postMessage(0)}};ping();setInterval(ping,1000)}catch(e){ready(false)}
setTimeout(function(){ready(open)},2500);
try{console.log('%c멈추세요! 여기에 무언가를 붙여 넣으면 계정을 빼앗길 수 있어요.','font-size:18px;color:#c4213c')}catch(e){}
Object.defineProperty(window,'__hmwG',{configurable:true,value:Object.freeze({ready:done,keys:keys,isOpen:function(){return open},on:function(f){cbs.push(f)},blocked:function(){return blocked},stop:function(){dead=true;if(w)w.terminate();w=null}})});
})();
