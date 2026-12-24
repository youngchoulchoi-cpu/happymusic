import urllib.request,re,subprocess,os,zipfile
R='https://dl.google.com/dl/android/maven2/'
want='''com.google.android.datatransport:transport-api:3.1.0:aar com.google.android.datatransport:transport-backend-cct:3.1.9:aar com.google.android.datatransport:transport-runtime:3.1.9:aar com.google.android.gms:play-services-cloud-messaging:17.2.0:aar com.google.android.gms:play-services-stats:17.0.2:aar com.google.firebase:firebase-annotations:16.2.0:jar com.google.firebase:firebase-common:21.0.0:aar com.google.firebase:firebase-common-ktx:21.0.0:aar com.google.firebase:firebase-components:18.0.0:aar com.google.firebase:firebase-datatransport:18.2.0:aar com.google.firebase:firebase-encoders:17.0.0:jar com.google.firebase:firebase-encoders-json:18.0.0:aar com.google.firebase:firebase-encoders-proto:16.0.0:jar com.google.firebase:firebase-iid-interop:17.1.0:aar com.google.firebase:firebase-installations:17.2.0:aar com.google.firebase:firebase-installations-interop:17.1.1:aar com.google.firebase:firebase-measurement-connector:19.0.0:aar com.google.firebase:firebase-messaging:24.1.2:aar'''.split()
ref='''com.google.android.gms:play-services-base:18.5.0:aar com.google.android.gms:play-services-basement:18.4.0:aar com.google.android.gms:play-services-tasks:18.2.0:aar com.android.tools:r8:8.5.35:jar'''.split()
for x in want+ref:
    g,a,v,t=x.split(':');f=f'dl/{a}-{v}.{t}'
    if not os.path.exists(f):urllib.request.urlretrieve(f"{R}{g.replace('.','/')}/{a}/{v}/{a}-{v}.{t}",f)
    d='jars' if x in want else 'ref';os.makedirs(d,exist_ok=True)
    if t=='aar':
        z=zipfile.ZipFile(f);open(f'{d}/{a}.jar','wb').write(z.read('classes.jar'))
        if x in want:
            r=[n for n in z.namelist() if n.startswith('res/') and not n.endswith('/')];R_=z.read('R.txt').decode() if 'R.txt' in z.namelist() else ''
            print(a,'RES',r,'R',len(R_.split('\n'))-1,'libs',[n for n in z.namelist() if n.endswith('.jar') and n!='classes.jar'])
            open(f'dl/{a}.manifest.xml','wb').write(z.read('AndroidManifest.xml'))
    else:open(f'{d}/{a}.jar','wb').write(open(f,'rb').read())
