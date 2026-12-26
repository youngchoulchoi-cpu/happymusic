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
const J=(b,s=200)=>new Response(JSON.stringify(b),{status:s});
globalThis.fetch=async(u,o={})=>{u=String(u);if(u.includes('/rpc/')){const r=R[u.split('/rpc/')[1]](JSON.parse(o.body));return J(r)}
 if(u.endsWith('/auth/v1/user'))return o.headers.authorization==='Bearer eyJgood'?J({id:'t1'}):J({},401);if(u.endsWith('generate_link'))return J({hashed_token:'hh'});if(u.endsWith('/verify'))return J({access_token:'eyJgood',refresh_token:'r',expires_in:3600,user:{id:'t1',email:'me@x.kr'}});throw new Error('fetch '+u)};
let H;globalThis.Deno={env:{get:k=>({SUPABASE_URL:'http://db',SUPABASE_SERVICE_ROLE_KEY:'svc',SUPABASE_ANON_KEY:'anon'})[k]},serve:f=>{H=f}};
writeFileSync('./fn.mjs',stripTypeScriptTypes(readFileSync('../supabase/functions/hm-passkey/index.ts','utf8')).replace('npm:@simplewebauthn/server@14.2.1','@simplewebauthn/server'));await import('./fn.mjs');
http.createServer(async(q,s)=>{let b='';for await(const c of q)b+=c;const r=await H(new Request('http://x'+q.url,{method:q.method,headers:q.headers,body:['GET','HEAD'].includes(q.method)?undefined:b}));s.writeHead(r.status,Object.fromEntries(r.headers));s.end(await r.text())}).listen(8455,()=>console.log('up'));
