// 해피톡 푸시: 데이터베이스가 한 번만 쓸 수 있는 열쇠로 부르면, 받을 사람에게 구글 FCM 으로 알림을 보냄
// 비밀 값 FCM_SA = Firebase 서비스 계정 파일 내용 (Supabase 비밀 저장소에만 있음)
const env = (k: string) => Deno.env.get(k) ?? "";
const b64u = (b: ArrayBuffer | Uint8Array | string) => {
  const u = typeof b === "string" ? new TextEncoder().encode(b) : new Uint8Array(b as ArrayBuffer);
  let s = ""; for (const c of u) s += String.fromCharCode(c);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
};
let tok: { v: string; exp: number } | null = null;
async function google(sa: { client_email: string; private_key: string }) {
  if (tok && tok.exp > Date.now()) return tok.v;
  const now = Math.floor(Date.now() / 1000);
  const head = b64u(JSON.stringify({ alg: "RS256", typ: "JWT" })) + "." + b64u(JSON.stringify({ iss: sa.client_email, scope: "https://www.googleapis.com/auth/firebase.messaging", aud: "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600 }));
  const der = Uint8Array.from(atob(sa.private_key.replace(/-----[^-]+-----|\s/g, "")), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(head));
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: "grant_type=" + encodeURIComponent("urn:ietf:params:oauth:grant-type:jwt-bearer") + "&assertion=" + head + "." + b64u(sig) });
  if (!r.ok) throw new Error("google " + r.status);
  const j = await r.json(); tok = { v: j.access_token, exp: Date.now() + (j.expires_in - 120) * 1000 }; return tok.v;
}
function secretKey() { // 새 방식(sb_secret_…)과 예전 방식(service_role) 모두
  try { const k = JSON.parse(env("SUPABASE_SECRET_KEYS")); if (k.default) return String(k.default); } catch (_) { /* 없음 */ }
  return env("SUPABASE_SERVICE_ROLE_KEY");
}
async function rpc(fn: string, body: unknown) {
  const k = secretKey(), h: Record<string, string> = { apikey: k, "Content-Type": "application/json" };
  if (!k.startsWith("sb_")) h.Authorization = "Bearer " + k;
  const r = await fetch(env("SUPABASE_URL") + "/rest/v1/rpc/" + fn, { method: "POST", headers: h, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(fn + " " + r.status); const t = await r.text(); return t ? JSON.parse(t) : null;
}
// 폰에서 복사하면 긴 줄 중간에 줄바꿈이 끼는 일이 있어 정리하고 읽음. 오류 기록에 내용이 남지 않게 함
function account() {
  let j: Record<string, string>;
  try { j = JSON.parse(env("FCM_SA").replace(/[\u0000-\u001f\ufeff]+/g, "").trim()); } catch (_) { throw new Error("FCM_SA is not valid JSON"); }
  const c = (v?: string) => (v ?? "").replace(/\s+/g, "");
  if (!j.private_key || !j.client_email || !j.project_id) throw new Error("FCM_SA is not a service account");
  return { project_id: c(j.project_id), client_email: c(j.client_email), private_key: j.private_key };
}
Deno.serve(async (req: Request) => {
  const out = (o: unknown, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json" } });
  if (req.method !== "POST") return out({ err: "method" }, 405);
  let id = 0, key = ""; try { const b = await req.json(); id = Number(b.id); key = String(b.key); } catch (_) { return out({ err: "bad" }, 400); }
  if (!Number.isSafeInteger(id) || !/^[0-9a-f]{48}$/.test(key)) return out({ err: "bad" }, 400);
  try {
    if (!env("FCM_SA")) return out({ err: "no_key" }, 503);
    const sa = account(), j = await rpc("hm_push_job", { p_id: id, p_key: key });
    if (!j) return out({ err: "none" }, 404);
    const at = await google(sa), bad: string[] = []; let ok = 0;
    await Promise.all(j.to.map(async (x: { u: string; t: string }) => {
      const r = await fetch(`https://fcm.googleapis.com/v1/projects/${sa.project_id}/messages:send`, { method: "POST", headers: { Authorization: "Bearer " + at, "Content-Type": "application/json" },
        body: JSON.stringify({ message: { token: x.t, data: { k: "talk", to: x.u, r: j.room, t: j.title, b: j.body }, android: { priority: "HIGH", ttl: "86400s" } } }) });
      if (r.ok) { ok++; await r.body?.cancel(); return; }
      const e = await r.text(); if (r.status === 404 || /UNREGISTERED/.test(e) || (r.status === 400 && /registration token/i.test(e))) bad.push(x.t); else console.error("fcm", r.status, e.slice(0, 200));
    }));
    if (bad.length) await rpc("hm_push_bad", { p_tokens: bad });
    return out({ ok, bad: bad.length });
  } catch (e) { console.error(String(e).slice(0, 200)); return out({ err: "fail" }, 500); }
});
