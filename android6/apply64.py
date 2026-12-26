# 6.3 → 6.4 (한 번만): 음악 파일은 작은 플레이어로
H='/home/claude/hmkb/'
p=H+'AndroidManifest.xml';m=open(p).read();assert 'MiniPlay' not in m
i=m.index('<intent-filter android:label="해피뮤직">');j=m.index('</intent-filter>',i)+len('</intent-filter>')
f=m[i:j];assert 'audio/*' in f;m=m[:i]+m[j:].lstrip()
k=m.index('<activity android:excludeFromRecents="true" android:exported="true" android:icon="@mipmap/ht_launcher"')
m=m[:k]+'<activity android:configChanges="density|fontScale|keyboard|keyboardHidden|navigation|orientation|screenLayout|screenSize|smallestScreenSize|uiMode" android:excludeFromRecents="true" android:exported="true" android:label="해피뮤직" android:launchMode="singleTask" android:name="com.turntable.player.MiniPlay" android:taskAffinity="com.turntable.player.mini" android:theme="@android:style/Theme.Translucent.NoTitleBar">\n            '+f+'\n        </activity>\n        '+m[k:]
open(p,'w').write(m)
p=H+'smali_classes3/com/turntable/player/FileTools.smali';s=open(p).read()
a='''    if-eqz v0, :cond_1

    if-nez p3, :cond_0

'''
assert s.count(a)==1
s=s.replace(a,a+'''    invoke-static {p0, v0, p2}, Lcom/turntable/player/MiniPlay;->open(Landroid/app/Activity;Landroid/net/Uri;Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_mini

    const/4 v0, 0x1

    return v0

    :cond_mini
''');open(p,'w').write(s)
p=H+'apktool.yml';y=open(p).read();y=y.replace('versionCode: 63','versionCode: 64').replace("'6.3'","'6.4'");open(p,'w').write(y)
