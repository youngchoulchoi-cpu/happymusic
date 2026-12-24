# 부품끼리 맞물리는지: 부르는 클래스·함수·값이 실제로 앱 안에 있는지 전부 확인
import re,os,sys
R=sys.argv[1];D={};body={}
for r,_,fs in os.walk(R):
    if '/smali' not in r:continue
    for f in fs:
        if not f.endswith('.smali'):continue
        t=open(os.path.join(r,f),encoding='utf8').read();c=re.search(r'^\.class .*?(L\S+;)',t,re.M)[1]
        if c in D:print('DUP',c)
        D[c]=(re.search(r'^\.super (\S+)',t,re.M),re.findall(r'^\.implements (\S+)',t,re.M),set(re.findall(r'^\.method .*?(\S+\(\S*\)\S+)$',t,re.M)),set(re.findall(r'^\.field .*?(\S+:\S+)',t,re.M)));body[c]=t
SYS=('Landroid/','Ljava/','Ljavax/net','Ljavax/crypto','Ljavax/security','Ldalvik/','Lorg/json','Lorg/xml','Lorg/w3c','Lorg/apache/http','Lsun/','Llibcore/')
def find(c,n,k,seen=()):
    if c.startswith(SYS) or c.startswith('['):return True
    if c not in D:return None
    if n in D[c][k]:return True
    r=[find(x,n,k) for x in ([D[c][0][1]] if D[c][0] else [])+D[c][1]]
    return True if True in r else (None if None in r and not D[c][k] else False)
W=('Lcom/google/firebase','Lcom/google/android/datatransport','Lcom/google/mlkit','Lcom/google/android/gms/cloudmessaging','Lcom/google/android/gms/stats','Lcom/turntable','Lcom/happy','Lcom/google/android/gms/internal/mlkit','Lcom/google/android/gms/internal/cloudmessaging')
bad={}
for c,t in body.items():
    if not c.startswith(W):continue
    for m in re.finditer(r'(?:invoke-\S+ \{[^}]*\}, |[si](?:get|put)\S* [vp]\d+, (?:[vp]\d+, )?)(\[?L[^;]+;)->(\S+)',t):
        k=2 if '(' in m[2] else 3;x=find(m[1],m[2],k)
        if x is not True:bad.setdefault((m[1]+'->'+m[2],'noclass' if m[1] not in D else 'nomember'),set()).add(c)
for (r,w),cs in sorted(bad.items()):print(w,r,'<-',sorted(cs)[0],len(cs))
print('classes',len(D),'broken',len(bad))
# 매니페스트에 적힌 클래스가 다 있는지
m=open(R+'/AndroidManifest.xml').read()
for x in set(re.findall(r'<(?:activity|service|receiver|provider|application)\b[^>]*?android:name="([^"]+)"',m)):
    if 'L'+x.replace('.','/')+';' not in D:print('MANIFEST missing',x)
