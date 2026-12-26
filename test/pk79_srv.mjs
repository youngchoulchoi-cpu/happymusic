// 시험용: 실제 서버 기능 코드를 그대로 돌리고 DB 만 흉내 냄
import {createHash,randomBytes} from 'node:crypto';import http from 'node:http';import {readFileSync,writeFileSync} from 'node:fs';import {stripTypeScriptTypes} from 'node:module';
const th=s=>createHash('sha256').update(s).digest('hex'),D={who:{},creds:{},once:{}},KEY=process.env.K;
const own=b=>b.p_talk?hd('talk',b.p_talk):b.p_web==='a'.repeat(64)?hd('web','w1'):null;
const hd=(k,u)=>{const e=Object.values(D.who).find(x=>x.kind===k&&x.uid===u);if(e)return e.handle;const h=randomBytes(32).toString('hex');D.who[h]={handle:h,kind:k,uid:u,name:k==='talk'?'최윤우':'hmtest'};return h};
const info=h=>({...D.who[h],creds:Object.entries(D.creds).filter(([,c])=>c.handle===h).map(([id,c])=>({id,transports:c.tr}))});
const R={pk_key:()=>'k'.repeat(64),pk_ticket:b=>{const h=own(b);if(!h)return{ok:false,err:'out'};const t=randomBytes(32).toString('hex');D.once[th(t)]={k:'t',h};return{ok:true,ticket:t}},
pk_ticket_info:b=>{const o=D.once[th(b.p_ticket)];return o&&o.k==='t'?info(o.h):null},
pk_add:b=>{const k=th(b.p_ticket),o=D.once[k];if(!o)return{ok:false,err:'old'};delete D.once[k];D.creds[b.p_id]={handle:o.h,pub:b.p_pub,counter:b.p_counter,tr:b.p_tr,label:b.p_label,at:new Date().toISOString()};return{ok:true}},
pk_get:b=>{const c=D.creds[b.p_id];return c?{pub:c.pub,counter:c.counter,transports:c.tr,...info(c.handle)}:null},
pk_used:b=>{const k=th('ch:'+b.p_ch);if(D.once[k])return false;D.once[k]={k:'u'};D.creds[b.p_id].counter=b.p_counter;D.creds[b.p_id].used=new Date().toISOString();return true},
pk_code:b=>{const t=randomBytes(24).toString('hex');D.once[th(t)]={k:'c',h:D.creds[b.p_id].handle,cc:b.p_cc};return t},
pk_redeem:b=>{const k=th(b.p_code),o=D.once[k];delete D.once[k];return o&&o.cc===th(b.p_v)?'me@x.kr':null},
pk_web_login:b=>b.p_pass?{ok:true,token:'a'.repeat(64),uid:'w1',name:'hmtest',exp:4102444800,key:KEY}:{ok:false,err:'human'},
pk_list:b=>{const h=own(b);return h?{ok:true,list:Object.entries(D.creds).filter(([,c])=>c.handle===h).map(([id,c])=>({id,label:c.label,at:c.at,used:c.used||null}))}:{ok:false,err:'out'}},
pk_del:b=>{const h=own(b),c=D.creds[b.p_id];if(c&&c.handle===h){delete D.creds[b.p_id];return{ok:true}}return{ok:false}}};
// 구글·통합계정
const L={links:[],login:{},webs:{oldweb:{uid:'w0',pw:'webpass12'}}},lk=p=>L.links.find(l=>(p.talk&&l.talk===p.talk)||(p.web&&l.web===p.web)||(p.gsub&&l.gsub===p.gsub))||{},link=p=>{let l=lk(p);if(!l.id){l={id:1};L.links.push(l)}Object.assign(l,Object.fromEntries(Object.entries(p).filter(([k,v])=>v&&k!=='cc')));return true};
const give=(cc,p)=>{const t=randomBytes(24).toString('hex');L.login[th(t)]={cc,...p};return t},take=b=>{const c=L.login[th(b.p_code)];return c&&c.cc===th(b.p_v)?c:null},P=c=>({talk:c.talk,web:c.web,gsub:c.gsub,gmail:c.gmail});
const askw=c=>({ok:false,need:'unify',from:c.gsub?'google':c.talk?'talk':'web',name:c.gmail||(c.talk?'최윤우':c.web),same:c.gmail==='me@x.kr'&&!lk({talk:'t1'}).gsub?'최윤우':null});
const st=(p)=>{const l=lk(p);return{ok:true,web:l.web||null,google:l.gmail||null,talk:l.talk?'최윤우':null,nopw:l.web==='gnew'}},wses=n=>({ok:true,token:'a'.repeat(64),uid:'w1',name:n,exp:4102444800,key:KEY});
Object.assign(R,{uni_google:b=>give(b.p_cc,{gsub:b.p_sub,gmail:b.p_email}),uni_web_id:b=>L.webs[b.p_id]&&L.webs[b.p_id].pw===b.p_pw?{ok:true,code:give(b.p_cc,{web:b.p_id})}:{ok:false,err:'bad'},
uni_talk:b=>{const c=take(b);if(!c)return{ok:false,err:'old'};const l=lk(c);if(!l.talk){if(b.p_act==='join'){if(b.p_id!=='me@x.kr'||b.p_pw!=='abcdef12')return{ok:false,err:'bad'}}else if(b.p_act==='new'&&c.gmail!=='me@x.kr')return{ok:true,create:c.gmail||'u1@happymusic.invalid'};else if(b.p_act!=='same')return askw(c);link({...P(c),talk:'t1'})}return{ok:true,email:'me@x.kr'}},
uni_talk_made:b=>{link({...P(take(b)),talk:b.p_talk});return true},
uni_web:b=>{const c=take(b);if(!c)return{ok:false,err:'old'};if(!b.p_pass)return{ok:false,err:'human'};let l=lk(c);if(!l.web){if(b.p_act==='join'){if(!L.webs[b.p_id]||L.webs[b.p_id].pw!==b.p_pw)return{ok:false,err:'bad'};link({...P(c),web:b.p_id})}else if(b.p_act==='new')link({...P(c),web:'gnew'});else return askw(c);l=lk(c)}return wses(l.web)},
webacc_login:b=>{if(b.p_id.includes('@')){if(b.p_pw!=='abcdef12')return{ok:false,err:'bad'};const w=lk({talk:'t1'}).web;if(w)return wses(w);const v='7'.repeat(64);return{...askw({talk:'t1'}),code:give(th(v),{talk:'t1'}),v}}return wses(b.p_id)},
uni_me:()=>st({talk:'t1'}),uni_me_add:b=>{const c=take(b);if(!c)return{ok:false,err:'old'};link({...P(c),talk:'t1'});return st({talk:'t1'})},uni_ses:()=>st({web:'gnew'}),reset:()=>{L.links=[];return true}});
const {generateKeyPair,exportJWK,SignJWT}=await import('jose');const kp=await generateKeyPair('RS256'),jwk={...(await exportJWK(kp.publicKey)),kid:'k1',alg:'RS256',use:'sig'};
R.sign=async b=>new SignJWT({email:b.email,email_verified:b.ev??true,nonce:b.nonce}).setProtectedHeader({alg:'RS256',kid:'k1'}).setSubject(b.sub).setIssuer('https://accounts.google.com').setAudience(b.aud||'1009444822068-ehdnm5na43n4vbaqj8cmkqme1is5bjjj.apps.googleusercontent.com').setIssuedAt().setExpirationTime('1h').sign(kp.privateKey);
const J=(b,s=200)=>new Response(JSON.stringify(b),{status:s});
globalThis.fetch=async(u,o={})=>{u=String(u);if(u.includes('/rpc/')){const r=await R[u.split('/rpc/')[1]](JSON.parse(o.body));return J(r)}
 if(u.includes('oauth2/v3/certs'))return new Response(JSON.stringify({keys:[jwk]}),{headers:{'content-type':'application/json'}});if(u.endsWith('/admin/users'))return J({id:'t9'});if(u.endsWith('/auth/v1/user'))return o.headers.authorization==='Bearer eyJgood'?J({id:'t1'}):J({},401);if(u.endsWith('generate_link'))return J({hashed_token:'hh'});if(u.endsWith('/verify'))return J({access_token:'eyJgood',refresh_token:'r',expires_in:3600,user:{id:'t1',email:'me@x.kr'}});throw new Error('fetch '+u)};
let H;globalThis.Deno={env:{get:k=>({SUPABASE_URL:'http://db',SUPABASE_SERVICE_ROLE_KEY:'svc',SUPABASE_ANON_KEY:'anon'})[k]},serve:f=>{H=f}};
writeFileSync('./fn.mjs',stripTypeScriptTypes(readFileSync('../supabase/functions/hm-passkey/index.ts','utf8')).replace('npm:@simplewebauthn/server@14.2.1','@simplewebauthn/server').replace('npm:jose@6.3.1','jose'));await import('./fn.mjs');
http.createServer(async(q,s)=>{let b='';for await(const c of q)b+=c;if(q.url.startsWith('/rpc/')){const r=await R[q.url.slice(5)](JSON.parse(b||'{}'));s.writeHead(200,{'access-control-allow-origin':'*','content-type':'application/json'});return s.end(JSON.stringify(r))}const r=await H(new Request('http://x'+q.url,{method:q.method,headers:q.headers,body:['GET','HEAD'].includes(q.method)?undefined:b}));s.writeHead(r.status,Object.fromEntries(r.headers));s.end(await r.text())}).listen(8455,()=>console.log('up'));
