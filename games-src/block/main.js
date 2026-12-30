import {Scene,PerspectiveCamera,WebGLRenderer,Color,Fog,HemisphereLight,DirectionalLight,BoxGeometry,MeshLambertMaterial,MeshBasicMaterial,InstancedMesh,Mesh,Group,Object3D,CanvasTexture,Sprite,SpriteMaterial,CylinderGeometry,ConeGeometry,SphereGeometry,TorusGeometry,CircleGeometry,PlaneGeometry,Raycaster,Vector2,Vector3,SRGBColorSpace,RepeatWrapping,PCFShadowMap,DynamicDrawUsage} from 'three'
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))
const LS={g(k,d){try{return JSON.parse(localStorage.getItem('blk_'+k))??d}catch{return d}},s(k,v){try{localStorage.setItem('blk_'+k,JSON.stringify(v))}catch{}}}
const clamp=(v,a,b)=>v<a?a:v>b?b:v,rngOf=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
const hash=s=>{let h=2166136261;for(const c of String(s))h=Math.imul(h^c.charCodeAt(0),16777619);return h>>>0}
const N=(()=>{try{return parent!==window&&parent.__blkNet||null}catch{return null}})()
const WORLDS={tower:{n:'점프 타워',e:'🗼',d:'용암을 피해 꼭대기까지',sky:0x9fd8ff},coin:{n:'코인 섬',e:'🏝️',d:'90초 동안 코인 많이 모으기',sky:0x8fe0ff},tag:{n:'술래잡기',e:'🏃',d:'술래한테 잡히지 마세요',sky:0xffc7a8},build:{n:'블록 마을',e:'🧱',d:'블록을 쌓아 같이 만들기',sky:0xbfe6c4}}
const PAL=[0xffffff,0x4a4f5c,0xff5d5d,0xff9f43,0xffd93b,0x5fd16f,0x3fb8ff,0x5b6bff,0xb36bff,0xff8fc6,0x8a5a3b,0xffd9b8]
const FACES=['기본','웃음','윙크','놀람','졸림','멋짐'],HATS=[['없음',0],['새싹',20],['고깔모자',40],['토끼 귀',60],['헤드폰',80],['왕관',150],['뿔',100],['풍선',120]]
/* ---------- 저장 ---------- */
const P=Object.assign({coin:0,hats:[0],best:0},LS.g('me',{})),save=()=>LS.s('me',P);P.look=Object.assign({c:11,s:6,p:7,f:0,h:0},P.look)
const earn=n=>{P.coin+=n;save();ui()}
/* ---------- 소리 ---------- */
let ac=null,snd=LS.g('snd',true);const beep=(f,d=.1,ty='square',v=.05,to)=>{if(!snd)return;try{ac=ac||new AudioContext;if(ac.state==='suspended')ac.resume();const o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime;o.type=ty;o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(ac.destination);o.start();o.stop(t+d)}catch{}}
const SFX={jump:()=>beep(300,.13,'square',.035,560),coin:()=>{beep(880,.07);setTimeout(()=>beep(1320,.12),60)},die:()=>beep(300,.3,'sawtooth',.05,70),cp:()=>[523,659,784].forEach((f,i)=>setTimeout(()=>beep(f,.14,'triangle',.08),i*90)),win:()=>[523,659,784,1047,784,1047].forEach((f,i)=>setTimeout(()=>beep(f,.18,'triangle',.09),i*110)),tag:()=>beep(180,.25,'sawtooth',.06,420),put:()=>beep(220,.06,'square',.04),del:()=>beep(150,.08,'square',.04,90),msg:()=>beep(700,.06,'sine',.05)}
/* ---------- 3D 기본 ---------- */
const cv=$('cv'),R=new WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'}),SC=new Scene,cam=new PerspectiveCamera(62,1,.1,260)
R.shadowMap.enabled=true;R.shadowMap.type=PCFShadowMap;SC.fog=new Fog(0x9fd8ff,60,190);SC.background=new Color(0x9fd8ff)
SC.add(new HemisphereLight(0xffffff,0x8a93a8,2.1));const sun=new DirectionalLight(0xfff3dc,2);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-22,right:22,top:22,bottom:-22,near:1,far:90});sun.shadow.bias=-.002;SC.add(sun,sun.target)
let pr=Math.min(devicePixelRatio||1,2);const size=()=>{const w=innerWidth||1,h=innerHeight||1;R.setPixelRatio(pr);R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h?72:60;cam.updateProjectionMatrix()};addEventListener('resize',size);size()
const BOX=new BoxGeometry(1,1,1),tmp=new Object3D,col=new Color
const tileTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,64,64);g.strokeStyle='rgba(0,0,0,.13)';g.lineWidth=3;g.strokeRect(0,0,64,64);const t=new CanvasTexture(c);t.colorSpace=SRGBColorSpace;return t})()
tileTex.wrapS=tileTex.wrapT=RepeatWrapping;tileTex.anisotropy=4
const TILE=m=>{m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
mat4 tM=modelMatrix;
#ifdef USE_INSTANCING
tM=modelMatrix*instanceMatrix;
#endif
vec3 tP=(position+.5)*vec3(length(tM[0].xyz),length(tM[1].xyz),length(tM[2].xyz)),tN=abs(normal);vMapUv=tN.y>.5?tP.xz:tN.x>.5?tP.zy:tP.xy;`)};return m}
const MAT=TILE(new MeshLambertMaterial({map:tileTex})),PLAIN=c=>new MeshLambertMaterial({color:c})
/* ---------- 캐릭터 ---------- */
const FT={};function faceTex(f,skin){const k=f+'_'+skin;if(FT[k])return FT[k];const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');g.fillStyle='#'+PAL[skin].toString(16).padStart(6,'0');g.fillRect(0,0,128,128);const dark=skin===1||skin===10?'#fff':'#232733';g.fillStyle=g.strokeStyle=dark;g.lineWidth=7;g.lineCap='round'
  const dot=(x,r=9)=>{g.beginPath();g.ellipse(x,58,r*.8,r*1.15,0,0,7);g.fill()},arc=(x,y,r,a,b)=>{g.beginPath();g.arc(x,y,r,a,b);g.stroke()}
  if(f===1){arc(38,62,10,Math.PI,0);arc(90,62,10,Math.PI,0);g.beginPath();g.arc(64,80,17,0,Math.PI);g.fill()}
  else if(f===2){dot(38);arc(90,62,10,Math.PI,0);arc(64,80,13,.2,Math.PI-.2)}
  else if(f===3){dot(38,12);dot(90,12);g.beginPath();g.ellipse(64,92,9,12,0,0,7);g.fill()}
  else if(f===4){arc(38,54,10,0,Math.PI);arc(90,54,10,0,Math.PI);g.beginPath();g.moveTo(56,90);g.lineTo(72,90);g.stroke()}
  else if(f===5){g.fillRect(18,46,42,22);g.fillRect(68,46,42,22);g.fillRect(56,48,16,6);arc(68,82,12,.3,Math.PI-.6)}
  else{dot(38);dot(90);arc(64,78,14,.2,Math.PI-.2)}
  g.fillStyle='rgba(255,90,120,.35)';for(const x of[22,106]){g.beginPath();g.arc(x,80,9,0,7);g.fill()}
  const t=new CanvasTexture(c);t.colorSpace=SRGBColorSpace;return FT[k]=t}
function hat(h){const g=new Group,m=(geo,c,x,y,z,rx=0,rz=0)=>{const o=new Mesh(geo,PLAIN(c));o.position.set(x,y,z);o.rotation.set(rx,0,rz);o.castShadow=true;g.add(o);return o}
  if(h===1){m(new CylinderGeometry(.03,.03,.25),0x4caf50,0,.12,0);for(const s of[-1,1])m(new SphereGeometry(.13,8,6),0x66d36e,s*.13,.28,0).scale.set(1.2,.5,.8)}
  if(h===2){m(new ConeGeometry(.27,.62,14),0xff6fa8,0,.3,0);m(new SphereGeometry(.09,8,6),0xffe14d,0,.64,0)}
  if(h===3)for(const s of[-1,1]){m(BOX,0xffffff,s*.2,.32,0,0,-s*.12).scale.set(.17,.62,.12);m(BOX,0xffa3c4,s*.2,.32,.05,0,-s*.12).scale.set(.09,.45,.06)}
  if(h===4){m(new TorusGeometry(.47,.05,8,20,Math.PI),0x2b2f3d,0,-.28,0);for(const s of[-1,1])m(new CylinderGeometry(.17,.17,.14,14),0xff4d6d,s*.49,-.32,0,0,Math.PI/2)}
  if(h===5){m(new CylinderGeometry(.33,.3,.16,8,1),0xffc928,0,.08,0);for(let i=0;i<8;i++)m(new ConeGeometry(.08,.2,4),0xffc928,Math.cos(i*.785)*.29,.24,Math.sin(i*.785)*.29)}
  if(h===6)for(const s of[-1,1])m(new ConeGeometry(.1,.36,10),0xe0403f,s*.26,.14,0,0,-s*.35)
  if(h===7){m(new CylinderGeometry(.01,.01,.8),0xffffff,.1,.4,-.1);m(new SphereGeometry(.3,14,10),0xff5d7a,.1,1.05,-.1)}
  return g}
function avatar(l){const g=new Group,b=(c,w,h,d,x,y,z,par=g)=>{const o=new Mesh(BOX,PLAIN(PAL[c]));o.scale.set(w,h,d);o.position.set(x,y,z);o.castShadow=true;par.add(o);return o}
  const L={},limb=(k,c,w,h,x,y)=>{const p=new Group;p.position.set(x,y,0);b(c,w,h,w,0,-h/2,0,p);g.add(p);L[k]=p}
  limb('l',l.p,.27,.42,-.17,.42);limb('r',l.p,.27,.42,.17,.42);b(l.s,.68,.5,.42,0,.66,0);limb('a',l.c,.2,.46,-.45,.88);limb('b',l.c,.2,.46,.45,.88)
  const sk=PLAIN(PAL[l.c]),face=new MeshLambertMaterial({map:faceTex(l.f,l.c)}),hd=new Mesh(BOX,[sk,sk,sk,sk,face,sk]);hd.scale.set(.86,.76,.76);hd.position.y=1.3;hd.castShadow=true;g.add(hd);const ht=hat(l.h);ht.position.y=1.68;g.add(ht)
  g.userData={L,t:0};return g}
function pose(g,dt,sp,air,em){const u=g.userData;u.t+=dt*(4+sp*1.5);const s=sp>.4?Math.sin(u.t*1.4)*.9:0,L=u.L;let a=-s,b=s;if(air){a=b=Math.PI*.85}if(em===1){b=Math.PI*.85+Math.sin(performance.now()/90)*.35}if(em===2){a=b=Math.PI*.9;g.position.y+=Math.abs(Math.sin(performance.now()/130))*.25}if(em===3){a=Math.sin(performance.now()/110)*1.6;b=-a}
  L.l.rotation.x=air?.4:s;L.r.rotation.x=air?-.4:-s;L.a.rotation.x=-a;L.b.rotation.x=-b}
function label(tx,opt={}){const c=document.createElement('canvas'),g=c.getContext('2d'),f=`700 ${opt.big?34:30}px system-ui,sans-serif`;g.font=f;let t=String(tx);const w=Math.min(620,g.measureText(t).width+36);c.width=w;c.height=54;g.font=f;g.textAlign='center';g.textBaseline='middle';g.fillStyle=opt.bg||'rgba(20,24,36,.62)';g.beginPath();g.roundRect(0,3,w,48,24);g.fill();g.fillStyle=opt.fg||'#fff';g.fillText(t,w/2,28,w-24)
  const m=new CanvasTexture(c);m.colorSpace=SRGBColorSpace;const s=new Sprite(new SpriteMaterial({map:m,depthTest:!opt.big,transparent:true}));s.scale.set(w/54*.42,.42,1);return s}
const drop=o=>{if(!o)return;o.parent&&o.parent.remove(o);o.traverse(x=>{if(x.material)for(const m of[].concat(x.material)){if(x.isSprite&&m.map)m.map.dispose();m.dispose()}if(x.geometry&&x.geometry!==BOX&&!x.isSprite)x.geometry.dispose()})}
/* ---------- 세계 ---------- */
let W=null,off=0;const T=()=>Date.now()+off
function mkWorld(k){const w={k,bl:[],grid:new Map,mv:[],vn:[],cps:[],spawn:[0,1,0],kill:-14,g:new Group,vox:null}
  const add=(x,y,z,sx,sy,sz,c,t='',o={})=>{const b=Object.assign({x,y,z,sx,sy,sz,c,t,dx:0,dy:0,dz:0,on:true},o);w.bl.push(b);if(t==='m')w.mv.push(b);if(t==='v')w.vn.push(b);return b}
  if(k==='tower')tower(w,add);else if(k==='coin')island(w,add);else if(k==='tag')arena(w,add);else plaza(w,add)
  const st=w.bl.filter(b=>b.t!=='m'&&b.t!=='v'),im=new InstancedMesh(BOX,MAT,st.length||1);st.forEach((b,i)=>{tmp.position.set(b.x,b.y+b.sy/2,b.z);tmp.scale.set(b.sx,b.sy,b.sz);tmp.updateMatrix();im.setMatrixAt(i,tmp.matrix);im.setColorAt(i,col.setHex(b.c))
    for(let gx=Math.floor((b.x-b.sx/2-1)/6);gx<=Math.floor((b.x+b.sx/2+1)/6);gx++)for(let gz=Math.floor((b.z-b.sz/2-1)/6);gz<=Math.floor((b.z+b.sz/2+1)/6);gz++){const q=gx+','+gz;(w.grid.get(q)||w.grid.set(q,[]).get(q)).push(b)}})
  im.castShadow=im.receiveShadow=true;im.frustumCulled=false;w.g.add(im);w.im=im
  for(const b of[...w.mv,...w.vn]){b.m=new Mesh(BOX,TILE(new MeshLambertMaterial({map:tileTex,color:b.c,transparent:b.t==='v'})));b.m.scale.set(b.sx,b.sy,b.sz);b.m.position.set(b.x,b.y+b.sy/2,b.z);b.m.castShadow=b.m.receiveShadow=true;w.g.add(b.m)}
  if(k!=='tower'){const s=new Mesh(new PlaneGeometry(500,500),new MeshBasicMaterial({color:k==='tag'?0xe58f62:k==='build'?0x7cc48a:0x2f9fe8}));s.rotation.x=-Math.PI/2;s.position.y=-1.2;w.g.add(s);w.kill=-1}
  SC.background.setHex(WORLDS[k].sky);SC.fog.color.setHex(WORLDS[k].sky);SC.add(w.g);return w}
function tower(w,add){const r=rngOf(7788),CS=[0x5fd16f,0x3fb8ff,0xffd93b,0xff9f43,0xb36bff,0x5b6bff,0xff8fc6,0x5fd16f,0x3fb8ff,0xffd93b];let x=0,y=0,z=0,s=9;add(0,-1,0,9,1,9,0xffffff);w.cps.push({x:0,y:0,z:0});w.spawn=[0,.1,0];let n=0
  const go=(gap,dy,ns,sy,c,t,o)=>{n++;const a=Math.sin(n*.085)*1.25,ca=Math.cos(a),sa=Math.sin(a),d=(s/2+ns/2)/Math.max(Math.abs(ca),Math.abs(sa))+gap;x+=sa*d;z-=ca*d;y+=dy;s=ns;return add(x,y-sy,z,ns,sy,ns,c,t,o)}
  for(let st=0;st<10;st++){const c=CS[st];for(let i=0;i<8;i++){const g=1.7+st*.12+r()*.5,dy=.25+r()*.75
      if(st===2||st===7&&i%2){go(g*.85,dy*.6,3,.6,c,'m',{ax:i%2?'y':'x',amp:i%2?.8:1.6,per:4200+r()*1500,ph:r()*6})}
      else if(st===3||st===8&&i%3===1){go(g*.8,dy,5,.7,c);add(x+(i%2?1.45:-1.45),y,z,1.6,.16,3.2,0xff4a2e,'k')}
      else if(st===4||st===8&&i%3===2)go(g*.8,dy,2.8,.5,c,'v',{ph:-i*800})
      else if(st===5)go(g*.7,dy*.5,i%2?1.3:1.7,.6,c)
      else if(st===6&&i%3===0){const b=go(1.6,.2,3,.6,0xff5fa2,'b');b.t='b';go(2.2,4.3,4.6,.7,c)}
      else go(g,dy,3.4-st*.12,.7,c)}
    go(1.8,.4,6,.8,0xffffff,st===9?'f':'c',{n:st+1});w.cps.push({x,y,z});add(x+2.4,y,z+2.4,.2,2.6,.2,0x4a4f5c);add(x+1.75,y+1.8,z+2.4,1.2,.75,.1,st===9?0xffc928:0xff5d5d)}
  w.end=y}
function island(w,add){const r=rngOf(4242);add(0,-1,0,52,1,52,0xf3dc9a);add(0,0,0,44,.5,44,0x74cf6c);for(let i=0;i<5;i++)add(14,.5,12-i*1.6-3,7,.9*(i+1),1.6,0xb98a5e);add(14,.5,-2.5,7,4.5,6,0x9fcf66)
  add(-13,.5,-12,9,1.3,9,0x9fcf66);add(-13,1.8,-12,5,1.3,5,0x8abf55);add(-13,.5,11,3,.4,3,0xff5fa2,'b');add(-13,5,18,7,.6,5,0x3fb8ff);add(4,.5,-15,3,.4,3,0xff5fa2,'b');add(12,5.4,-16,6,.6,5,0xffd93b)
  add(0,.5,0,6,1.1,6,0xffffff);add(0,1.6,0,3,1.1,3,0xffc928);for(let i=0;i<16;i++){const a=r()*6.28,d=9+r()*11,x=Math.cos(a)*d,z=Math.sin(a)*d;if(w.bl.some(b=>b.y>=.5&&Math.abs(b.x-x)<b.sx/2+1.6&&Math.abs(b.z-z)<b.sz/2+1.6))continue;add(x,.5,z,.6,2,.6,0x8a5a3b);add(x,2.5,z,2.4,1.6,2.4,0x3fa858);add(x,4.1,z,1.4,.9,1.4,0x55bd68)}w.spawn=[0,.7,8];w.half=21}
function arena(w,add){const r=rngOf(99);add(0,-1,0,42,1,42,0xf2e3cf);for(const[a,b,c,d]of[[0,-20.5,42,1],[0,20.5,42,1],[-20.5,0,1,42],[20.5,0,1,42]])add(a,0,b,c,5,d,0xd9734e)
  add(0,0,0,7,1.2,7,0x3fb8ff);add(0,1.2,0,4,1.2,4,0x5b6bff);for(const[x,z]of[[-12,-12],[12,12]]){add(x,0,z,6,2.6,6,0x5fd16f);for(let i=0;i<3;i++)add(x+(x<0?3.8+(2-i)*1.4-.0:-3.8-(2-i)*1.4),0,z,1.4,.85*(i+1),3,0xffffff)}
  for(const[x,z]of[[12,-12],[-12,12]]){add(x,0,z,3,.35,3,0xff5fa2,'b');add(x,4.6,z+(z<0?6:-6),6,.6,4,0xb36bff)}for(let i=0;i<14;i++){const x=(r()-.5)*34,z=(r()-.5)*34;if(w.bl.some(b=>b.y>=0&&Math.abs(b.x-x)<b.sx/2+2&&Math.abs(b.z-z)<b.sz/2+2)||Math.hypot(x,z-8)<4)continue;add(x,0,z,1.4+r()*2.6,1.1+(i%3)*.9,1.4+r()*2.6,[0xffd93b,0xff9f43,0xff8fc6][i%3])}w.spawn=[0,.2,8];w.half=19}
function plaza(w,add){add(0,-1,0,44,1,44,0x8fd67a);w.spawn=[0,.2,12];w.half=20;w.vox=new Map;w.vm=new InstancedMesh(BOX,MAT,1200);w.vm.instanceMatrix.setUsage(DynamicDrawUsage);w.vm.setColorAt(0,col.setHex(0));w.vm.count=0;w.vm.frustumCulled=false;w.vm.castShadow=w.vm.receiveShadow=true;w.g.add(w.vm)}
function voxDraw(){const m=W.vm;let i=0;for(const[k,c]of W.vox){const[x,y,z]=k.split(',');tmp.position.set(+x+.5,+y+.5,+z+.5);tmp.scale.set(1,1,1);tmp.updateMatrix();m.setMatrixAt(i,tmp.matrix);m.setColorAt(i++,col.setHex(PAL[c]))}m.count=i;m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true;m.boundingSphere=null}
const voxOK=(x,y,z)=>[x,y,z].every(Number.isInteger)&&x>=-20&&x<20&&z>=-20&&z<20&&y>=0&&y<24
const VB={sx:1,sy:1,sz:1,t:'',on:true,dx:0,dy:0,dz:0}
function near(x,y,z,f){const c=W.grid.get(Math.floor(x/6)+','+Math.floor(z/6));if(c)for(const b of c)if(f(b))return;for(const b of W.mv)if(f(b))return;for(const b of W.vn)if(b.on&&f(b))return
  if(W.vox)for(let i=Math.floor(x-1);i<=Math.floor(x+1);i++)for(let j=Math.floor(y-1);j<=Math.floor(y+3);j++)for(let k=Math.floor(z-1);k<=Math.floor(z+1);k++)if(W.vox.has(i+','+j+','+k)&&f(Object.assign({},VB,{x:i+.5,y:j,z:k+.5})))return}
function animWorld(){const t=T();for(const b of W.mv){const s=Math.sin(t%86400000/b.per*6.283+b.ph)*b.amp,ox=b.m.position.x,oy=b.m.position.y;b.m.position.set(b.bx+(b.ax==='x'?s:0),b.by+(b.ax==='y'?s:0)+b.sy/2,b.z);b.dx=b.m.position.x-ox;b.dy=b.m.position.y-oy;b.x=b.m.position.x;b.y=b.m.position.y-b.sy/2}
  for(const b of W.vn){const q=(t+b.ph)%4200;b.on=q<2900;b.m.visible=b.on;b.m.material.opacity=q>2100?.45+.4*Math.abs(Math.sin(q/70)):1}}
/* ---------- 몸 (나와 봇이 같이 씀) ---------- */
const HW=.36,HT=1.62;const body=()=>({x:0,y:0,z:0,vx:0,vy:0,vz:0,yaw:0,gnd:false,air:0,on:null,em:0})
const hitB=(p,b)=>Math.abs(p.x-b.x)<b.sx/2+HW&&Math.abs(p.z-b.z)<b.sz/2+HW&&p.y<b.y+b.sy&&p.y+HT>b.y
function step(p,mx,mz,jump,dt){const ev={}
  const sp=p.slow?3:6.6,k=p.gnd?14:7;p.vx+=(mx*sp-p.vx)*Math.min(1,k*dt);p.vz+=(mz*sp-p.vz)*Math.min(1,k*dt);p.vy=Math.max(-28,p.vy-30*dt);p.air=p.gnd?0:p.air+dt
  if(jump&&p.air<.11&&p.vy<=1){p.vy=11.6;p.air=1;p.on=null;ev.jump=1}
  p.x+=p.vx*dt;near(p.x,p.y,p.z,b=>{if(hitB(p,b)&&b.t!=='k'){if(p.gnd&&b.y+b.sy-p.y<.36&&b.t!=='m'){p.y=b.y+b.sy+.001}else{p.x=p.x<b.x?b.x-b.sx/2-HW-.001:b.x+b.sx/2+HW+.001;p.vx=0;ev.wall=1}}})
  p.z+=p.vz*dt;near(p.x,p.y,p.z,b=>{if(hitB(p,b)&&b.t!=='k'){if(p.gnd&&b.y+b.sy-p.y<.36&&b.t!=='m'){p.y=b.y+b.sy+.001}else{p.z=p.z<b.z?b.z-b.sz/2-HW-.001:b.z+b.sz/2+HW+.001;p.vz=0;ev.wall=1}}})
  const was=p.gnd;p.gnd=false;p.on=null;p.y+=p.vy*dt-(was&&p.vy<=0?.02:0);near(p.x,p.y,p.z,b=>{if(!hitB(p,b))return;if(b.t==='k'){ev.die=1;return}if(p.vy<=0&&p.y>b.y+b.sy-1){p.y=b.y+b.sy;p.vy=0;p.gnd=true;p.on=b;if(b.t==='b'){p.vy=19;p.gnd=false;p.air=1;p.on=null;ev.bounce=1}else if(b.t==='c'||b.t==='f')ev.cp=b}else if(p.vy>0&&p.y<b.y){p.y=b.y-HT-.001;p.vy=0}})
  if(W.half){p.x=clamp(p.x,-W.half-5,W.half+5);p.z=clamp(p.z,-W.half-5,W.half+5)}if(p.y<(W.kill<-5&&p.floor!=null?p.floor-13:W.kill))ev.die=1;return ev}
/* ---------- 놀이 상태 ---------- */
let G=null,ME=null,me=body(),mine=null,cam0={yaw:0,pit:.42,d:7.5},others=new Map,room=null,bots=[],run=false
const myId=()=>ME?ME.id:'me',roster=()=>room?room.members.map(m=>m.id).sort():['me',...bots.map(b=>b.id)],leader=()=>roster()[0]===myId()
const nickOf=id=>id===myId()?(ME?ME.nick:'나'):room?(room.members.find(m=>m.id===id)||{}).nick||'친구':(bots.find(b=>b.id===id)||{}).nick||'친구'
function enterWorld(k){if(W){SC.remove(W.g);W.g.traverse(o=>{if(o.isInstancedMesh)o.dispose()})}for(const o of others.values())drop(o.g);others.clear();for(const b of bots)drop(b.g);bots=[];G={k,cp:0,t0:Date.now(),got:0,rd:-1,taken:new Set,coins:[],it:null,itAt:0,itMs:0,scores:{},done:false,shown:-1,hold:0,askAt:0,synced:!room||room.members.length<2}
  W=mkWorld(k);for(const b of W.mv){b.bx=b.x;b.by=b.y}mine&&drop(mine);mine=avatar(P.look);SC.add(mine);spawn();cam0.yaw=0
  if(!room){off=0;if(k==='coin'||k==='tag'){off=-(Date.now()%RL(k));const nm=['토리','몽이','단추'];for(let i=0;i<3;i++){const b=Object.assign(body(),{id:'bot'+i,nick:nm[i]+' 봇',got:0,itMs:0,look:{c:[11,9,4][i],s:[2,5,8][i],p:[1,10,7][i],f:i%3,h:[1,3,2][i]},think:0,tx:0,tz:0});b.x=(i-1)*4;b.y=1;b.z=-9;b.g=avatar(b.look);tagName(b.g,b.nick);SC.add(b.g);bots.push(b)}}}
  if(k==='build'&&(!room||room.owner===myId()&&G.synced)){for(const[q,c]of LS.g('town',[]))W.vox.set(q,c);voxDraw()}
  $('bld').hidden=k!=='build';$('board').hidden=true;hud();if(room)send({e:'hi'})}
const tagName=(g,n)=>{const s=label(n);s.position.y=2.35+(0);g.add(s);g.userData.nm=s}
function spawn(){const c=W.cps[G.cp];const s=c?[c.x,c.y+.1,c.z]:W.spawn;Object.assign(me,{x:s[0]+(Math.random()-.5)*2,y:s[1],z:s[2]+(Math.random()-.5)*2,vx:0,vy:0,vz:0,gnd:false,on:null,yaw:Math.PI,floor:c?c.y:null})}
function die(){SFX.die();toast('다시 도전!');spawn()}
const RL=k=>k==='coin'?105e3:132e3,PL=k=>k==='coin'?90e3:120e3
function topAt(x,z){let y=0;near(x,0,z,b=>{if(Math.abs(b.x-x)<b.sx/2+.3&&Math.abs(b.z-z)<b.sz/2+.3)y=Math.max(y,b.y+b.sy)});return y}
const coinG=new CylinderGeometry(.34,.34,.1,18);coinG.rotateX(Math.PI/2);const coinM=new MeshLambertMaterial({color:0xffc928,emissive:0x6b4a00})
function round(){const t=T(),L=RL(G.k),k=Math.floor(t/L),q=t%L,play=q<PL(G.k);if(k!==G.rd){G.rd=k;G.got=0;G.itMs=0;G.it=null;G.itAt=0;G.taken.clear();G.scores={};for(const b of bots){b.got=0;b.itMs=0}if(!G.done0)G.done0=1;$('board').hidden=true
    if(G.k==='coin'){for(const c of G.coins)W.g.remove(c.m);G.coins=[];const r=rngOf(hash((room?room.id:'solo')+k));for(let i=0;i<60;i++){const x=(r()-.5)*40,z=(r()-.5)*40,m=new Mesh(coinG,coinM);m.position.set(x,topAt(x,z)+.75,z);m.castShadow=true;W.g.add(m);G.coins.push({x,y:m.position.y,z,m})}}}
  G.play=play;G.left=Math.max(0,Math.ceil((play?PL(G.k)-q:L-q)/1000))
  if(!play&&G.shown!==k){G.shown=k;G.doneAt=performance.now();setTimeout(()=>G&&G.shown===k&&result(k),700)}
  if(G.k==='tag'&&play){const ids=roster();if((!G.it||!ids.includes(G.it))&&leader()&&ids.length>1&&q>1500)setIt(ids[Math.floor(Math.random()*ids.length)],true)
    if(room&&!G.it&&!leader()&&q>5000&&performance.now()-G.askAt>4000){G.askAt=performance.now();send({e:'hi'})}}}
function scoreOf(id){if(id===myId())return G.k==='coin'?G.got:Math.round(G.itMs/1000);const b=bots.find(b=>b.id===id);if(b)return G.k==='coin'?b.got:Math.round(b.itMs/1000);return G.scores[id]||0}
const ranks=()=>roster().map(id=>({id,n:nickOf(id),s:scoreOf(id)})).sort((a,b)=>G.k==='coin'?b.s-a.s:a.s-b.s)
function result(k){const r=ranks(),win=r.length>1&&r[0].id===myId()&&(G.k==='tag'||r[0].s>0);if(win){earn(20);SFX.win()}$('board').innerHTML=`<b>${WORLDS[G.k].e} ${G.k==='coin'?'코인 모으기':'술래잡기'} 결과</b>`+r.map((x,i)=>`<div class="${x.id===myId()?'my':''}"><span>${['🥇','🥈','🥉'][i]||i+1+'위'} ${esc(x.n)}</span><span>${G.k==='coin'?x.s+'개':'술래 '+x.s+'초'}</span></div>`).join('')+`<small>${win?'1등! 🪙 20개를 받았어요. ':''}잠시 뒤 다음 판이 시작돼요</small>`;$('board').hidden=false}
function setIt(id,cast){G.it=id;G.itAt=T();if(cast&&room)send({e:'t',it:id,at:G.itAt,k:G.rd});say(id===myId()?'내가 술래예요! 친구를 잡으세요':nickOf(id)+'님이 술래예요');SFX.tag();for(const b of bots)b.slow=0}
function take(i,by,cast){if(G.taken.has(i)||!G.coins[i])return;G.taken.add(i);W.g.remove(G.coins[i].m);if(by===myId()){G.got++;earn(1);SFX.coin();if(cast&&room)send({e:'c',i,k:G.rd})}}
/* ---------- 봇 ---------- */
function botStep(b,dt){b.think-=dt;let run=G.play!==false;if(G.k==='coin'){if(b.think<=0){b.think=.7+Math.random()*.6;let best=1e9;G.coins.forEach((c,i)=>{if(G.taken.has(i)||c.y-b.y>2.2)return;const d=Math.hypot(c.x-b.x,c.z-b.z)+Math.random()*5;if(d<best){best=d;b.tx=c.x;b.tz=c.z}})}}
  else{const it=G.it===b.id;if(b.think<=0){b.think=it?.25:.5;const all=[{id:'me',x:me.x,z:me.z},...bots.filter(o=>o!==b)];if(it){const t=all.sort((p,q)=>Math.hypot(p.x-b.x,p.z-b.z)-Math.hypot(q.x-b.x,q.z-b.z))[0];b.tx=t.x;b.tz=t.z}else{const t=all.find(o=>o.id===G.it);let bx=0,bs=-1;for(let i=0;i<8;i++){const x=clamp(b.x+(Math.random()-.5)*22,-17,17),z=clamp(b.z+(Math.random()-.5)*22,-17,17),s=t?Math.hypot(x-t.x,z-t.z):Math.random();if(s>bs){bs=s;b.tx=x;b.tz=z}}}}if(it&&T()-G.itAt<2500)run=false}
  let dx=b.tx-b.x,dz=b.tz-b.z,d=Math.hypot(dx,dz)||1,sp=run&&d>.5?.74:0;const e=step(b,dx/d*sp,dz/d*sp,b.jmp,dt);b.jmp=e.wall||Math.random()<.004;if(sp)b.yaw=Math.atan2(dx,dz);if(e.wall&&Math.random()<.02)b.think=0;if(e.die){b.x=0;b.y=2;b.z=8;b.vy=0}
  if(G.k==='coin'&&G.play)G.coins.forEach((c,i)=>{if(!G.taken.has(i)&&Math.hypot(c.x-b.x,c.y-b.y-.8,c.z-b.z)<1){take(i,b.id);b.got++}})
  if(G.k==='tag'&&G.play){if(G.it===b.id){b.itMs+=dt*1000;tryTag(b)}}}
function tryTag(p){if(T()-G.itAt<2500)return;const all=[{id:myId(),x:me.x,y:me.y,z:me.z},...bots,...[...others.entries()].map(([id,o])=>({id,x:o.g.position.x,y:o.g.position.y,z:o.g.position.z}))];for(const o of all)if(o.id!==G.it&&Math.hypot(o.x-p.x,o.z-p.z)<1.35&&Math.abs(o.y-p.y)<1.5){setIt(o.id,true);return}}
/* ---------- 조작 ---------- */
const K={},ctl={jx:0,jz:0,jump:false,joy:null,look:null};let mode=1,colr=2
const typing=()=>/INPUT|TEXTAREA/.test((document.activeElement||{}).tagName||'')
addEventListener('keydown',e=>{if(typing())return;K[e.code]=1;if(e.code==='Space')e.preventDefault();if(e.code==='Enter'&&run){e.preventDefault();chatOpen()}});addEventListener('keyup',e=>{K[e.code]=0});addEventListener('blur',()=>{for(const k in K)K[k]=0})
const joyUI=()=>{const j=ctl.joy;$('joy').hidden=!j;if(j){$('joy').style.transform=`translate(${j.x0-55}px,${j.y0-55}px)`;$('nub').style.transform=`translate(${ctl.jx*36}px,${ctl.jz*36}px)`}}
cv.addEventListener('pointerdown',e=>{if(!run)return;try{cv.setPointerCapture(e.pointerId)}catch{}if(typing())document.activeElement.blur();if(e.pointerType!=='mouse'&&e.clientX<innerWidth*.45&&!ctl.joy)ctl.joy={id:e.pointerId,x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,t:Date.now()};else ctl.look={id:e.pointerId,x:e.clientX,y:e.clientY,sx:e.clientX,sy:e.clientY,t:Date.now(),b:e.button};joyUI()})
cv.addEventListener('pointermove',e=>{const j=ctl.joy,l=ctl.look;if(j&&j.id===e.pointerId){let dx=(e.clientX-j.x0)/46,dy=(e.clientY-j.y0)/46,m=Math.hypot(dx,dy);if(m>1){dx/=m;dy/=m}j.mv=j.mv||m>.2;ctl.jx=dx;ctl.jz=dy;joyUI()}else if(l&&l.id===e.pointerId){cam0.yaw-=(e.clientX-l.x)*.0062;cam0.pit=clamp(cam0.pit+(e.clientY-l.y)*.005,-.25,1.35);l.x=e.clientX;l.y=e.clientY}})
const up=e=>{const j=ctl.joy,l=ctl.look;if(j&&j.id===e.pointerId){if(!j.mv&&Date.now()-j.t<300)tap(e,0);ctl.joy=null;ctl.jx=ctl.jz=0;joyUI()}if(l&&l.id===e.pointerId){if(Math.hypot(e.clientX-l.sx,e.clientY-l.sy)<9&&Date.now()-l.t<350)tap(e,l.b);ctl.look=null}};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',e=>{ctl.joy=ctl.look=null;ctl.jx=ctl.jz=0;joyUI()});cv.addEventListener('contextmenu',e=>e.preventDefault())
cv.addEventListener('wheel',e=>{cam0.d=clamp(cam0.d+e.deltaY*.006,3,14)},{passive:true})
const jb=$('jump');jb.addEventListener('pointerdown',e=>{e.preventDefault();ctl.jump=true;jb.classList.add('on')});for(const v of['pointerup','pointercancel','pointerleave'])jb.addEventListener(v,()=>{ctl.jump=false;jb.classList.remove('on')})
const RC=new Raycaster
function tap(e,btn){if(!G||G.k!=='build')return;if(!G.synced)return toast('마을을 불러오는 중이에요…');RC.setFromCamera(new Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam);const h=RC.intersectObjects(W.vm.count?[W.im,W.vm]:[W.im]).find(x=>x.distance>2);if(!h||h.distance>40)return;const n=h.face.normal,del=btn===2||mode===2,p=h.point.clone().addScaledVector(n,del?-.02:.02),x=Math.floor(p.x),y=Math.floor(p.y),z=Math.floor(p.z)
  if(del){if(W.vox.has(x+','+y+','+z)){vset(x,y,z,-1,1)}}else{if(!voxOK(x,y,z))return toast('여기에는 놓을 수 없어요');if(W.vox.size>=1200)return toast('블록은 1,200개까지 놓을 수 있어요');if(Math.abs(x+.5-me.x)<.5+HW&&Math.abs(z+.5-me.z)<.5+HW&&y<me.y+HT&&y+1>me.y+.05)return toast('내가 서 있는 자리예요');vset(x,y,z,colr,1)}}
let townT=0;function vset(x,y,z,c,cast){if(!W.vox||!voxOK(x,y,z)||!(c>=-1&&c<PAL.length))return;const k=x+','+y+','+z;if(c<0)W.vox.delete(k);else if(W.vox.size<1200)W.vox.set(k,c|0);voxDraw();c<0?SFX.del():SFX.put();if(cast&&room)send({e:'b',x,y,z,c});if(!room||room.owner===myId()){clearTimeout(townT);townT=setTimeout(()=>W&&W.vox&&LS.s('town',[...W.vox]),800)}}
/* ---------- 화면 반복 ---------- */
let last=0,acc=0,slowN=0,lastHud=0,bub=[];const v3=new Vector3
function frame(now){requestAnimationFrame(frame);if(!vis)return;const dt=Math.min(.1,(now-last)/1000||0);last=now;if(run&&G)game(dt,now);else lobby(dt);R.render(SC,cam)
  if(run){slowN=dt>.036?slowN+1:Math.max(0,slowN-.5);if(slowN>70){slowN=0;if(R.shadowMap.enabled&&sun.castShadow)sun.castShadow=false;else if(pr>1){pr=Math.max(1,pr*.75);size()}}}}
function game(dt,now){animWorld();if(G.k==='coin'||G.k==='tag')round()
  let ix=ctl.jx+((K.KeyD||K.ArrowRight)?1:0)-((K.KeyA||K.ArrowLeft)?1:0),iz=ctl.jz+((K.KeyS||K.ArrowDown)?1:0)-((K.KeyW||K.ArrowUp)?1:0);const m=Math.hypot(ix,iz);if(m>1){ix/=m;iz/=m}if(K.KeyQ)cam0.yaw+=dt*2;if(K.KeyE)cam0.yaw-=dt*2
  const c=Math.cos(cam0.yaw),s=Math.sin(cam0.yaw);let mx=ix*c+iz*s,mz=-ix*s+iz*c;if(G.k==='tag'&&G.it===myId()&&T()-G.itAt<2500)mx=mz=0
  if(me.on&&me.on.t==='m'){me.x+=me.on.dx;me.y+=me.on.dy}
  acc+=dt;let ev={};while(acc>=1/60){const e=step(me,mx,mz,ctl.jump||K.Space,1/60);Object.assign(ev,e);for(const b of bots)botStep(b,1/60);acc-=1/60;if(e.die)break}
  if(ev.jump)SFX.jump();if(ev.bounce)beep(200,.25,'sine',.1,700);if(m>.1){me.yaw=Math.atan2(mx,mz);me.em=0}if(ev.die)die()
  if(ev.cp&&ev.cp.n>G.cp){G.cp=ev.cp.n;me.floor=ev.cp.y+ev.cp.sy;if(ev.cp.t==='f'){const ms=Date.now()-G.t0,b=!P.best||ms<P.best;if(b)P.best=ms;earn(50);SFX.win();say(`🏁 완주! ${tm(ms)}${b?' · 내 최고 기록':''} · 🪙 50`);if(room)send({e:'f',ms})}else{SFX.cp();say(`🚩 ${G.cp}번째 깃발! 떨어지면 여기서 시작해요`)}hud()}
  if(G.k==='coin'){for(let i=0;i<G.coins.length;i++){const q=G.coins[i];if(G.taken.has(i))continue;q.m.rotation.y=now/500+i;if(G.play&&Math.hypot(q.x-me.x,q.y-me.y-.8,q.z-me.z)<1.05)take(i,myId(),1)}}
  if(G.k==='tag'&&G.play&&G.it===myId()){G.itMs+=dt*1000;tryTag(me)}
  mine.position.set(me.x,me.y,me.z);turn(mine,me.yaw,dt);pose(mine,dt,Math.hypot(me.vx,me.vz),!me.gnd&&me.air>.09,me.em);for(const b of bots){b.g.position.set(b.x,b.y,b.z);turn(b.g,b.yaw,dt);pose(b.g,dt,Math.hypot(b.vx,b.vz),!b.gnd&&b.air>.09,0)}
  for(const[id,o]of others){const k=Math.min(1,dt*9),px=o.g.position,tx=o.x+o.vx*Math.min(.35,(now-o.at)/1000),tz=o.z+o.vz*Math.min(.35,(now-o.at)/1000);const d=Math.hypot(tx-px.x,o.y-px.y,tz-px.z);if(d>9)px.set(o.x,o.y,o.z);else{px.x+=(tx-px.x)*k;px.y+=(o.y-px.y)*Math.min(1,dt*13);px.z+=(tz-px.z)*k}turn(o.g,o.r,dt);pose(o.g,dt,Math.hypot(o.vx,o.vz),o.a&1,o.a>>1)}
  marks();const h=me.y+1.5,cp=Math.cos(cam0.pit);let d=cam0.d;const dx=s*cp,dy=Math.sin(cam0.pit),dz=c*cp;for(let i=1;i<=12;i++){const q=d*i/12,x=me.x+dx*q,y=h+dy*q,z=me.z+dz*q;let bad=y<W.kill+.3;near(x,y,z,b=>{if(b.t!=='k'&&Math.abs(x-b.x)<b.sx/2+.15&&Math.abs(z-b.z)<b.sz/2+.15&&y>b.y-.15&&y<b.y+b.sy+.15)return bad=true});if(bad){d=Math.max(1.3,q-d/12);break}}
  G.cd=G.cd?G.cd+(d-G.cd)*Math.min(1,dt*(d<G.cd?20:4)):d;cam.position.set(me.x+dx*G.cd,h+dy*G.cd,me.z+dz*G.cd);cam.lookAt(me.x,h,me.z);sun.position.set(me.x+14,me.y+32,me.z+10);sun.target.position.set(me.x,me.y,me.z)
  bub=bub.filter(b=>{if(now>b.end||!b.g.parent){drop(b.s);return false}return true});if(now-lastHud>250){lastHud=now;hud()}if(room)netTick(now)}
const turn=(g,y,dt)=>{let d=(y-g.rotation.y+Math.PI)%(Math.PI*2);if(d<0)d+=Math.PI*2;g.rotation.y+=(d-Math.PI)*Math.min(1,dt*13)}
const itMark=new Mesh(new ConeGeometry(.3,.6,4),new MeshBasicMaterial({color:0xff2d2d}));itMark.rotation.x=Math.PI
function marks(){const g=G.k==='tag'&&G.play&&G.it?(G.it===myId()?mine:(others.get(G.it)||bots.find(b=>b.id===G.it)||{}).g):null;if(!g){SC.remove(itMark);return}SC.add(itMark);itMark.position.set(g.position.x,g.position.y+3.1+Math.sin(performance.now()/150)*.12,g.position.z);itMark.rotation.y=performance.now()/300}
let lob=null;function lobby(dt){if(!lob){lob=avatar(P.look);SC.add(lob)}const t=performance.now()/1000;lob.position.set(0,0,0);lob.rotation.y=Math.sin(t*.7)*.55;pose(lob,dt,0,false,Math.floor(t/3)%3===1?1:0);const wide=innerWidth>innerHeight&&innerWidth>700;cam.position.set(wide?1.7:0,1.35,wide?5.4:6.6);cam.lookAt(wide?1.7:0,wide?1:-.85,0);sun.position.set(4,9,8);sun.target.position.set(0,0,0)}
/* ---------- 글자 안내 ---------- */
const tm=ms=>`${Math.floor(ms/60000)}:${String(Math.floor(ms/1000)%60).padStart(2,'0')}.${Math.floor(ms/100)%10}`
let tT=0;function toast(m){const e=$('toast');e.textContent=m;e.classList.add('on');clearTimeout(tT);tT=setTimeout(()=>e.classList.remove('on'),2200)}
function log(h){const d=document.createElement('div');d.innerHTML=h;$('log').append(d);while($('log').children.length>5)$('log').firstChild.remove();setTimeout(()=>d.remove(),9000)}const say=m=>log(`<i>${esc(m)}</i>`)
function bubble(id,t){const g=id===myId()?mine:(others.get(id)||{}).g;if(!g)return;bub.filter(b=>b.g===g).forEach(b=>b.end=0);const s=label(t.length>22?t.slice(0,21)+'…':t,{bg:'#fff',fg:'#1d2333',big:1});s.position.y=2.85;g.add(s);bub.push({g,s,end:performance.now()+5000})}
function chat(t){t=String(t).replace(/\s+/g,' ').trim().slice(0,60);if(!t)return;log(`<b>나</b> ${esc(t)}`);bubble(myId(),t);if(room)send({e:'m',t});else say('지금은 혼자 하는 중이라 나만 보여요')}
const chatOpen=()=>{$('chat').hidden=false;$('ci').focus()};$('chat').onsubmit=e=>{e.preventDefault();chat($('ci').value);$('ci').value='';$('ci').blur();$('chat').hidden=true}
function hud(){if(!G)return;$('hw').textContent=`${room&&net.st!=='on'?net.st==='relay'?'🐢 ':'🔄 ':''}${WORLDS[G.k].n}${room?` · ${room.code}`:''}`;$('hc').textContent=P.coin;$('hp').textContent=room?room.members.length:1
  let t='';if(G.k==='tower')t=`🚩 ${G.cp}/10 · ⏱ ${tm(Date.now()-G.t0)}`;else if(G.k==='build')t=`🧱 ${W.vox.size}/1200`;else if(G.play===false)t=`다음 판까지 ${G.left}초`;else t=G.k==='coin'?`🪙 ${G.got} · ⏱ ${G.left||0}초`:`${G.it===myId()?'🔴 내가 술래!':G.it?'🏃 도망쳐요!':'준비…'} · ⏱ ${G.left||0}초`;$('hs').textContent=t
  $('rk').innerHTML=(G.k==='coin'||G.k==='tag')&&G.play!==false&&roster().length>1?ranks().slice(0,4).map((x,i)=>`<div class="${x.id===myId()?'my':''}">${i+1}. ${esc(x.n)} <b>${x.s}${G.k==='tag'?'초':''}</b></div>`).join(''):''}
/* ---------- 같이 하기: 서버 연결 ---------- */
const net={ws:null,st:'off',ref:1,q:[],since:-1,last:0,beat:0,fail:0,hb:0,busy:0,tries:0};let lookDirty=false
const rpc=(f,a)=>N?N.rpc(f,a||{}):Promise.reject(Object.assign(new Error('x'),{code:'offline'}))
const EM={not_member:'해피톡에 가입하면 같이 할 수 있어요',auth:'해피톡에 다시 로그인해 주세요',offline:'인터넷 연결을 확인해 주세요',no_room:'그 방을 찾을 수 없어요. 이미 끝났을 수 있어요',full:'방이 꽉 찼어요 (최대 8명)',friend:'해피톡 친구에게만 보낼 수 있어요',host:'방장만 바꿀 수 있어요',out:'방에서 나와 있어요',far:'같은 방에 있을 때만 보낼 수 있어요'},emsg=c=>EM[c]||'잘 안 됐어요. 잠시 뒤 다시 해 주세요'
const ask=async(f,a)=>{try{const r=await rpc(f,a);if(r&&r.ok===false){toast(emsg(r.err));return null}return r||{ok:true}}catch(e){toast(emsg(e.code));return null}}
function wsOpen(){if(!room||!N)return;wsClose();net.st='wait';const rid=room.id,me0=++net.tries,to=setTimeout(()=>{if(net.tries===me0&&net.st==='wait')relayOn()},7000);N.conn().then(c=>{if(!room||room.id!==rid||net.tries!==me0)return;const ws=net.ws=new WebSocket(c.url.replace(/^http/,'ws')+'/realtime/v1/websocket?apikey='+encodeURIComponent(c.key)+'&vsn=1.0.0'),tp='realtime:blk:'+rid
    ws.onopen=()=>{const r=String(net.ref++);net.jr=r;ws.send(JSON.stringify({topic:tp,event:'phx_join',ref:r,join_ref:r,payload:{config:{broadcast:{ack:false,self:false},presence:{enabled:false,key:''},postgres_changes:[],private:true},access_token:c.token}}))}
    ws.onmessage=e=>{if(net.ws!==ws)return;let m;try{m=JSON.parse(e.data)}catch{return}if(m.topic!==tp)return;if(m.event==='phx_reply'&&m.ref===net.jr){clearTimeout(to);if(m.payload&&m.payload.status==='ok'){net.st=room.relay?'relay':'on';net.fail=0;send({e:'hi'})}else{net.why=JSON.stringify(m.payload).slice(0,200);relayOn()}}else if(m.event==='broadcast'&&m.payload&&m.payload.payload)recv(m.payload.payload);else if(m.event==='phx_error'||m.event==='phx_close')ws.close()}
    ws.onclose=ws.onerror=()=>{if(net.ws!==ws)return;net.ws=null;clearTimeout(to);if(!room)return;net.fail++;if(net.fail>2||net.st==='wait')relayOn();else{net.st='wait';setTimeout(()=>room&&!net.ws&&net.st==='wait'&&wsOpen(),1200)}}}).catch(()=>{clearTimeout(to);relayOn()})}
function wsClose(){const w=net.ws;net.ws=null;if(w)try{w.close()}catch{}}
function relayOn(){if(!room||net.st==='relay')return;net.st='relay';net.mineRelay=true;net.since=-1;net.q=[];net.beat=0;wsClose()}
function send(m){if(!room||!ME)return;m.id=ME.id;m.w=G?G.k:room.world;if(net.st==='relay'){if(m.e==='s')net.q=net.q.filter(x=>x.e!=='s');net.q.push(m);if(net.q.length>40)net.q.shift();return}if(net.st==='on'&&net.ws&&net.ws.readyState===1)net.ws.send(JSON.stringify({topic:'realtime:blk:'+room.id,event:'broadcast',ref:String(net.ref++),join_ref:net.jr,payload:{type:'broadcast',event:'g',payload:m}}))}
function other(id){let o=others.get(id);if(o)return o;const m=room.members.find(x=>x.id===id);if(!m)return null;o={g:avatar(Object.assign({c:11,s:2,p:1,f:0,h:0},cleanLook(m.look))),x:0,y:0,z:0,vx:0,vz:0,r:0,a:0,at:performance.now(),lk:JSON.stringify(m.look)};tagName(o.g,m.nick);o.fresh=true;o.g.visible=false;SC.add(o.g);others.set(id,o);return o}
const cleanLook=l=>{const o={};if(l&&typeof l==='object')for(const[k,n]of[['c',12],['s',12],['p',12],['f',6],['h',8]])if(Number.isInteger(l[k])&&l[k]>=0&&l[k]<n)o[k]=l[k];return o}
const num=(...a)=>a.every(x=>typeof x==='number'&&isFinite(x)&&Math.abs(x)<5000)
function recv(m){if(!room||!G||!m||m.id===ME.id||typeof m.id!=='string')return;const mem=room.members.find(x=>x.id===m.id);if(!mem){net.beat=0;return}if(m.w!==G.k&&m.e!=='m'&&m.e!=='w')return
  if(m.e==='s'){if(!Array.isArray(m.p)||!num(...m.p,m.r))return;const o=other(m.id),now=performance.now();if(o.fresh){o.fresh=false;o.g.visible=true;o.g.position.set(m.p[0],m.p[1],m.p[2])}o.x=m.p[0];o.y=m.p[1];o.z=m.p[2];o.vx=clamp(+m.p[3]||0,-9,9);o.vz=clamp(+m.p[4]||0,-9,9);o.r=m.r;o.a=m.a&15;o.at=now;if(Number.isInteger(m.k)&&m.rd===G.rd)G.scores[m.id]=clamp(m.k,0,999)}
  else if(m.e==='m'){if(mem.mute)return;const t=String(m.t||'').slice(0,60);log(`<b>${esc(mem.nick)}</b> ${esc(t)}`);bubble(m.id,t);SFX.msg()}
  else if(m.e==='c'){if(m.k===G.rd&&Number.isInteger(m.i))take(m.i,m.id)}
  else if(m.e==='t'){if(G.k==='tag'&&m.k===G.rd&&num(0)&&typeof m.at==='number'&&m.at>=G.itAt&&roster().includes(m.it)){const same=G.it===m.it;G.it=m.it;G.itAt=m.at;if(!same){say(m.it===myId()?'내가 술래예요! 친구를 잡으세요':nickOf(m.it)+'님이 술래예요');SFX.tag()}}}
  else if(m.e==='b'){if(G.k==='build')vset(m.x,m.y,m.z,m.c)}
  else if(m.e==='f'){say(`🏁 ${mem.nick}님 완주! ${tm(clamp(+m.ms||0,0,36e5))}`);SFX.cp()}
  else if(m.e==='w')net.beat=0
  else if(m.e==='hi'){net.sNow=1;const ids=roster().filter(x=>x!==m.id);if(G.synced&&ids[0]===ME.id||G.synced&&room.members.length===2)send({e:'y',to:m.id,rd:G.rd,tk:[...G.taken],it:G.it,at:G.itAt,v:G.k==='build'?[...W.vox].map(([k,c])=>k+','+c).join(';'):undefined})}
  else if(m.e==='y'&&m.to===ME.id&&!(G.synced&&G.k==='build')){G.synced=true;if(G.k==='coin'&&m.rd===G.rd&&Array.isArray(m.tk))for(const i of m.tk)take(i,m.id);if(G.k==='tag'&&m.rd===G.rd&&m.it&&m.at>=G.itAt&&roster().includes(m.it)){G.it=m.it;G.itAt=m.at}if(G.k==='build'&&typeof m.v==='string'){W.vox.clear();for(const q of m.v.split(';').slice(0,1200)){const[x,y,z,c]=q.split(',').map(Number);if(voxOK(x,y,z)&&c>=0&&c<PAL.length)W.vox.set(x+','+y+','+z,c)}voxDraw()}}}
/* 사람 수가 늘면 보내는 횟수를 줄여 무료 한도 안에서 움직임을 부드럽게 유지 */
function netTick(now){const n=room.members.length,mv=Math.hypot(me.vx,me.vz)>.2||!me.gnd||me.em!==net.lem,gap=net.st==='relay'?600:clamp(n*n*12,100,700);if(now-net.last>(mv?gap:1800)||net.sNow&&now-net.last>150||net.wasMv&&!mv&&now-net.last>100){net.last=now;net.sNow=0;net.wasMv=mv;net.lem=me.em;const f=v=>Math.round(v*100)/100;if(n>1)send({e:'s',p:[f(me.x),f(me.y),f(me.z),f(me.vx),f(me.vz)],r:f(me.yaw),a:(!me.gnd&&me.air>.09?1:0)|me.em<<1,k:scoreOf(ME.id),rd:G.rd})}
  if(now-net.beat>6000||net.beat===0){net.beat=now;beat()}if(net.st==='relay'&&!net.busy&&now-(net.rl||0)>650){net.rl=now;relay()}
  if(!G.synced&&(net.st==='on'||net.st==='relay')&&now-(G.hi||0)>1500){G.hi=now;send({e:'hi'})}
  if(!G.synced&&now-(G.sy=G.sy||now)>12000){G.synced=true;if(G.k==='build'&&room.owner===ME.id&&!W.vox.size){for(const[q,c]of LS.g('town',[]))W.vox.set(q,c);voxDraw()}}}
async function relay(){net.busy=1;const q=net.q;net.q=[];const rid=room.id;try{const r=await rpc('blk_relay',{p_room:rid,p_since:net.since,p_msgs:q});if(room&&room.id===rid&&r&&r.ok){const was=net.since;net.since=r.since;if(was<0)send({e:'hi'});for(const m of r.msgs)recv(m)}}catch{net.q=q.filter(m=>m.e!=='s').concat(net.q).slice(-40)}net.busy=0}
async function beat(){const rid=room.id;try{const r=await rpc('blk_beat',{p_room:rid,p_look:lookDirty?P.look:null,p_relay:!!net.mineRelay});lookDirty=false;if(!room||room.id!==rid)return;if(r.ok)setRoom(r);else rejoin()}catch(e){if(e.code==='auth'||e.code==='not_member'){leave();toast(emsg(e.code))}}}
let rj=0;async function rejoin(){if(rj||!room)return;rj=1;const c=room.code;try{const r=await rpc('blk_enter',{p_mode:'code',p_code:c,p_look:P.look});if(r.ok)joined(r);else{leave();toast('방이 끝났어요')}}catch{net.beat=performance.now()}rj=0}
function setRoom(r){const old=room;room=r;off=Math.abs(r.now-Date.now()-off)>400?r.now-Date.now():off;const ids=new Set(r.members.map(m=>m.id));for(const[id,o]of others){const m=r.members.find(x=>x.id===id);if(!m){drop(o.g);others.delete(id)}else if(JSON.stringify(m.look)!==o.lk){const p=o.g.position.clone();drop(o.g);others.delete(id);const q=other(id);Object.assign(q,{x:o.x,y:o.y,z:o.z,r:o.r,at:o.at,fresh:false});q.g.visible=true;q.g.position.copy(p)}}
  if(old&&old.id===r.id){for(const m of r.members)if(!old.members.some(x=>x.id===m.id)){say(`👋 ${m.nick}님이 들어왔어요`);net.sNow=1}for(const m of old.members)if(!ids.has(m.id))say(`${m.nick}님이 나갔어요`);if(G&&r.world!==G.k){say(`방장이 ${WORLDS[r.world].n}(으)로 바꿨어요`);enterWorld(r.world)}if(old.host!==r.host&&r.host===ME.id)say('이제 내가 방장이에요');for(const q of r.reqs)if(!old.reqs.some(x=>x.id===q.id)){say(`💌 ${q.nick}님이 친구 요청을 보냈어요. 👥을 눌러 확인하세요`);SFX.msg()}}
  if(r.relay&&net.st==='on'){net.st='relay';net.since=-1;net.q=[]}else if(!r.relay&&net.st==='relay'&&!net.mineRelay){net.st=net.ws&&net.ws.readyState===1?'on':'wait';if(net.st==='wait')wsOpen()}
  $('dot').hidden=!r.reqs.length;if(!$('ppl').hidden)people()}
function joined(r){Object.assign(net,{fail:0,mineRelay:false,q:[],since:-1,beat:performance.now()});room=null;setRoom(r);start(r.world);wsOpen()}
async function enter(mode,a){if(!ME&&!await login())return;busy(true);const r=await ask('blk_enter',Object.assign({p_mode:mode,p_look:P.look},a));busy(false);if(r)joined(r)}
function start(k){run=true;if(lob){drop(lob);lob=null}document.body.className='play';closeSheets();enterWorld(k);if(!LS.g('tip')){LS.s('tip',1);toast(matchMedia('(pointer:coarse)').matches?'왼쪽을 끌어 움직이고, 오른쪽을 끌어 둘러봐요':'WASD로 움직이고, 스페이스로 점프, 마우스를 끌어 둘러봐요')}}
function leave(){if(room){rpc('blk_leave').catch(()=>{})}room=null;wsClose();net.st='off';run=false;if(W){SC.remove(W.g);W=null}SC.remove(itMark);for(const o of others.values())drop(o.g);others.clear();for(const b of bots)drop(b.g);bots=[];drop(mine);mine=null;G=null;off=0;SC.background.setHex(0x8ec5ff);SC.fog.color.setHex(0x8ec5ff);document.body.className='';$('log').textContent='';closeSheets();ui();home()}
async function login(){if(ME)return true;try{ME=N&&await N.me()}catch{}if(ME){ui();return true}sheet('login');return false}
/* ---------- 화면 (첫 화면, 친구, 꾸미기) ---------- */
const busy=b=>{$('busy').hidden=!b},SH=['go','fr','dr','login','ppl'];function closeSheets(){for(const s of SH)$(s).hidden=true;$('chat').hidden=true;$('emo').hidden=true}function sheet(s){closeSheets();$(s).hidden=false}
let H=null,pick='tower';function ui(){$('who').textContent=ME?ME.nick:'해피톡 로그인';$('coin').textContent=P.coin;$('wl').innerHTML=Object.entries(WORLDS).map(([k,w])=>`<button data-w="${k}" style="--c:#${w.sky.toString(16).padStart(6,'0')}"><span>${w.e}</span><b>${w.n}</b><small>${w.d}</small>${H&&H.rooms&&H.rooms[k]?`<em>${H.rooms[k]}명 노는 중</em>`:k==='tower'&&P.best?`<em>최고 ${tm(P.best)}</em>`:''}</button>`).join('');const n=H?H.reqs.length+H.inv.length:0;$('fdot').hidden=!n;$('fdot').textContent=n||''}
let hT=0;async function home(){clearTimeout(hT);if(run||!vis)return;if(!ME)try{ME=N&&await N.me()}catch{}if(ME)try{const o=H;H=await rpc('blk_home');for(const i of H.inv)if(!o||!o.inv.some(x=>x.id===i.id&&x.at===i.at)){toast(`${i.nick}님이 ${WORLDS[i.world].n}에 초대했어요. 친구 버튼을 눌러요`);SFX.msg()}if(!$('fr').hidden)friends()}catch{}ui();hT=setTimeout(home,8000)}
const reqH=q=>`<li><span>💌 ${esc(q.nick)}</span><span><button data-y="${q.id}">수락</button><button class="g" data-n="${q.id}">거절</button></span></li>`
function friends(){if(!H)return;$('frL').innerHTML=(H.inv.length?`<h4>받은 초대</h4><ul>${H.inv.map(i=>`<li><span>${WORLDS[i.world].e} ${esc(i.nick)} · ${WORLDS[i.world].n}</span><button data-r="${i.room}">들어가기</button></li>`).join('')}</ul>`:'')+(H.reqs.length?`<h4>받은 친구 요청</h4><ul>${H.reqs.map(reqH).join('')}</ul>`:'')+`<h4>해피톡 친구 ${H.friends.length}명</h4><ul>${H.friends.map(f=>`<li><span>${f.room?'🟢':'⚪'} ${esc(f.nick)}${f.room?` <small>${WORLDS[f.world].n} · ${f.n}명</small>`:''}</span>${f.room?`<button data-r="${f.room}">같이 하기</button>`:''}</li>`).join('')||'<li><span>아직 친구가 없어요. 친구 코드로 추가해 보세요</span></li>'}</ul>`;$('mycode').textContent=H.code}
function people(){if(!room)return;const h=room.host===ME.id;$('ppL').innerHTML=(room.reqs.length?`<h4>받은 친구 요청</h4><ul>${room.reqs.map(reqH).join('')}</ul>`:'')+`<h4>같이 노는 사람 ${room.members.length}/8 · 방 번호 <b>${room.code}</b></h4><ul>${room.members.map(m=>`<li><span>${m.id===room.host?'👑 ':''}${esc(m.nick)}${m.id===ME.id?' (나)':''}${m.mute?' <small>차단함</small>':''}</span>${m.id===ME.id?'':m.friend?'<small>친구 ✓</small>':sent.has(m.id)?'<small>요청 보냄</small>':`<button data-q="${m.id}">친구 추가</button>`}</li>`).join('')}</ul>`+(h?`<h4>맵 바꾸기 (방장)</h4><div class="mini">${Object.entries(WORLDS).map(([k,w])=>`<button data-c="${k}" ${k===room.world?'disabled':''}>${w.e} ${w.n}</button>`).join('')}</div>`:'')+`<h4>친구 초대</h4><ul id="iv">${inv()}</ul>`}
const sent=new Set,ivd=new Set,inv=()=>{const l=H?H.friends.filter(f=>!room.members.some(m=>m.id===f.id)):[];return l.map(f=>`<li><span>${esc(f.nick)}</span>${ivd.has(f.id)?'<small>초대함 ✓</small>':`<button data-i="${f.id}">초대</button>`}</li>`).join('')||'<li><span>초대할 친구가 없어요</span></li>'}
const on=(id,f)=>$(id).addEventListener('click',f);const D=(e,a)=>{const b=e.target.closest('[data-'+a+']');return b&&!b.disabled?b.dataset[a]:null}
on('wl',e=>{const w=D(e,'w');if(!w)return;pick=w;$('goT').textContent=WORLDS[w].e+' '+WORLDS[w].n;$('goD').textContent=WORLDS[w].d;$('solo').textContent=w==='coin'||w==='tag'?'🤖 봇이랑 혼자 하기':'🙂 혼자 하기';sheet('go')})
on('pub',()=>enter('pub',{p_world:pick}));on('priv',()=>enter('priv',{p_world:pick}));on('solo',()=>{room=null;start(pick)})
$('cf').onsubmit=e=>{e.preventDefault();const c=$('code').value.replace(/\D/g,'');if(c.length!==4)return toast('방 번호는 숫자 4자리예요');enter('code',{p_code:c})}
on('bF',async()=>{if(!await login())return;sheet('fr');$('frL').innerHTML='<p>불러오는 중이에요…</p>';await home()});on('bD',()=>{dress();sheet('dr')});on('who',()=>{if(!ME)login()})
const ans=async e=>{const y=D(e,'y'),n=D(e,'n');if(!y&&!n)return false;const r=await ask('blk_ans',{p_user:y||n,p_yes:!!y});if(r&&y){toast('친구가 됐어요! 🎉');SFX.cp()}if(room)net.beat=0;await home2();return true}
const home2=async()=>{try{H=await rpc('blk_home');if(!$('fr').hidden)friends();if(!$('ppl').hidden)people()}catch{}ui()}
$('frL').addEventListener('click',async e=>{if(await ans(e))return;const r=D(e,'r');if(r)enter('room',{p_room:r})})
$('ff').onsubmit=async e=>{e.preventDefault();const c=$('fc').value.trim();if(!c)return;const r=await ask('hm_friend_add',{p_code:c});if(!r)return;if(r.err)toast({none:'그런 친구 코드가 없어요',self:'내 코드예요',already:'이미 친구예요',slow:'너무 많이 해 봤어요. 조금 뒤에 다시 해 주세요'}[r.err]||emsg());else{toast(r.nick+'님과 친구가 됐어요! 🎉');SFX.cp();$('fc').value='';home2()}}
on('cc',async()=>{const c=$('mycode').textContent;try{await navigator.clipboard.writeText(c);toast('친구 코드를 복사했어요')}catch{toast('코드: '+c)}});on('lg',()=>N&&N.login?N.login():toast('해피뮤직 앱에서 열어 주세요'))
$('ppL').addEventListener('click',async e=>{if(await ans(e))return;let b;if(b=D(e,'q')){const r=await ask('blk_req',{p_user:b});if(r){sent.add(b);toast(r.st==='friend'?'친구가 됐어요! 🎉':'친구 요청을 보냈어요');if(r.st==='friend')net.beat=0;people()}}else if(b=D(e,'i')){const r=await ask('blk_invite',{p_user:b});if(r){ivd.add(b);setTimeout(()=>ivd.delete(b),60000);toast('해피톡으로 초대를 보냈어요');people()}}else if(b=D(e,'c')){const r=await ask('blk_world',{p_room:room.id,p_world:b});if(r){send({e:'w'});closeSheets();setRoom(r)}}})
function dress(){const sw=(k,t)=>`<h4>${t}</h4><div class="sw">${PAL.map((c,i)=>`<button data-l="${k}${i}" aria-label="${t} ${i+1}" class="${P.look[k]===i?'on':''}" style="background:#${c.toString(16).padStart(6,'0')}"></button>`).join('')}</div>`;$('drL').innerHTML=sw('c','피부')+sw('s','윗옷')+sw('p','바지')+`<h4>표정</h4><div class="mini">${FACES.map((f,i)=>`<button data-l="f${i}" class="${P.look.f===i?'on':''}">${f}</button>`).join('')}</div><h4>머리 장식</h4><div class="mini">${HATS.map(([n,c],i)=>`<button data-l="h${i}" class="${P.look.h===i?'on':''}">${n}${P.hats.includes(i)?'':` 🪙${c}`}</button>`).join('')}</div>`}
$('drL').addEventListener('click',e=>{const l=D(e,'l');if(!l)return;const k=l[0],i=+l.slice(1);if(k==='h'&&!P.hats.includes(i)){const c=HATS[i][1];if(P.coin<c)return toast(`코인이 ${c-P.coin}개 더 필요해요. 맵에서 모아 보세요`);P.coin-=c;P.hats.push(i);SFX.win()}P.look[k]=i;save();lookDirty=true;if(lob){drop(lob);lob=null}dress();ui()})
document.addEventListener('click',e=>{if(e.target.matches('.sheet,[data-x]'))closeSheets()})
on('out',()=>leave());on('bP',async()=>{if(!room)return toast('혼자 하는 중이에요. 첫 화면에서 같이 하기를 골라 주세요');sheet('ppl');people();await home2()});on('bC',()=>$('chat').hidden?chatOpen():$('chat').hidden=true);on('bE',()=>{$('emo').hidden=!$('emo').hidden});on('emo',e=>{const m=D(e,'m'),q=D(e,'q');if(m){me.em=+m;setTimeout(()=>{if(me.em===+m)me.em=0},4000)}if(q)chat(q);$('emo').hidden=true})
on('snd',()=>{snd=!snd;LS.s('snd',snd);$('snd').textContent=snd?'🔊':'🔇'});$('snd').textContent=snd?'🔊':'🔇'
$('pal').innerHTML=PAL.map((c,i)=>`<button data-k="${i}" aria-label="색 ${i+1}" class="${i===colr?'on':''}" style="background:#${c.toString(16).padStart(6,'0')}"></button>`).join('');on('pal',e=>{const k=D(e,'k');if(k==null)return;colr=+k;mode=1;bmode();for(const b of $('pal').children)b.classList.toggle('on',+b.dataset.k===colr)});const bmode=()=>{$('mP').classList.toggle('on',mode===1);$('mD').classList.toggle('on',mode===2)};on('mP',()=>{mode=1;bmode()});on('mD',()=>{mode=2;bmode()})
/* ---------- 앱에서 닫고 열 때 ---------- */
let vis=true,back=null,hideT=0;window.__blkPause=()=>{vis=false;clearTimeout(hT);if(ac)try{ac.suspend()}catch{}if(room){back=room.code;rpc('blk_leave').catch(()=>{});wsClose();net.st='off'}};window.__blkResume=()=>{if(vis)return;vis=true;last=performance.now();if(back&&room){back=null;rejoin()}else{ME=null;home()}}
document.addEventListener('visibilitychange',()=>{clearTimeout(hideT);if(document.hidden)hideT=setTimeout(()=>{if(vis&&room)wsClose()},20000);else if(vis&&room&&!net.ws&&net.st!=='relay'){net.beat=0;net.st='wait';wsOpen()}})
SC.background.setHex(0x8ec5ff);SC.fog.color.setHex(0x8ec5ff);ui();requestAnimationFrame(frame);home();$('ld').remove()
