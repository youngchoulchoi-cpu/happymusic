"""해피 백신 자료 만들기: db.json (악성 앱 이름·서명·파일 지문)"""
import json, os, re, subprocess, sys, time, urllib.request, yaml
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
v = int(time.strftime('%Y%m%d%H', time.gmtime())); date = time.strftime('%Y-%m-%d', time.gmtime())
json.dump({'v': v, 'date': date, 'pk': dict(sorted(pk.items())), 'ct': sorted(ct), 's1': sorted(s1)}, open(OUT + '/db.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump({'v': v, 'date': date, 'apps': len(pk) + len(ct) + len(s1)}, open(OUT + '/info.json', 'w'))
print(open(OUT + '/info.json').read())
