# 6.1: 앱 목록에 해피톡 따로 (한 번만)
H='/home/claude/hmkb/'
p=H+'AndroidManifest.xml';m=open(p).read();assert 'TalkApp' not in m
i=m.index('<activity android:excludeFromRecents="true" android:exported="false" android:name="com.turntable.player.MoveActivity"')
m=m[:i]+'''<activity android:excludeFromRecents="true" android:exported="true" android:icon="@mipmap/ht_launcher" android:label="@string/ht_name" android:name="com.turntable.player.TalkApp" android:noHistory="true" android:roundIcon="@mipmap/ht_launcher" android:taskAffinity="" android:theme="@android:style/Theme.Translucent.NoTitleBar">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
        '''+m[i:];open(p,'w').write(m)
open(H+'res/mipmap-anydpi/ht_launcher.xml','w').write(open(H+'res/mipmap-anydpi/hn_launcher.xml').read().replace('hn_','ht_'))
open(H+'res/drawable/ht_fg.xml','w').write(open('/tmp/ta/t/res/drawable/ic_fg.xml').read())
def add(f,x):
    s=open(H+f).read();s=s.replace('</resources>',x+'\n</resources>');open(H+f,'w').write(s)
add('res/values/colors.xml','    <color name="ht_bg">#ff18b26b</color>');add('res/values/strings.xml','    <string name="ht_name">해피톡</string>')
# 해피뮤직 아이콘을 다시 누르면 음악 화면으로
p=H+'smali_classes3/com/turntable/player/MainActivity.smali';s=open(p).read()
i=s.index('.method protected onNewIntent(');j=s.index('.end method',i);b=s[i:j]
a='''    invoke-virtual {p0, v1}, Lcom/turntable/player/MainActivity;->runJs(Ljava/lang/String;)V

    :cond_0
    return-void
''';assert b.count(a)==1
b=b.replace(a,'''    invoke-virtual {p0, v1}, Lcom/turntable/player/MainActivity;->runJs(Ljava/lang/String;)V

    return-void

    :cond_0
    const-string v0, "android.intent.action.MAIN"

    invoke-virtual {p1}, Landroid/content/Intent;->getAction()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :end

    const-string v1, "window.onHmIcon&&onHmIcon()"

    invoke-virtual {p0, v1}, Lcom/turntable/player/MainActivity;->runJs(Ljava/lang/String;)V

    :end
    return-void
''');open(p,'w').write(s[:i]+b+s[j:])
p=H+'smali_classes3/com/turntable/player/MainActivity.smali'
