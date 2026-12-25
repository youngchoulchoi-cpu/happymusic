package com.turntable.player;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.webkit.SslErrorHandler;
import android.webkit.URLUtil;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import java.util.Locale;
/** 해피 인터넷 보안: 다른 앱 몰래 열기 · 설치 파일 · 잘못된 인증서 막기 */
public class Sec {
  static String last = "", okDl = "", up = "";
  static long upAt;
  static boolean asking;
  static boolean ko() { return "ko".equals(Locale.getDefault().getLanguage()); }
  static String host(String u) { try { String h = Uri.parse(u).getHost(); return h == null ? "" : h.toLowerCase(Locale.ROOT); } catch (Throwable e) { return ""; } }
  public static void harden(WebSettings s) {
    s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setAllowFileAccessFromFileURLs(false); s.setAllowUniversalAccessFromFileURLs(false);
    s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    if (Build.VERSION.SDK_INT >= 26) s.setSafeBrowsingEnabled(true);
  }
  /** true = 웹 화면이 직접 열지 않음 */
  public static boolean over(final WebView v, WebResourceRequest q) {
    final Uri u = q.getUrl(); String s = u.getScheme() == null ? "" : u.getScheme().toLowerCase(Locale.ROOT);
    if (s.equals("http") && q.isForMainFrame()) { // 암호화된 주소로 바꿔 엶. 같은 주소로 되돌아오면 한 번만
      String h = "https" + u.toString().substring(4); long now = System.currentTimeMillis();
      if (h.equals(up) && now - upAt < 8000) return false;
      up = h; upAt = now; last = h; v.loadUrl(h); return true;
    }
    if (s.isEmpty() || s.equals("http") || s.equals("https")) { if (q.isForMainFrame()) last = u.toString(); return false; }
    if (s.equals("about") || s.equals("blob") || s.equals("data")) return false;
    if (s.equals("javascript") || s.equals("file") || s.equals("content")) return true;
    final MainActivity a = MainActivity.inst; if (a == null) return true;
    final Intent i; String fb = null;
    try {
      if (s.equals("intent") || s.equals("android-app")) {
        i = Intent.parseUri(u.toString(), Intent.URI_INTENT_SCHEME); fb = i.getStringExtra("browser_fallback_url");
        // 웹 페이지가 앱 안쪽 화면을 콕 집어 열거나 파일 권한을 넘겨받지 못하게 함
        i.setComponent(null); i.setSelector(null); i.setClipData(null); i.replaceExtras((android.os.Bundle) null);
        Uri d = i.getData(); String ds = d == null || d.getScheme() == null ? "" : d.getScheme().toLowerCase(Locale.ROOT);
        if (ds.equals("file") || ds.equals("content") || ds.equals("javascript") || a.getPackageName().equals(i.getPackage())) return true;
      } else i = new Intent(Intent.ACTION_VIEW, u);
    } catch (Throwable e) { return true; }
    i.addCategory(Intent.CATEGORY_BROWSABLE); i.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
    final String f = fb != null && (fb.startsWith("https://") || fb.startsWith("http://")) ? fb : null;
    if (q.hasGesture()) { go(a, v, i, f); return true; }
    if (!q.isForMainFrame() || asking) return true; // 광고 틀이 몰래 여는 것은 막음
    asking = true; String h = host(v.getUrl());
    try {
      new AlertDialog.Builder(a).setTitle(ko() ? "다른 앱을 열까요?" : "Open another app?")
        .setMessage(ko() ? h + " 사이트가 다른 앱을 열려고 해요. 직접 누른 것이 아니면 막아 주세요." : h + " wants to open another app.")
        .setPositiveButton(ko() ? "열기" : "Open", (d, w) -> go(a, v, i, f)).setNegativeButton(ko() ? "막기" : "Block", null)
        .setOnDismissListener(d -> asking = false).show();
    } catch (Throwable e) { asking = false; }
    return true;
  }
  static void go(MainActivity a, WebView v, Intent i, String fb) {
    try { a.startActivity(i); } catch (Throwable e) { if (fb != null) try { v.loadUrl(fb); } catch (Throwable x) { } }
  }
  static boolean risky(String n, String mime) {
    if (mime != null && mime.contains("vnd.android.package-archive")) return true;
    return n != null && n.toLowerCase(Locale.ROOT).matches(".*\\.(apk|apks|apkm|xapk|aab|jar|dex|exe|msi|bat|cmd|scr|vbs|ps1)$");
  }
  /** 설치·실행 파일이면 먼저 물어봄. true = 아직 받지 않음 */
  public static boolean ask(final BrDl d, final String url, final String ua, final String cd, final String mime, final long len) {
    if (url != null && url.equals(okDl)) { okDl = ""; return false; }
    final MainActivity a = MainActivity.inst; String n = URLUtil.guessFileName(url, cd, mime);
    if (a == null || !risky(n, mime)) return false;
    try {
      new AlertDialog.Builder(a).setTitle(ko() ? "⚠️ 설치 파일이에요" : "⚠️ This is an app file")
        .setMessage(ko() ? n + "\n" + host(url) + "\n\n나쁜 앱이 들어 있을 수 있어요. 믿을 수 있는 곳에서만 받아 주세요." : n + "\n" + host(url) + "\n\nIt may contain harmful software. Only download from sources you trust.")
        .setPositiveButton(ko() ? "그래도 받기" : "Download anyway", (x, w) -> { okDl = url; d.onDownloadStart(url, ua, cd, mime, len); })
        .setNegativeButton(ko() ? "취소" : "Cancel", null).show();
    } catch (Throwable e) { }
    return true;
  }
  public static void ssl(WebView v, SslErrorHandler h, SslError e) {
    h.cancel(); String u = e == null ? "" : String.valueOf(e.getUrl()), x = host(u);
    if (!x.isEmpty() && (x.equals(host(last)) || x.equals(host(v.getUrl())))) Br.emit("ssl", u, "", 0);
  }
}
