package com.turntable.player;

import android.app.Activity;
import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.ParcelFileDescriptor;
import android.print.PageRange;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintDocumentInfo;
import android.print.PrintManager;
import android.util.Log;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

/** 해피 문서 인쇄. PDF 는 원본 그대로, 나머지는 화면이 만든 인쇄용 쪽을 안드로이드 인쇄 화면으로 보냄 */
public class DocPrint {
    final Activity a; final WebView w;
    DocPrint(Activity a, WebView w) { this.a = a; this.w = w; }

    /** HWActivity.onCreate 가 부름. 해피 문서에서만 연결 */
    public static void on(Activity a, WebView w) {
        if (a.getClass().getName().endsWith(".DocActivity")) w.addJavascriptInterface(new DocPrint(a, w), "HP");
    }

    static String name(String s) {
        s = s == null ? "" : s.replaceAll("[\\\\/:*?\"<>|\\p{Cntrl}]", " ").trim();
        return s.isEmpty() ? "해피 문서" : s.length() > 80 ? s.substring(0, 80) : s;
    }
    boolean start(final String title, final PrintDocumentAdapter ad, final boolean land) {
        final PrintManager pm = (PrintManager) a.getSystemService(Context.PRINT_SERVICE);
        if (pm == null || a.isFinishing()) return false;
        PrintAttributes.MediaSize m = PrintAttributes.MediaSize.ISO_A4;
        pm.print(title, ad, new PrintAttributes.Builder().setMediaSize(land ? m.asLandscape() : m.asPortrait())
            .setMinMargins(PrintAttributes.Margins.NO_MARGINS).setColorMode(PrintAttributes.COLOR_MODE_COLOR).build());
        return true;
    }
    void fail() { w.evaluateJavascript("window.hwPrintFail&&hwPrintFail()", null); }

    @JavascriptInterface public void web(final String title, final boolean land) {
        a.runOnUiThread(new Runnable() { public void run() {
            try { String n = name(title); if (!start(n, w.createPrintDocumentAdapter(n), land)) fail(); } catch (Throwable t) { Log.e("DocPrint", "web", t); fail(); }
        } });
    }
    /** 원본을 앱 안에 복사해 두고 인쇄: 뷰어가 파일을 닫거나 열람 권한이 끝나도 안전 */
    @JavascriptInterface public void pdf(final String uri, final String title, final int pages, final boolean land) {
        new Thread(new Runnable() { public void run() {
            final File f = copy(uri);
            a.runOnUiThread(new Runnable() { public void run() {
                try { if (f == null || !start(name(title), new Pdf(f, name(title), pages), land)) fail(); } catch (Throwable t) { Log.e("DocPrint", "pdf", t); fail(); }
            } });
        } }).start();
    }
    File copy(String uri) {
        File d = new File(a.getCacheDir(), "print"); d.mkdirs();
        File[] old = d.listFiles(); if (old != null) for (File o : old) if (o.lastModified() < System.currentTimeMillis() - 3600000L) o.delete();
        File f = new File(d, System.nanoTime() + ".pdf");
        for (int k = 0; k < 2; k++) try (InputStream i = k == 0 ? open(uri) : viewer(); OutputStream o = new FileOutputStream(f)) {
            byte[] b = new byte[65536]; int n; long all = 0;
            while ((n = i.read(b)) > 0) { o.write(b, 0, n); all += n; }
            if (all > 0) return f;
        } catch (Throwable t) { Log.w("DocPrint", "copy " + k, t); }
        f.delete(); return null;
    }
    InputStream open(String s) throws Exception {
        Uri u = s.startsWith("/") ? Uri.fromFile(new File(s)) : Uri.parse(s);
        InputStream i = a.getContentResolver().openInputStream(u); if (i == null) throw new java.io.IOException(); return i;
    }
    /** 주소로 못 열 때만: 화면에 열려 있는 파일을 씀 */
    InputStream viewer() throws Exception {
        ParcelFileDescriptor p = (ParcelFileDescriptor) Class.forName("com.turntable.player.HWBridge").getField("pfd").get(null);
        InputStream i = new ParcelFileDescriptor.AutoCloseInputStream(p.dup()); ((FileInputStream) i).getChannel().position(0); return i;
    }

    static class Pdf extends PrintDocumentAdapter {
        final File f; final String n; final int pages;
        Pdf(File f, String n, int pages) { this.f = f; this.n = n; this.pages = pages; }
        @Override public void onLayout(PrintAttributes o, PrintAttributes q, CancellationSignal s, LayoutResultCallback cb, Bundle x) {
            if (s.isCanceled()) { cb.onLayoutCancelled(); return; }
            cb.onLayoutFinished(new PrintDocumentInfo.Builder(n.toLowerCase().endsWith(".pdf") ? n : n + ".pdf")
                .setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT).setPageCount(pages > 0 ? pages : PrintDocumentInfo.PAGE_COUNT_UNKNOWN).build(), false);
        }
        @Override public void onWrite(PageRange[] r, final ParcelFileDescriptor d, final CancellationSignal s, final WriteResultCallback cb) {
            new Thread(new Runnable() { public void run() {
                try (InputStream i = new FileInputStream(f); OutputStream o = new FileOutputStream(d.getFileDescriptor())) {
                    byte[] b = new byte[65536]; int k;
                    while ((k = i.read(b)) > 0) { if (s.isCanceled()) { cb.onWriteCancelled(); return; } o.write(b, 0, k); }
                    o.flush(); cb.onWriteFinished(new PageRange[]{PageRange.ALL_PAGES});
                } catch (Throwable t) { cb.onWriteFailed("파일을 읽지 못했어요"); }
            } }).start();
        }
    }
}
