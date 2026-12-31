"""Build unsigned HappyMusic 6.6 from the pinned 6.4 release. No signing material in CI."""
import os, subprocess, hashlib, pathlib, zipfile, shutil
from pathlib import Path
def run(*args):
    subprocess.run(args,check=True)
def check(path,digest):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
def patch(path,old,new):
    path=Path(path)
    data=path.read_text(encoding='utf8')
    assert data.count(old)==1,old
    path.write_text(data.replace(old,new),encoding='utf8')

base='apk/HappyMusic-v6.4.apk'
check(base,'011b5bff09d1f6f37a0ad5efb1a64c24d10c3695e01642c6fd695e2ae7cb099a')
sdk=Path(os.environ['ANDROID_HOME'])
bt=sdk/'build-tools/35.0.0'
jar=sdk/'platforms/android-35/android.jar'
run('curl','-fsSL','--retry','3','https://github.com/iBotPeaches/Apktool/releases/download/v2.11.1/apktool_2.11.1.jar','-o','apktool.jar')
check('apktool.jar','56d59c524fc764263ba8d345754d8daf55b1887818b15cd3b594f555d249e2db')
run('java','-jar','apktool.jar','d',base,'-o','decoded')
patch('decoded/apktool.yml','versionCode: 64','versionCode: 66')
patch('decoded/apktool.yml','versionName: 6.4','versionName: 6.6')
p='decoded/smali_classes3/com/turntable/player/HWActivity.smali'
mark='    invoke-virtual {p0, v2}, Landroid/app/Activity;->setContentView(Landroid/view/View;)V'
patch(p,mark,'    invoke-static {p0, v2}, Lcom/turntable/player/DocsPrint;->install(Landroid/app/Activity;Landroid/webkit/WebView;)V\n\n'+mark)
# PdfRenderer takes ownership and may detach its input descriptor on API 35+.
# Keep the original in HWBridge until pdfClose and hand a duplicate to the renderer.
bridge='decoded/smali_classes3/com/turntable/player/HWBridge.smali'
renderer='    new-instance v1, Landroid/graphics/pdf/PdfRenderer;'
patch(bridge, renderer, """    invoke-virtual {v0}, Landroid/os/ParcelFileDescriptor;->dup()Landroid/os/ParcelFileDescriptor;
    move-result-object v0

"""+renderer)
html='decoded/assets/docs.html'
patch(html,'</style>',r"""@media print {
  body > :not(#vw), #vw > :not(#body), .note {display:none!important}
  html,body,#vw,#body,#slides,.sv,.pad,#zm,.txw {
    display:block!important; position:static!important; height:auto!important; min-height:0!important;
    width:auto!important; overflow:visible!important; transform:none!important; zoom:1!important;
    margin:0!important; padding:0!important; background:white!important; color:black!important
  }
  #vw * {filter:none!important;box-shadow:none!important;-webkit-print-color-adjust:exact}
  #body .pg,#body .sld,#body table.xl {zoom:var(--print-scale,1)!important;margin:0 auto!important}
  .pg+.pg,.sv+.sv {break-before:page}
  #body .txw {padding:8mm!important}
  #body pre {white-space:pre-wrap!important;overflow-wrap:anywhere;overflow:visible!important}
  #body table.xl * {position:static!important}
  tr,img {break-inside:avoid}
}
</style>""")
menu="  it.push(['공유',"
patch(html,menu,r"""  if(['pdf','page','text','grid','slides'].includes(k) && !FAKEPDF.has(V.u))
    it.push([k==='grid'?'인쇄 (현재 시트)':'인쇄',()=>{
      if(!window.DocsPrint) return toast('앱을 업데이트해 주세요');
      const landscape=k==='slides'||k==='grid'||(k==='page'&&V.P.w>V.P.h);
      const w=landscape?1090:765, h=landscape?760:1090;
      body.querySelectorAll('.pg,.sld,table.xl').forEach(el=>{
        const z=Math.min(1,w/Math.max(1,el.offsetWidth),k==='grid'?1:h/Math.max(1,el.offsetHeight));
        el.style.setProperty('--print-scale',String(z));
      });
      window.DocsPrint.start(V.n||'해피 문서',k==='pdf',!!landscape);
    }]);
"""+menu)
Path('DocsPrint.java').write_text(r"""package com.turntable.player;
import android.app.Activity;
import android.os.*;
import android.print.*;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;

public final class DocsPrint {
    private final Activity activity;
    private final WebView view;
    private DocsPrint(Activity a, WebView v) { activity=a; view=v; }
    public static void install(Activity a, WebView v) {
        if (a.getClass().getName().equals("com.turntable.player.DocActivity"))
            v.addJavascriptInterface(new DocsPrint(a,v),"DocsPrint");
    }
    @JavascriptInterface public void start(String name, boolean pdf, boolean landscape) {
        activity.runOnUiThread(() -> {
            if(activity.isFinishing() || activity.isDestroyed() ||
               !"file:///android_asset/docs.html".equals(view.getUrl())) return;
            ParcelFileDescriptor fd=null;
            try {
                String title=name==null || name.trim().isEmpty() ? "해피 문서" : name;
                PrintManager pm=(PrintManager)activity.getSystemService(Activity.PRINT_SERVICE);
                PrintAttributes.MediaSize size=PrintAttributes.MediaSize.ISO_A4;
                PrintAttributes attrs=new PrintAttributes.Builder()
                    .setMediaSize(landscape ? size.asLandscape() : size)
                    .setMinMargins(PrintAttributes.Margins.NO_MARGINS).build();
                PrintDocumentAdapter adapter;
                if(pdf) {
                    ParcelFileDescriptor source=(ParcelFileDescriptor)Class.forName(
                        "com.turntable.player.HWBridge").getField("pfd").get(null);
                    fd=ParcelFileDescriptor.dup(source.getFileDescriptor());
                    adapter=new OriginalPdf(fd,title);
                } else adapter=view.createPrintDocumentAdapter(title);
                if(pm==null || pm.print(title,adapter,attrs)==null)
                    throw new IllegalStateException("No print job");
            } catch(Exception e) {
                if(fd!=null) try { fd.close(); } catch(IOException ignored) {}
                android.util.Log.e("DocsPrint","Unable to start job",e);
                String message=pdf && fd==null ? "PDF를 다시 열고 인쇄해 주세요." :
                    "Android 인쇄 화면을 열 수 없어요. 설정에서 인쇄 스풀러를 확인해 주세요.";
                Toast.makeText(activity,message,Toast.LENGTH_LONG).show();
            }
        });
    }
    // Copy the open PDF directly. Positional reads leave the viewer's offset intact.
    private static final class OriginalPdf extends PrintDocumentAdapter {
        private final ParcelFileDescriptor.AutoCloseInputStream input;
        private final String name;
        OriginalPdf(ParcelFileDescriptor fd,String title) {
            input=new ParcelFileDescriptor.AutoCloseInputStream(fd);
            name=title;
        }
        public void onLayout(PrintAttributes old, PrintAttributes attrs,
                CancellationSignal cancel, LayoutResultCallback cb, Bundle extras) {
            if(cancel.isCanceled()) { cb.onLayoutCancelled(); return; }
            cb.onLayoutFinished(new PrintDocumentInfo.Builder(name)
                .setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT)
                .setPageCount(PrintDocumentInfo.PAGE_COUNT_UNKNOWN).build(),false);
        }
        public void onWrite(PageRange[] ranges,ParcelFileDescriptor dest,
                CancellationSignal cancel,WriteResultCallback cb) {
            new Thread(() -> {
                try (OutputStream out=new ParcelFileDescriptor.AutoCloseOutputStream(dest)) {
                    FileChannel src=input.getChannel();
                    byte[] buf=new byte[65536];
                    long pos=0;
                    while(!cancel.isCanceled()) {
                        int n=src.read(ByteBuffer.wrap(buf),pos);
                        if(n<0) break;
                        if(n==0) throw new IOException();
                        out.write(buf,0,n);
                        pos+=n;
                    }
                    if(pos==0 && !cancel.isCanceled()) throw new IOException();
                } catch(Exception e) {
                    if(cancel.isCanceled()) cb.onWriteCancelled();
                    else cb.onWriteFailed("PDF를 읽을 수 없어요.");
                    return;
                }
                if(cancel.isCanceled()) cb.onWriteCancelled();
                else cb.onWriteFinished(new PageRange[]{PageRange.ALL_PAGES});
            },"PrintPDF").start();
        }
        public void onFinish() {
            try { input.close(); } catch(IOException ignored) {}
        }
    }
}
""",encoding='utf8')
run('javac','-encoding','UTF-8','--release','8','-cp',jar,'-d','out','DocsPrint.java')
run('jar','cf','print.jar','-C','out','.')
run(bt/'d8','--lib',jar,'--min-api','26','--output','print.zip','print.jar')
with zipfile.ZipFile('print.zip') as z:
    Path('decoded/classes6.dex').write_bytes(z.read('classes.dex'))
run('java','-jar','apktool.jar','b','decoded','-o','raw.apk')
with zipfile.ZipFile('raw.apk','a') as z:
    if 'classes6.dex' not in z.namelist():
        z.write('decoded/classes6.dex','classes6.dex')
run(bt/'zipalign','-P','16','-f','4','raw.apk','unsigned.apk')
with zipfile.ZipFile('unsigned.apk') as z:
    assert z.testzip() is None
    assert b'DocsPrint' in z.read('classes3.dex') and b'DocsPrint' in z.read('classes6.dex')
    assert '인쇄 (현재 시트)' in z.read(html[8:]).decode()
    for i,js in enumerate(__import__('re').findall(r'<script>(.*?)</script>',z.read(html[8:]).decode(),16)):
        Path('check.js').write_text(js)
        run('node','--check','check.js')
info=subprocess.check_output([bt/'aapt','dump','badging','unsigned.apk'],text=True).splitlines()[0]
print(info)
assert "name='com.happymusic.app'" in info and "versionCode='66'" in info and "versionName='6.6'" in info
print(hashlib.sha256(Path('unsigned.apk').read_bytes()).hexdigest())
