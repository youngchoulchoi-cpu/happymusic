# 6.0 → 6.1 (한 번만): 해피 인터넷 보안
import re
D='/home/claude/hmkb/smali_classes3/com/turntable/player/'
def rd(f):return open(D+f).read()
def wr(f,s):open(D+f,'w').write(s)
s=rd('BrClient.smali');assert 'Sec;' not in s
i=s.index('.method public shouldOverrideUrlLoading(Landroid/webkit/WebView;Landroid/webkit/WebResourceRequest;)Z');j=s.index('.end method',i)+len('.end method')
s=s[:i]+'''.method public onReceivedSslError(Landroid/webkit/WebView;Landroid/webkit/SslErrorHandler;Landroid/net/http/SslError;)V
    .locals 0

    invoke-static {p1, p2, p3}, Lcom/turntable/player/Sec;->ssl(Landroid/webkit/WebView;Landroid/webkit/SslErrorHandler;Landroid/net/http/SslError;)V

    return-void
.end method

.method public shouldOverrideUrlLoading(Landroid/webkit/WebView;Landroid/webkit/WebResourceRequest;)Z
    .locals 1

    invoke-static {p1, p2}, Lcom/turntable/player/Sec;->over(Landroid/webkit/WebView;Landroid/webkit/WebResourceRequest;)Z

    move-result v0

    return v0
.end method'''+s[j:];wr('BrClient.smali',s)
s=rd('BrDl.smali');a='Ljava/lang/String;J)V\n    .locals 6\n';assert s.count(a)==1
s=s.replace(a,a.replace('locals 6','locals 7')+'''
    invoke-static/range {p0 .. p6}, Lcom/turntable/player/Sec;->ask(Lcom/turntable/player/BrDl;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;J)Z

    move-result v6

    if-eqz v6, :go

    return-void

    :go
''');wr('BrDl.smali',s)
s=rd('Br.smali')
i=s.index('.method public static open(');a='    invoke-virtual {v2, v3}, Landroid/webkit/WebSettings;->setJavaScriptEnabled(Z)V\n';k=s.index(a,i)
s=s[:k]+'    invoke-static {v2}, Lcom/turntable/player/Sec;->harden(Landroid/webkit/WebSettings;)V\n\n'+s[k:]
n=0
for m in ('.method public static open(','.method public static load('):
    i=s.index(m);k=s.index('\n',s.index('.locals',i))+1;s=s[:k]+'\n    sput-object p0, Lcom/turntable/player/Sec;->last:Ljava/lang/String;\n'+s[k:]
wr('Br.smali',s)
p='/home/claude/hmkb/apktool.yml';y=open(p).read();y=y.replace('versionCode: 60','versionCode: 61').replace("versionName: '6.0'","versionName: '6.1'");open(p,'w').write(y)
