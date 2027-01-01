"""해피 백신 자료 만들기: db.json(악성 앱) + phish.bin(가짜 사이트 주소 지문 8바이트, 정렬)"""
import json, os, re, struct, subprocess, sys, time, urllib.request, yaml
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); W = os.path.join(OUT, '_w'); os.makedirs(W, exist_ok=True)
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'HappyMusic-avdb'}), timeout=120) as r: return r.read().decode('utf-8', 'ignore')
pk, ct, s1 = {}, set(), set()
for x in yaml.safe_load(get('https://raw.githubusercontent.com/AssoEchap/stalkerware-indicators/master/ioc.yaml')):
    for p in x.get('packages') or []: pk[p.strip()] = x['name']
    for c in x.get('certificates') or []:
        if re.fullmatch('[0-9A-Fa-f]{40}', c.strip()): ct.add(c.strip().upper())
ct -= {'61ED377E85D386A8DFEE6B864BD85B0BFAA5AF81', '27196E386B875E76ADF700E7EA84E4C6EEE33DFA'}  # 공용 시험 서명은 제외
subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/eset/malware-ioc', W + '/eset'], check=True)
for d in sorted(os.listdir(W + '/eset')):
    r = f'{W}/eset/{d}/README.adoc'
    if not os.path.isfile(r): continue
    t = open(r, errors='ignore').read()
    if 'Android' not in t: continue
    f = f'{W}/eset/{d}/samples.sha1'
    if os.path.exists(f): t += open(f, errors='ignore').read()
    s1 |= {h.upper() for h in re.findall(r'\b[0-9a-fA-F]{40}\b', t)}
assert len(pk) > 400 and len(ct) > 300 and len(s1) > 100, (len(pk), len(ct), len(s1))
# 누구나 글을 올리는 큰 사이트는 통째로 막으면 안 되므로 뺌
BIG = set('''google.com naver.com daum.net kakao.com github.com github.io youtube.com facebook.com instagram.com twitter.com x.com t.me telegram.org bit.ly tinyurl.com me2.do han.gl vo.la url.kr buly.kr blogspot.com wordpress.com wixsite.com weebly.com
notion.site notion.so vercel.app netlify.app pages.dev workers.dev web.app firebaseapp.com herokuapp.com glitch.me dropbox.com microsoft.com live.com office.com sharepoint.com apple.com icloud.com amazon.com amazonaws.com cloudfront.net discord.com discord.gg
toss.im coupang.com 11st.co.kr gmarket.co.kr tistory.com wikipedia.org namu.wiki linktr.ee forms.gle goo.gl docs.google.com drive.google.com sites.google.com blog.naver.com cafe.naver.com m.naver.com'''.split())
BIG |= {'www.' + b for b in BIG}
host = re.compile(r'^(?=.{4,253}$)([a-z0-9_]([a-z0-9_-]*[a-z0-9_])?\.)+[a-z0-9-]{2,}$'); H = set()
def fnv(s):
    x = 0xcbf29ce484222325
    for b in s.encode(): x = (x ^ b) * 0x100000001b3 & 0xffffffffffffffff
    return x - (1 << 64) if x >> 63 else x
for l in get('https://phish.co.za/latest/phishing-domains-ACTIVE.txt').splitlines():
    l = l.strip().lower().rstrip('.')
    if not host.match(l) or l in BIG or l.endswith(('.go.kr', '.gov', '.ac.kr', '.edu')) or re.fullmatch(r'[\d.]+', l): continue
    H.add(fnv(l[4:] if l.startswith('www.') else l))
assert 50000 < len(H) < 3000000, len(H)
v = int(time.strftime('%Y%m%d%H', time.gmtime())); date = time.strftime('%Y-%m-%d', time.gmtime())
json.dump({'v': v, 'date': date, 'pk': dict(sorted(pk.items())), 'ct': sorted(ct), 's1': sorted(s1)}, open(OUT + '/db.json', 'w'), ensure_ascii=False, separators=(',', ':'))
open(OUT + '/phish.bin', 'wb').write(b''.join(struct.pack('>q', x) for x in sorted(H)))
json.dump({'v': v, 'date': date, 'apps': len(pk) + len(ct) + len(s1), 'sites': len(H)}, open(OUT + '/info.json', 'w'))
print(open(OUT + '/info.json').read(), os.path.getsize(OUT + '/phish.bin'))
