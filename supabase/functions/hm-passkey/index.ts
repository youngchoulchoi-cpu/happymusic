// 로그인 도우미: 패스키, 구글, 카카오, 네이버, 통합계정. 해피톡 앱은 웹의 passkey/ 화면을 거쳐 한 번만 쓰는 교환권을 받아 로그인하고, 웹은 바로 로그인함
import { generateAuthenticationOptions, generateRegistrationOptions, verifyAuthenticationResponse, verifyRegistrationResponse } from 'npm:@simplewebauthn/server@14.2.1'
import { createRemoteJWKSet, jwtVerify } from 'npm:jose@6.3.1'

const SITE = 'https://youngchoulchoi-cpu.github.io', RP = 'youngchoulchoi-cpu.github.io'
const GID = '1009444822068-ehdnm5na43n4vbaqj8cmkqme1is5bjjj.apps.googleusercontent.com', GKEYS = createRemoteJWKSet(new URL('https://www.googleapis.com/oauth2/v3/certs'))
const KID = 'd8dd58ecd47ca3cf48a5d860c6beb02e', KKEYS = createRemoteJWKSet(new URL('https://kauth.kakao.com/.well-known/jwks.json'))
const NID = '3QBnXcdIHWryc3YtKHtx'
const PC = ['http://127.0.0.1:47831', 'http://localhost:47831'], ORIGINS = [SITE, 'https://appassets.androidplatform.net', ...PC]
const URL_ = Deno.env.get('SUPABASE_URL')!, enc = new TextEncoder()
const secret = () => { try { const k = JSON.parse(Deno.env.get('SUPABASE_SECRET_KEYS') ?? ''); if (k.default) return String(k.default) } catch { /* 예전 방식 */ } return Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')! }
const adm = () => { const k = secret(), h: Record<string, string> = { apikey: k, 'content-type': 'application/json' }; if (!k.startsWith('sb_')) h.authorization = 'Bearer ' + k; return h }
const rpc = async (fn: string, body: unknown = {}) => {
  const r = await fetch(`${URL_}/rest/v1/rpc/${fn}`, { method: 'POST', headers: adm(), body: JSON.stringify(body) })
  if (!r.ok) throw new Error(fn + ' ' + r.status)
  const t = await r.text(); return t ? JSON.parse(t) : null
}
const b64 = (u: Uint8Array) => btoa(String.fromCharCode(...u)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
const un64 = (s: string) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0))
const hexBytes = (s: string) => Uint8Array.from(s.match(/../g)!, (x) => parseInt(x, 16))

// 문제 = 무작위 16 + 끝나는 시각 4 + 서명 32. 우리가 낸 문제인지 저장하지 않고도 확인
let hk: CryptoKey | null = null
const sign = async (head: Uint8Array, ctx: string) => {
  hk ||= await crypto.subtle.importKey('raw', enc.encode(await rpc('pk_key')), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign'])
  const c = enc.encode(ctx), m = new Uint8Array(20 + c.length); m.set(head); m.set(c, 20)
  return new Uint8Array(await crypto.subtle.sign('HMAC', hk, m))
}
const newCh = async (ctx: string) => {
  const u = new Uint8Array(52); crypto.getRandomValues(u.subarray(0, 16)); new DataView(u.buffer).setUint32(16, Math.floor(Date.now() / 1000) + 600)
  u.set(await sign(u.slice(0, 20), ctx), 20); return u
}
const okCh = (ctx: string) => async (s: string) => {
  let u: Uint8Array; try { u = un64(s) } catch { return false }
  if (u.length !== 52 || new DataView(u.buffer).getUint32(16) < Date.now() / 1000) return false
  const w = await sign(u.slice(0, 20), ctx); let d = 0; for (let i = 0; i < 32; i++) d |= w[i] ^ u[20 + i]; return d === 0
}
const chOf = (res: any) => String(JSON.parse(new TextDecoder().decode(un64(res.response.clientDataJSON))).challenge)

// 로그인된 사람: 해피톡은 로그인 토큰을 Supabase 에 물어 확인, 웹은 웹 로그인 토큰
const who = async (req: Request, b: any) => {
  if (typeof b.token === 'string' && /^[0-9a-f]{64}$/.test(b.token)) return { p_talk: null, p_web: b.token }
  const a = req.headers.get('authorization') ?? ''
  if (!/^Bearer eyJ/.test(a)) return null
  const r = await fetch(`${URL_}/auth/v1/user`, { headers: { apikey: Deno.env.get('SUPABASE_ANON_KEY') ?? secret(), authorization: a } })
  if (!r.ok) return null
  const id = (await r.json()).id; return id ? { p_talk: id, p_web: null } : null
}
// 패스키로 푼 답 검사. 맞으면 그 패스키 정보
const check = async (res: any) => {
  const c = await rpc('pk_get', { p_id: String(res?.id ?? '').slice(0, 1400) })
  if (!c) return { err: 'unknown' }
  const v = await verifyAuthenticationResponse({ response: res, expectedChallenge: okCh('login'), expectedOrigin: SITE, expectedRPID: RP, expectedTopOrigin: PC, requireUserVerification: true, credential: { id: res.id, publicKey: un64(c.pub), counter: Number(c.counter), transports: c.transports } })
  if (!v.verified) return { err: 'bad' }
  if (!(await rpc('pk_used', { p_ch: chOf(res), p_id: res.id, p_counter: v.authenticationInfo.newCounter }))) return { err: 'old' }
  return { c }
}
// 이 이메일의 해피톡 로그인을 만들어 줌 (메일은 보내지 않음)
const mint = async (email: string) => {
  const g = await fetch(`${URL_}/auth/v1/admin/generate_link`, { method: 'POST', headers: adm(), body: JSON.stringify({ type: 'magiclink', email }) })
  if (!g.ok) throw new Error('link ' + g.status)
  const j = await g.json(), token_hash = j.hashed_token ?? j.properties?.hashed_token
  const s = await fetch(`${URL_}/auth/v1/verify`, { method: 'POST', headers: { apikey: Deno.env.get('SUPABASE_ANON_KEY') ?? secret(), 'content-type': 'application/json' }, body: JSON.stringify({ type: 'magiclink', token_hash }) })
  if (!s.ok) throw new Error('verify ' + s.status)
  return s.json()
}
const acts: Record<string, (b: any, req: Request) => Promise<unknown>> = {
  ticket: async (b, q) => { const w = await who(q, b); return w ? rpc('pk_ticket', w) : { ok: false, err: 'out' } },
  list: async (b, q) => { const w = await who(q, b); return w ? rpc('pk_list', w) : { ok: false, err: 'out' } },
  del: async (b, q) => { const w = await who(q, b); return w ? rpc('pk_del', { ...w, p_id: String(b.id) }) : { ok: false, err: 'out' } },
  reg: async (b) => {
    const i = await rpc('pk_ticket_info', { p_ticket: String(b.ticket) }); if (!i) return { ok: false, err: 'old' }
    const n = i.name + (i.kind === 'talk' ? ' (해피톡)' : ' (해피뮤직 웹)')
    return { ok: true, kind: i.kind, name: i.name, opt: await generateRegistrationOptions({ rpName: '해피뮤직', rpID: RP, userName: n, userDisplayName: n, userID: hexBytes(i.handle), challenge: await newCh('reg:' + b.ticket), attestationType: 'none', excludeCredentials: i.creds, authenticatorSelection: { residentKey: 'required', userVerification: 'required' } }) }
  },
  reg2: async (b) => {
    const v = await verifyRegistrationResponse({ response: b.res, expectedChallenge: okCh('reg:' + b.ticket), expectedOrigin: SITE, expectedRPID: RP, expectedTopOrigin: PC, requireUserVerification: true })
    if (!v.verified) return { ok: false, err: 'bad' }
    const c = v.registrationInfo.credential
    return rpc('pk_add', { p_ticket: String(b.ticket), p_id: c.id, p_pub: b64(c.publicKey), p_counter: c.counter, p_tr: (c.transports ?? []).map(String), p_label: String(b.label ?? '') })
  },
  login: async () => ({ ok: true, opt: await generateAuthenticationOptions({ rpID: RP, challenge: await newCh('login'), userVerification: 'required' }) }),
  // 해피톡: 앱이 보낸 확인값(cc)에 묶인 교환권
  code: async (b) => {
    if (!/^[0-9a-f]{64}$/.test(b.cc)) return { ok: false, err: 'bad' }
    const r = await check(b.res); if (r.err) return { ok: false, err: r.err }
    const code = await rpc('pk_code', { p_id: b.res.id, p_cc: b.cc }); return code ? { ok: true, code, name: r.c.name } : { ok: false, err: 'kind' }
  },
  redeem: async (b) => {
    if (!/^[0-9a-f]{48}$/.test(b.code) || !/^[0-9a-f]{64}$/.test(b.v)) return { ok: false, err: 'bad' }
    const email = await rpc('pk_redeem', { p_code: b.code, p_v: b.v }); if (!email) return { ok: false, err: 'old' }
    return { ok: true, ses: await mint(email) }
  },
  web: async (b) => {
    const r = await check(b.res); if (r.err) return { ok: false, err: r.err }
    return rpc('pk_web_login', { p_id: b.res.id, p_keep: b.keep === true, p_pass: typeof b.pass === 'string' ? b.pass : null })
  },
  // 구글이 서명한 로그인 확인서를 검사하고 교환권을 줌. 확인서는 이 요청의 확인값(cc)에 묶여 있어야 함
  google: async (b) => {
    if (!/^[0-9a-f]{64}$/.test(b.cc) || typeof b.cred !== 'string') return { ok: false, err: 'bad' }
    const { payload: p } = await jwtVerify(b.cred, GKEYS, { audience: GID, issuer: ['https://accounts.google.com', 'accounts.google.com'], algorithms: ['RS256'], maxTokenAge: '10m', clockTolerance: 30 })
    if (p.nonce !== b.cc || !p.sub || p.email_verified !== true || typeof p.email !== 'string') return { ok: false, err: 'bad' }
    return { ok: true, code: await rpc('uni_google', { p_sub: p.sub, p_email: p.email, p_cc: b.cc }) }
  },
  // 카카오가 준 코드를 비밀 값(KAKAO_SECRET)으로 바꿔 회원번호를 확인
  kakao: async (b) => {
    const sec = (Deno.env.get('KAKAO_SECRET') ?? '').trim(); if (!sec) return { ok: false, err: 'no_key' }
    if (!/^[0-9a-f]{64}$/.test(b.cc) || typeof b.code !== 'string' || b.code.length > 600) return { ok: false, err: 'bad' }
    const r = await fetch('https://kauth.kakao.com/oauth/token', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded;charset=utf-8' }, body: new URLSearchParams({ grant_type: 'authorization_code', client_id: KID, redirect_uri: SITE + '/happymusic/social/', code: b.code, client_secret: sec }) })
    const j = await r.json(); if (!r.ok) { console.error('kakao', r.status, j.error_code, j.error); return { ok: false, err: 'bad', why: j.error_code } }
    let sub = ''
    if (j.id_token) {
      const { payload: p } = await jwtVerify(j.id_token, KKEYS, { audience: KID, issuer: 'https://kauth.kakao.com', algorithms: ['RS256'], clockTolerance: 30 })
      if (p.nonce !== b.cc) return { ok: false, err: 'bad' }
      sub = String(p.sub ?? '')
    } else {
      const m = await fetch('https://kapi.kakao.com/v2/user/me', { headers: { authorization: 'Bearer ' + j.access_token } })
      if (!m.ok) throw new Error('kakao ' + m.status)
      sub = String((await m.json()).id ?? '')
    }
    const code = await rpc('uni_social', { p_kind: 'kakao', p_sub: sub, p_cc: b.cc }); return code ? { ok: true, code } : { ok: false, err: 'bad' }
  },
  // 네이버도 같은 방식. 이름·이메일은 읽지 않고 회원 식별값만 씀
  naver: async (b) => {
    const sec = (Deno.env.get('NAVER_SECRET') ?? '').trim(); if (!sec) return { ok: false, err: 'no_key' }
    if (!/^[0-9a-f]{64}$/.test(b.cc) || !/^[0-9a-f]{32}$/.test(b.state) || typeof b.code !== 'string' || b.code.length > 600) return { ok: false, err: 'bad' }
    const r = await fetch('https://nid.naver.com/oauth2.0/token', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ grant_type: 'authorization_code', client_id: NID, client_secret: sec, code: b.code, state: b.state }) })
    const j = await r.json(); if (!r.ok || !j.access_token) { console.error('naver', r.status, j.error); return { ok: false, err: 'bad', why: j.error } }
    const m = await fetch('https://openapi.naver.com/v1/nid/me', { headers: { authorization: 'Bearer ' + j.access_token } })
    if (!m.ok) throw new Error('naver ' + m.status)
    const u = await m.json(); if (u.resultcode !== '00' || !u.response?.id) return { ok: false, err: 'bad' }
    const code = await rpc('uni_social', { p_kind: 'naver', p_sub: String(u.response.id), p_cc: b.cc }); return code ? { ok: true, code } : { ok: false, err: 'bad' }
  },
  // 구글·카카오·네이버·웹 아이디로 해피톡 로그인. 처음이면 통합계정 전환을 물어봄
  talk: async (b) => {
    if (!/^[0-9a-f]{48}$/.test(b.code) || !/^[0-9a-f]{64}$/.test(b.v)) return { ok: false, err: 'bad' }
    const act = ['new', 'join', 'same'].includes(b.act) ? b.act : null
    const r = await rpc('uni_talk', { p_code: b.code, p_v: b.v, p_act: act, p_id: act === 'join' ? String(b.id) : null, p_pw: act === 'join' ? String(b.pw) : null })
    if (!r.ok) return r
    if (r.create) {
      const u = await fetch(`${URL_}/auth/v1/admin/users`, { method: 'POST', headers: adm(), body: JSON.stringify({ email: r.create, password: crypto.randomUUID() + crypto.randomUUID(), email_confirm: true }) })
      if (!u.ok) throw new Error('create ' + u.status)
      if (!(await rpc('uni_talk_made', { p_code: b.code, p_v: b.v, p_talk: (await u.json()).id }))) return { ok: false, err: 'taken' }
      r.email = r.create
    }
    return { ok: true, ses: await mint(r.email) }
  },
}
Deno.serve(async (req) => {
  const o = req.headers.get('origin') ?? '', H: Record<string, string> = { 'access-control-allow-headers': 'content-type, authorization, apikey', 'access-control-allow-methods': 'POST', 'access-control-max-age': '600', vary: 'origin', 'content-type': 'application/json', 'cache-control': 'no-store' }
  if (ORIGINS.includes(o)) H['access-control-allow-origin'] = o
  const out = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: H })
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: H })
  if (req.method !== 'POST') return out({ ok: false, err: 'method' }, 405)
  let b: any
  try { const t = await req.text(); if (t.length > 20000) throw 0; b = JSON.parse(t) } catch { return out({ ok: false, err: 'bad' }, 400) }
  const f = Object.hasOwn(acts, String(b?.a)) ? acts[b.a] : null
  if (!f) return out({ ok: false, err: 'bad' }, 400)
  try { return out(await f(b, req)) } catch (e) { const m = String(e).slice(0, 200); console.error(b.a, m); return out({ ok: false, err: /^Error: \w+ \d{3}$/.test(m) ? 'srv' : 'bad' }) }
})
