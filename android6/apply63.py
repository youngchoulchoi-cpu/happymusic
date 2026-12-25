# 6.2 → 6.3 (한 번만): API 37
H='/home/claude/hmkb/'
p=H+'AndroidManifest.xml';m=open(p).read();assert 'player.Edge"' not in m
m=m.replace('<application ','<application android:enableOnBackInvokedCallback="false" ',1)
pr=''.join(f'\n        <provider android:authorities="com.happymusic.app.{a}" android:exported="false" android:name="com.turntable.player.{c}"{x}/>' for c,a,x in(('Edge','edge',' android:initOrder="200"'),('EdgeKb','edgekb',' android:process=":kb"'),('EdgeMv','edgemv',' android:process=":mv"')))
i=m.index('>',m.index('<application '))+1
m=m[:i]+''+pr+m[i:]
open(p,'w').write(m)
p=H+'smali_classes3/com/turntable/player/BarTask.smali';s=open(p).read()
a='    invoke-virtual {v0, v2}, Landroid/view/Window;->setStatusBarColor(I)V\n';assert s.count(a)==1
s=s.replace(a,'    iget-object v1, p0, Lcom/turntable/player/BarTask;->a:Lcom/turntable/player/MainActivity;\n\n    invoke-static {v1, v2}, Lcom/turntable/player/Edge;->bar(Landroid/app/Activity;I)V\n\n'+a);open(p,'w').write(s)
p=H+'apktool.yml';y=open(p).read();y=y.replace('targetSdkVersion: 34','targetSdkVersion: 37').replace('versionCode: 62','versionCode: 63').replace("'6.2'","'6.3'");open(p,'w').write(y)
