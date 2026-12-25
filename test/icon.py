exec(open('sec.py').read().split("sh('am start")[0])
print(sh('cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER | grep happymusic'))
def wait(x,n=60):
    for i in range(n):
        try:
            w=conn('com.happymusic.app')
            if ev(w,x) is True:return w
        except Exception:pass
        time.sleep(3)
    print('TIMEOUT',x)
L='am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -n com.happymusic.app/com.turntable.player.'
sh('am force-stop com.happymusic.app');sh(L+'TalkApp');w=wait("window.__ready===true&&!document.getElementById('talk').hidden");print('cold start from talk icon -> talk open',bool(w))
top=lambda:re.findall(r'mResumedActivity: .*? (\S+/\S+)',sh('dumpsys activity activities'))
sh('input keyevent 4');time.sleep(4);print('back ->',top(),'talk hidden',ev(w,"document.getElementById('talk').hidden"))
sh(L+'MainActivity');time.sleep(4);print('music icon -> talk hidden',ev(w,"document.getElementById('talk').hidden"),top())
sh(L+'TalkApp');time.sleep(5);print('talk icon (app running) -> talk hidden',ev(w,"document.getElementById('talk').hidden"),top())
sh('input keyevent 3');time.sleep(2);sh(L+'MainActivity');time.sleep(4);print('home, then music icon -> talk hidden',ev(w,"document.getElementById('talk').hidden"),top())
ev(w,"__tk.openTalk('chats');1");time.sleep(1);sh('input keyevent 4');time.sleep(3);print('opened inside music, back -> stays in app',top(),ev(w,"document.getElementById('talk').hidden"))
x=run(w,'d');tap(x,'DOWNLOAD ANYWAY');time.sleep(8)
print(sh("content query --uri content://downloads/all_downloads --projection _id:title:status 2>&1 | tail -4"));print(sh('ls -la /sdcard/Download; logcat -d | grep -iE "VerifyError|FATAL EXC" | tail -3'))
