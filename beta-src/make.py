#!/usr/bin/env python3
"""정식 앱 소스(hmkb) → 해피뮤직 베타(com.happymusic.beta, API 38). beta/make.py <버전> <버전코드>"""
import shutil,re,sys,os,glob
from PIL import Image,ImageDraw,ImageFont
V,C=sys.argv[1:3];S='/home/claude/hmkb';D='/home/claude/hmkb_beta';A,B='com.happymusic.app','com.happymusic.beta'
shutil.rmtree(D,ignore_errors=True);shutil.copytree(S,D,ignore=shutil.ignore_patterns('build','dist'))
def sub(f,*L):
    s=open(D+'/'+f).read()
    for a,b,n in L:
        c=s.count(a);assert c==n if n else c,(f,a,c);s=s.replace(a,b)
    open(D+'/'+f,'w').write(s)
y=open(D+'/apktool.yml').read();y=re.sub(r'versionCode: \d+','versionCode: '+C,y);y=re.sub(r"versionName: '[^']*'",f"versionName: '{V}'",y);y=re.sub(r'targetSdkVersion: \d+','targetSdkVersion: 38',y);open(D+'/apktool.yml','w').write(y)
m=open(D+'/AndroidManifest.xml').read().replace(A,B)
m=m.replace('android:label="해피뮤직"','android:label="해피뮤직 베타"').replace('android:label="해피뮤직 플레이어"','android:label="해피뮤직 베타 플레이어"').replace('android:label="해피 클리너"','android:label="해피 클리너 베타"').replace('android:label="해피뮤직 삭제 방지"','android:label="해피뮤직 베타 삭제 방지"')
assert m.count('android:scheme="happymusic"')==1;m=m.replace('android:scheme="happymusic"','android:scheme="happymusicbeta"')
# 앱 목록에는 해피뮤직 베타 하나만. 갤러리·런처 같은 아이콘은 정식 앱과 겹치므로 뺌 (앱 안에서는 열림)
def act(x):
    t=x[0]
    if 'android:name="com.turntable.player.MainActivity"' in t.split('>')[0]:return t
    return re.sub(r'<intent-filter[^>]*>(?:(?!</intent-filter>).)*?category\.(?:LAUNCHER|HOME)"(?:(?!</intent-filter>).)*?</intent-filter>','',t,flags=re.S)
m=re.sub(r'<activity [^>]*?(?<!/)>.*?</activity>',act,m,flags=re.S);assert m.count('category.LAUNCHER')==1 and 'category.HOME' not in m,(m.count('category.LAUNCHER'),m.count('category.HOME'));assert A not in m
open(D+'/AndroidManifest.xml','w').write(m)
s=open(D+'/res/values/strings.xml').read();s=re.sub(r'(<string name="(?:app_name|ime_name|h[a-z]_name|hm_app_name|oc_app_name)">)([^<]+)(</string>)',r'\1\2 베타\3',s);open(D+'/res/values/strings.xml','w').write(s)
sub('res/xml/oc_shortcuts.xml',(A,B,0));sub('assets/launcher.html',(A,B,0))
for f in glob.glob(D+'/smali*/**/*.smali',recursive=True):
    t=open(f).read()
    if A in t:open(f,'w').write(t.replace(A,B))
# 아이콘: 주황 바탕 + BETA 띠
k=432;i=Image.new('RGBA',(k,k));d=ImageDraw.Draw(i);F=next(x for x in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',*glob.glob('/usr/share/fonts/**/*Bold*.tt*',recursive=True)) if os.path.exists(x));ft=ImageFont.truetype(F,54)
d.rounded_rectangle((104,268,328,342),22,fill='#ffffff',outline='#0a0b10',width=6);d.text((216,305),'BETA',font=ft,fill='#d9480f',anchor='mm')
os.makedirs(D+'/res/drawable-nodpi',exist_ok=True);i.save(D+'/res/drawable-nodpi/hm_beta_tag.png')
open(D+'/res/drawable/hm_beta_fg.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:drawable="@drawable/ic_fg"/><item android:drawable="@drawable/hm_beta_tag"/></layer-list>\n')
c=open(D+'/res/values/colors.xml').read();assert '</resources>' in c;open(D+'/res/values/colors.xml','w').write(c.replace('</resources>','    <color name="hm_beta_bg">#ffff7a1a</color>\n</resources>'))
open(D+'/res/mipmap-anydpi/hm_launcher.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/hm_beta_bg"/><foreground android:drawable="@drawable/hm_beta_fg"/></adaptive-icon>\n')
print('ok')
