# 구글 저장소에서 firebase-messaging 과 필요한 부품 목록 풀기 (버전이 겹치면 높은 것)
import urllib.request,re,sys,os,xml.etree.ElementTree as E
R='https://dl.google.com/dl/android/maven2/';got={};N={'m':'http://maven.apache.org/POM/4.0.0'}
key=lambda v:[int(x) for x in re.findall(r'\d+',v)]
def pom(g,a,v):
    u=f"{R}{g.replace('.','/')}/{a}/{v}/{a}-{v}.pom"
    try:return E.fromstring(urllib.request.urlopen(u,timeout=30).read())
    except Exception as e:return None
q=[('com.google.firebase','firebase-messaging',sys.argv[1])];miss=set()
while q:
    g,a,v=q.pop()
    if (g,a) in got and key(got[(g,a)][0])>=key(v):continue
    p=pom(g,a,v)
    if p is None:miss.add((g,a,v));continue
    got[(g,a)]=(v,(p.findtext('m:packaging','jar',N)))
    for d in p.findall('m:dependencies/m:dependency',N):
        if d.findtext('m:scope','compile',N) in('test','provided') or d.findtext('m:optional','',N)=='true':continue
        x=(d.findtext('m:groupId','',N),d.findtext('m:artifactId','',N),re.sub(r'[\[\]]','',d.findtext('m:version','0',N)));q.append(x)
for k,v in sorted(got.items()):print(':'.join(k),*v)
print('NOT GOOGLE',sorted({(g,a) for g,a,v in miss}))
