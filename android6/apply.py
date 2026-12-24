# 5.35 앱 → 새 패키지 + 푸시 + 이사. (한 번만 실행: hmkb 는 5.35 APK 를 푼 것)
import re,os,shutil,json
H='/home/claude/hmkb/';F='/home/claude/fcm/';NEW='com.happymusic.app'
def rd(p):return open(H+p,encoding='utf8').read()
def wr(p,s):open(H+p,'w',encoding='utf8').write(s)
for d in('com/google/firebase','com/google/android/datatransport'):shutil.rmtree(H+'smali/'+d)
shutil.copy(F+'dex/classes.dex',H+'classes5.dex')
m=rd('AndroidManifest.xml')
m=m.replace('package="com.turntable.player"',f'package="{NEW}"',1)
for a in('hfiles','mlkitinitprovider','androidx-startup','DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'):
    assert f'"com.turntable.player.{a}"' in m,a;m=m.replace(f'"com.turntable.player.{a}"',f'"{NEW}.{a}"')
have=set(re.findall(r'uses-permission android:name="([^"]+)"',m))
add=[x for x in('android.permission.ACCESS_NETWORK_STATE','android.permission.POST_NOTIFICATIONS','android.permission.WAKE_LOCK','com.google.android.c2dm.permission.RECEIVE') if x not in have];print('perms added',add)
i=m.index('<uses-permission');m=m[:i]+''.join(f'<uses-permission android:name="{x}"/>\n    ' for x in add)+m[i:]
REG=['com.google.firebase.messaging.FirebaseMessagingRegistrar','com.google.firebase.installations.FirebaseInstallationsRegistrar','com.google.firebase.datatransport.TransportRegistrar']
app=f'''
        <service android:exported="false" android:name="com.turntable.player.HmFcm"><intent-filter><action android:name="com.google.firebase.MESSAGING_EVENT"/></intent-filter></service>
        <activity android:excludeFromRecents="true" android:exported="false" android:name="com.turntable.player.MoveActivity" android:process=":mv" android:taskAffinity="" android:theme="@android:style/Theme.DeviceDefault.NoActionBar"/>
        <receiver android:exported="true" android:name="com.google.firebase.iid.FirebaseInstanceIdReceiver" android:permission="com.google.android.c2dm.permission.SEND"><intent-filter><action android:name="com.google.android.c2dm.intent.RECEIVE"/></intent-filter><meta-data android:name="com.google.android.gms.cloudmessaging.FINISHED_AFTER_HANDLED" android:value="true"/></receiver>
        <service android:directBootAware="true" android:exported="false" android:name="com.google.firebase.messaging.FirebaseMessagingService"><intent-filter android:priority="-500"><action android:name="com.google.firebase.MESSAGING_EVENT"/></intent-filter></service>
        <service android:directBootAware="true" android:exported="false" android:name="com.google.firebase.components.ComponentDiscoveryService">{''.join(f'<meta-data android:name="com.google.firebase.components:{r}" android:value="com.google.firebase.components.ComponentRegistrar"/>' for r in REG)}</service>
        <provider android:authorities="{NEW}.firebaseinitprovider" android:directBootAware="true" android:exported="false" android:initOrder="100" android:name="com.google.firebase.provider.FirebaseInitProvider"/>
        <meta-data android:name="firebase_analytics_collection_enabled" android:value="false"/>
        <meta-data android:name="firebase_messaging_auto_init_enabled" android:value="false"/>
    '''
assert m.count('</application>')==1;m=m.replace('</application>',app+'</application>')
left=[x for x in re.findall(r'"(com\.turntable\.player[^"]*)"',m)];print('left authorities',[x for x in re.findall(r'authorities="([^"]+)"',m)])
wr('AndroidManifest.xml',m)
g=json.load(open(F+'google-services.json'));c=g['client'][0];assert c['client_info']['android_client_info']['package_name']==NEW
S={'google_app_id':c['client_info']['mobilesdk_app_id'],'gcm_defaultSenderId':g['project_info']['project_number'],'google_api_key':c['api_key'][0]['current_key'],'google_storage_bucket':g['project_info']['storage_bucket'],'project_id':g['project_info']['project_id'],'fcm_fallback_notification_channel_label':'알림'}
s=rd('res/values/strings.xml');
for k,v in S.items():
    assert f'name="{k}"' not in s,k;s=s.replace('</resources>',f'    <string name="{k}">{v}</string>\n</resources>')
wr('res/values/strings.xml',s)
p='smali_classes3/com/turntable/player/HWBridge.smali';s=rd(p);assert s.count('"com.turntable.player.hfiles"')==1;wr(p,s.replace('com.turntable.player.hfiles',NEW+'.hfiles'))
p='res/xml/oc_shortcuts.xml';s=rd(p);wr(p,s.replace('targetPackage="com.turntable.player"',f'targetPackage="{NEW}"'))
p='assets/launcher.html';s=rd(p);n=s.count("'com.turntable.player'");wr(p,s.replace("'com.turntable.player'",f"'{NEW}'"));print('launcher',n)
# 다리(Bridge) 함수
A='''    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
'''
B='Lcom/turntable/player/Bridge;';M='Lcom/turntable/player/MainActivity;';P='Lcom/turntable/player/Push;';V='Lcom/turntable/player/Move;'
p='smali_classes3/com/turntable/player/Bridge.smali';s=rd(p);f=re.search(r'^\.field .*?(\w+):Lcom/turntable/player/MainActivity;',s,re.M)[1];print('field',f)
get=f'    iget-object v0, p0, {B}->{f}:{M}\n'
s+=f'''

# 새 앱(6.0): 패키지 이름 · 푸시 · 이사
.method public pkg()Ljava/lang/String;
    .locals 1
{A}{get}    invoke-virtual {{v0}}, {M}->getPackageName()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public pushOn(Ljava/lang/String;)V
    .locals 1
{A}{get}    invoke-static {{v0, p1}}, {P}->on(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public pushOff()V
    .locals 1
{A}{get}    invoke-static {{v0}}, {P}->off(Landroid/content/Context;)V
    return-void
.end method

.method public pushInfo()Ljava/lang/String;
    .locals 1
{A}{get}    invoke-static {{v0}}, {P}->info(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public movePrep(Ljava/lang/String;)Ljava/lang/String;
    .locals 1
{A}{get}    invoke-static {{v0, p1}}, {V}->prep(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public moveGo()V
    .locals 1
{A}{get}    invoke-static {{v0}}, {V}->go(Landroid/app/Activity;)V
    return-void
.end method
'''
wr(p,s)
y=rd('apktool.yml');y=re.sub(r"versionCode: .*","versionCode: 60",y);y=re.sub(r"versionName: .*","versionName: '6.0'",y);y=re.sub(r'  (firebase-[a-z-]+|transport-[a-z-]+)\.properties: 8\n','',y);wr('apktool.yml',y)
for x in os.listdir(H+'unknown'):
    if x.startswith(('firebase-','transport-')):os.remove(H+'unknown/'+x)
