package com.turntable.player;

import android.content.Context;
import android.content.SharedPreferences;
import android.net.Uri;
import android.util.Log;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.BufferedInputStream;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.atomic.AtomicInteger;
import org.json.JSONArray;
import org.json.JSONObject;

/** 해피 인터넷 광고 차단. 방문한 주소는 기기 밖으로 보내지 않음 */
public class AdBlock {
    /** 이 주소와 그 아래 주소를 모두 막음 */
    static final Set<String> TREE = new HashSet<>(Arrays.asList("doubleclick.net", "googlesyndication.com", "googleadservices.com", "amazon-adsystem.com", "criteo.com", "criteo.net",
        "taboola.com", "outbrain.com", "dable.io", "adop.cc", "mobon.net", "mediacategory.com", "realclick.co.kr", "veta.naver.com", "ad.daum.net", "adnxs.com", "rubiconproject.com",
        "pubmatic.com", "openx.net", "smartadserver.com", "teads.tv", "popads.net", "propellerads.com", "adsterra.com", "exoclick.com", "moatads.com", "adpopcorn.com", "tenping.kr",
        "cauly.co.kr", "acrosspf.com", "interworksmedia.co.kr", "ad4989.co.kr", "mgid.com", "revcontent.com", "zemanta.com"));
    static final String CSS = "ins.adsbygoogle,ins.kakao_ad_area,[id^=google_ads_iframe],[id^=div-gpt-ad],iframe[src*='doubleclick.net'],iframe[src*='googlesyndication.com'],iframe[src*='ad.daum.net'],[id^=dablewidget],[id^=taboola-],.OUTBRAIN{display:none!important}";
    static volatile long[] hosts; static volatile boolean on = true; static volatile String page = "";
    static volatile Set<String> off = Collections.emptySet(); static final AtomicInteger n = new AtomicInteger(); static SharedPreferences sp;

    /** MainActivity 가 웹 화면을 만들 때 부름 */
    public static void init(Context c, WebView w) {
        w.addJavascriptInterface(new AdBlock(), "AdB"); final Context a = c.getApplicationContext();
        new Thread(new Runnable() { public void run() {
            prefs(a);
            try (DataInputStream i = new DataInputStream(new BufferedInputStream(a.getAssets().open("adhosts.bin"), 65536))) {
                long[] h = new long[i.available() / 8]; byte[] b = new byte[h.length * 8]; i.readFully(b); java.nio.ByteBuffer.wrap(b).asLongBuffer().get(h); hosts = h;
            } catch (Throwable t) { Log.w("AdBlock", "list", t); }
        } }).start();
    }
    static synchronized void prefs(Context a) {
        if (sp != null) return; SharedPreferences s = a.getSharedPreferences("adblock", 0);
        on = s.getBoolean("on", true); off = new HashSet<>(s.getStringSet("off", Collections.<String>emptySet())); sp = s;
    }
    static String host(String u) { try { String h = Uri.parse(u).getHost(); return h == null ? "" : h.toLowerCase(Locale.ROOT); } catch (Throwable t) { return ""; } }
    static String site(String h) { return h.startsWith("www.") ? h.substring(4) : h.startsWith("m.") ? h.substring(2) : h; }
    static long hash(String s) { long x = 0xcbf29ce484222325L; for (int i = 0; i < s.length(); i++) { x ^= s.charAt(i); x *= 0x100000001b3L; } return x; }
    static boolean active() { return on && !off.contains(site(page)); }
    static boolean ad(String h, String path) {
        if (h.isEmpty()) return false; long[] l = hosts;
        if (l != null && Arrays.binarySearch(l, hash(h)) >= 0) return true;
        for (String s = h; ; ) { if (TREE.contains(s)) return true; int i = s.indexOf('.'); if (i < 0) break; s = s.substring(i + 1); }
        return h.equals("t1.daumcdn.net") && (path.startsWith("/kas/") || path.startsWith("/adfit/")) || h.equals("ssl.pstatic.net") && path.startsWith("/tveta/") || h.equals("www.google.com") && path.startsWith("/pagead/");
    }
    public static WebResourceResponse req(WebView w, WebResourceRequest r) {
        try {
            Uri u = r.getUrl(); String s = u.getScheme(); if (!"https".equals(s) && !"http".equals(s)) return null;
            String h = host(u.toString());
            if (r.isForMainFrame()) { page = h; n.set(0); return null; }
            if (!active()) return null; String p = u.getPath();
            if (!ad(h, p == null ? "" : p) || ad(page, "")) return null;
            n.incrementAndGet(); WebResourceResponse x = new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
            x.setResponseHeaders(Collections.singletonMap("Access-Control-Allow-Origin", "*")); return x;
        } catch (Throwable t) { return null; }
    }
    /** 페이지를 열기 시작할 때와 다 열었을 때: 남은 광고 자리 숨기기 */
    public static void css(WebView w, String url) {
        try {
            String h = host(url); if (!h.isEmpty()) page = h; if (!active()) return;
            w.evaluateJavascript("(function(){try{var d=document,i='hm-adb';if(d.getElementById(i)||!d.documentElement)return;var s=d.createElement('style');s.id=i;s.textContent=\"" + CSS + "\";(d.head||d.documentElement).appendChild(s)}catch(e){}})()", null);
        } catch (Throwable t) { }
    }
    @JavascriptInterface public String get() {
        try { return new JSONObject().put("on", on).put("n", n.get()).put("site", site(page)).put("ok", !off.contains(site(page))).put("off", new JSONArray(off)).toString(); } catch (Throwable t) { return "{}"; }
    }
    @JavascriptInterface public void set(boolean v) { on = v; if (sp != null) sp.edit().putBoolean("on", v).apply(); }
    @JavascriptInterface public void site(String url, boolean block) {
        String h = site(host(url)); if (h.isEmpty()) return; Set<String> o = new HashSet<>(off); if (block) o.remove(h); else o.add(h); off = o; if (sp != null) sp.edit().putStringSet("off", o).apply();
    }
}
