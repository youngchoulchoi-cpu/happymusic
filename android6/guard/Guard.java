package com.turntable.player;

import android.app.Activity;
import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;
import android.util.Log;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONObject;

/** 해피 백신(누를 때만 검사). 검사는 폰 안에서만 하고, 앱 목록이나 파일을 밖으로 보내지 않음 */
public class Guard {
    static final String DB_URL = "https://raw.githubusercontent.com/youngchoulchoi-cpu/happymusic/main/av/db.json", TAG = "Guard";
    static final Set<String> STORES = new HashSet<>(Arrays.asList("com.android.vending", "com.sec.android.app.samsungapps", "com.skt.skaf.A000Z00040", "com.kt.olleh.storefront", "com.lguplus.appstore", "com.amazon.venezia",
        "com.sec.android.easyMover", "com.google.android.apps.restore"));
    /** 스토어 밖에서 깔렸는데 이런 이름이면 사칭을 의심 */
    static final String[] FAKE = {"경찰청", "검찰", "금융감독원", "금감원", "국민은행", "신한은행", "우리은행", "하나은행", "기업은행", "농협", "카카오뱅크", "케이뱅크", "저축은행", "건강보험", "건강검진", "택배", "대한통운", "우체국",
        "정부24", "민원24", "청첩장", "부고장", "교통민원", "이파인", "Play 스토어", "플레이 스토어", "Play Store", "시티즌코난"};
    static final ExecutorService EX = Executors.newSingleThreadExecutor();
    static Map<String, String> dbPk = Collections.emptyMap(); static Set<String> dbCt = Collections.emptySet(), dbS1 = Collections.emptySet(); static String dbDate = ""; static long dbV;
    static volatile boolean busy, stop;
    final Context c;
    Guard(Context x) { c = x; }

    public static void init(Context x, WebView w) {
        final Context a = x.getApplicationContext(); w.addJavascriptInterface(new Guard(a), "AV");
    }
    static SharedPreferences sp(Context c) { return c.getSharedPreferences("guard", 0); }
    /* ---------- 악성 앱 자료 ---------- */
    static byte[] read(InputStream i, int max) throws Exception { try { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; for (int n; (n = i.read(b)) > 0; ) { o.write(b, 0, n); if (o.size() > max) throw new Exception("big"); } return o.toByteArray(); } finally { i.close(); } }
    static synchronized boolean parse(byte[] b) throws Exception {
        JSONObject j = new JSONObject(new String(b, "UTF-8")); long v = j.getLong("v"); if (v <= dbV) return false;
        JSONObject p = j.getJSONObject("pk"); if (p.length() < 100) return false; Map<String, String> m = new HashMap<>(); for (java.util.Iterator<String> k = p.keys(); k.hasNext(); ) { String s = k.next(); m.put(s, p.getString(s)); }
        Set<String> ct = set(j.getJSONArray("ct")), s1 = set(j.getJSONArray("s1")); dbPk = m; dbCt = ct; dbS1 = s1; dbDate = j.optString("date"); dbV = v; return true;
    }
    static Set<String> set(JSONArray a) throws Exception { Set<String> s = new HashSet<>(); for (int i = 0; i < a.length(); i++) s.add(a.getString(i)); return s; }
    static void db(Context c) {
        if (dbV == 0) { try { parse(read(c.getAssets().open("avdb.json"), 8 << 20)); } catch (Throwable t) { Log.w(TAG, "db", t); }
            File f = new File(c.getFilesDir(), "avdb.json"); if (f.exists()) try { parse(read(new FileInputStream(f), 8 << 20)); } catch (Throwable t) { f.delete(); } }
    }
    static boolean dbUpdate(Context c) {
        db(c); long now = System.currentTimeMillis(); if (Math.abs(now - sp(c).getLong("dbt", 0)) < 6 * 3600000L) return true;
        try {
            HttpURLConnection h = (HttpURLConnection) new URL(DB_URL).openConnection(); h.setConnectTimeout(8000); h.setReadTimeout(15000); if (h.getResponseCode() != 200) return false;
            byte[] b = read(h.getInputStream(), 8 << 20); sp(c).edit().putLong("dbt", now).apply();
            if (!parse(b)) return true; File t = new File(c.getFilesDir(), "avdb.tmp"); FileOutputStream o = new FileOutputStream(t); o.write(b); o.close(); t.renameTo(new File(c.getFilesDir(), "avdb.json")); return true;
        } catch (Throwable t) { return false; }
    }

    /* ---------- 검사 ---------- */
    static String hex(byte[] b) { StringBuilder s = new StringBuilder(); for (byte x : b) s.append(Character.forDigit(x >> 4 & 15, 16)).append(Character.forDigit(x & 15, 16)); return s.toString().toUpperCase(java.util.Locale.ROOT); }
    static String sha1(byte[] b) { try { return hex(MessageDigest.getInstance("SHA-1").digest(b)); } catch (Exception e) { return ""; } }
    static String sha1(File f) { try (FileInputStream i = new FileInputStream(f)) { MessageDigest m = MessageDigest.getInstance("SHA-1"); byte[] b = new byte[131072]; for (int n; (n = i.read(b)) > 0; ) { if (stop) return ""; m.update(b, 0, n); } return hex(m.digest()); } catch (Exception e) { return ""; } }
    static int sigFlag() { return Build.VERSION.SDK_INT >= 28 ? PackageManager.GET_SIGNING_CERTIFICATES : PackageManager.GET_SIGNATURES; }
    static Set<String> certs(PackageInfo p) {
        Set<String> s = new HashSet<>(); Signature[] g = p.signatures;
        if (Build.VERSION.SDK_INT >= 28 && p.signingInfo != null) g = p.signingInfo.hasMultipleSigners() ? p.signingInfo.getApkContentsSigners() : p.signingInfo.getSigningCertificateHistory();
        if (g != null) for (Signature x : g) s.add(sha1(x.toByteArray())); return s;
    }
    static Set<String> mine; static synchronized Set<String> mine(Context c) { if (mine == null) try { mine = certs(c.getPackageManager().getPackageInfo(c.getPackageName(), sigFlag())); } catch (Exception e) { return Collections.emptySet(); } return mine; }
    static String installer(PackageManager pm, String p) { try { String s = Build.VERSION.SDK_INT >= 30 ? pm.getInstallSourceInfo(p).getInstallingPackageName() : pm.getInstallerPackageName(p); return s == null ? "" : s; } catch (Exception e) { return ""; } }
    static boolean sys(ApplicationInfo a) { return (a.flags & (ApplicationInfo.FLAG_SYSTEM | ApplicationInfo.FLAG_UPDATED_SYSTEM_APP)) != 0; }
    static Set<String> pkgs(String s) { Set<String> r = new HashSet<>(); if (s != null) for (String x : s.split(":")) { int i = x.indexOf('/'); if (i > 0) r.add(x.substring(0, i)); } return r; }
    static Set<String> admins(Context c) { Set<String> r = new HashSet<>(); try { List<ComponentName> l = ((DevicePolicyManager) c.getSystemService(Context.DEVICE_POLICY_SERVICE)).getActiveAdmins(); if (l != null) for (ComponentName n : l) r.add(n.getPackageName()); } catch (Throwable t) { } return r; }
    static String sec(Context c, String k) { try { return Settings.Secure.getString(c.getContentResolver(), k); } catch (Throwable t) { return null; } }
    static boolean has(PackageInfo p, boolean granted, String... w) {
        if (p.requestedPermissions == null) return false;
        for (int i = 0; i < p.requestedPermissions.length; i++) for (String s : w) if (p.requestedPermissions[i].equals("android.permission." + s) && (!granted || p.requestedPermissionsFlags == null || (p.requestedPermissionsFlags[i] & PackageInfo.REQUESTED_PERMISSION_GRANTED) != 0)) return true;
        return false;
    }
    static class Env { Set<String> acc, adm, noti; Env(Context c) { acc = pkgs(sec(c, "enabled_accessibility_services")); noti = pkgs(sec(c, "enabled_notification_listeners")); adm = admins(c); } }

    /** f 가 있으면 아직 안 깔린 APK 파일. 이상 없으면 null */
    static JSONObject judge(Context c, PackageInfo p, File f, Env e) throws Exception {
        PackageManager pm = c.getPackageManager(); ApplicationInfo a = p.applicationInfo; if (a == null || p.packageName.equals(c.getPackageName()) || f == null && sys(a)) return null;
        Set<String> ct = certs(p); if (!Collections.disjoint(ct, mine(c))) return null;
        String why = null, name = ""; int lv = 0; JSONArray r = new JSONArray();
        if (dbPk.containsKey(p.packageName)) { lv = 2; name = dbPk.get(p.packageName); r.put("db_pk"); } else if (!Collections.disjoint(ct, dbCt)) { lv = 2; r.put("db_ct"); }
        boolean side = f != null || !STORES.contains(installer(pm, p.packageName)); String src = f != null ? f.getPath() : a.sourceDir;
        if (f != null) { a.sourceDir = src; a.publicSourceDir = src; }
        String lb; try { lb = String.valueOf(a.loadLabel(pm)); } catch (Throwable t) { lb = p.packageName; }
        if (side && lv == 0) {
            if (src != null && dbS1.contains(hash(c, p, new File(src), f != null))) { lv = 2; r.put("db_s1"); }
            else {
                int n = 0; boolean fake = false, strong = false;
                for (String s : FAKE) if (lb.contains(s)) { fake = true; break; }
                if (fake) { n += 4; r.put("fake"); }
                if (e.adm.contains(p.packageName)) { n += 3; strong = true; r.put("adm"); }
                if (e.acc.contains(p.packageName)) { n += 3; strong = true; r.put("acc"); }
                if (e.noti.contains(p.packageName)) { n += 2; r.put("noti"); }
                if (has(p, f == null, "RECEIVE_SMS", "READ_SMS")) { n += 2; strong = true; r.put("sms"); }
                if (has(p, f == null, "ANSWER_PHONE_CALLS", "PROCESS_OUTGOING_CALLS", "WRITE_CALL_LOG")) { n += 2; strong = true; r.put("call"); }
                if (has(p, false, "REQUEST_INSTALL_PACKAGES")) { n++; r.put("inst"); }
                if (has(p, false, "SYSTEM_ALERT_WINDOW")) { n++; r.put("over"); }
                if (f == null && pm.getLaunchIntentForPackage(p.packageName) == null) { n += 2; r.put("hide"); }
                if (ct.contains("61ED377E85D386A8DFEE6B864BD85B0BFAA5AF81")) { n += 2; r.put("tkey"); }
                lv = fake && strong ? 2 : n >= 5 ? 1 : 0; if (lv > 0) r.put("side");
            }
        }
        if (lv == 0) return null;
        return new JSONObject().put("id", f != null ? f.getPath() : p.packageName).put("file", f != null).put("label", lb).put("pkg", p.packageName).put("lv", lv).put("name", name).put("why", r).put("adm", e.adm.contains(p.packageName));
    }
    /** 같은 파일은 다시 계산하지 않음 */
    static String hash(Context c, PackageInfo p, File f, boolean file) {
        SharedPreferences h = c.getSharedPreferences("guard_h", 0); String k = file ? f.getPath() : p.packageName, m = f.lastModified() + "." + f.length() + ":", o = h.getString(k, ""); if (o.startsWith(m)) return o.substring(m.length());
        if (f.length() > 400L << 20) return ""; String s = sha1(f); if (!s.isEmpty()) h.edit().putString(k, m + s).apply(); return s;
    }
    static JSONObject apk(Context c, File f, Env e) {
        try { PackageInfo p = c.getPackageManager().getPackageArchiveInfo(f.getPath(), sigFlag() | PackageManager.GET_PERMISSIONS);
            if (p == null) return dbS1.contains(sha1(f)) ? new JSONObject().put("id", f.getPath()).put("file", true).put("label", f.getName()).put("pkg", "").put("lv", 2).put("name", "").put("why", new JSONArray().put("db_s1")) : null;
            return judge(c, p, f, e);
        } catch (Throwable t) { return null; }
    }
    static void walk(File d, int depth, List<File> out) { File[] l = d.listFiles(); if (l == null || stop) return; for (File f : l) { if (f.isDirectory()) { if (depth > 0 && !f.getName().equals("Android")) walk(f, depth - 1, out); } else if (f.getName().toLowerCase(java.util.Locale.ROOT).endsWith(".apk")) out.add(f); } }

    static synchronized JSONObject found(Context c) { try { return new JSONObject(sp(c).getString("found", "{}")); } catch (Exception e) { return new JSONObject(); } }
    static synchronized void keep(Context c, JSONObject f) { sp(c).edit().putString("found", f.toString()).apply(); }
    static Set<String> trust(Context c) { return new HashSet<>(sp(c).getStringSet("trust", Collections.<String>emptySet())); }
    /** 믿는 앱은 이름과 서명이 둘 다 같을 때만 통과 */
    static String tkey(Context c, String id) { try { return id.startsWith("/") ? id + "|" + new File(id).length() : id + "|" + new java.util.TreeSet<>(certs(c.getPackageManager().getPackageInfo(id, sigFlag()))); } catch (Exception e) { return id; } }

    /** quick: 들어올 때 하는 빠른 검사 (깔린 앱만, 인터넷 안 씀) */
    static void full(Context c, boolean quick) {
        if (busy) return; busy = true; stop = false;
        try {
            if (quick) db(c); else dbUpdate(c); Env e = new Env(c); PackageManager pm = c.getPackageManager(); List<PackageInfo> in = pm.getInstalledPackages(0), l = new ArrayList<>(); for (PackageInfo p : in) if (!sys(p.applicationInfo)) l.add(p);
            List<File> fs = new ArrayList<>(); if (!quick) walk(Environment.getExternalStorageDirectory(), 5, fs); int n = l.size() + fs.size(), i = 0; JSONObject out = new JSONObject(); Set<String> tr = trust(c);
            for (int k = 0; k < n && !stop; k++) {
                JSONObject r = null; String nm;
                if (k < l.size()) { String p = l.get(k).packageName; nm = p; try { PackageInfo q = pm.getPackageInfo(p, sigFlag() | PackageManager.GET_PERMISSIONS); if (!quick) nm = String.valueOf(q.applicationInfo.loadLabel(pm)); r = judge(c, q, null, e); } catch (PackageManager.NameNotFoundException x) { } }
                else { File f = fs.get(k - l.size()); nm = f.getName(); r = apk(c, f, e); }
                if (r != null && !tr.contains(tkey(c, r.getString("id")))) out.put(r.getString("id"), r);
                js("av:p:" + (k + 1) + ":" + n + ":" + nm);
            }
            if (!stop && quick) { JSONObject o = found(c); for (java.util.Iterator<String> k = o.keys(); k.hasNext(); ) { String id = k.next(); if (id.startsWith("/")) out.put(id, o.getJSONObject(id)); } keep(c, out); }
            else if (!stop) { keep(c, out); sp(c).edit().putLong("last", System.currentTimeMillis()).putInt("lastN", l.size()).putInt("lastF", fs.size()).putString("apk", apkSha(c)).apply(); }
        } catch (Throwable t) { Log.w(TAG, "full", t); } finally { busy = false; js(stop ? "av:stop" : "av:done"); }
    }
    static void js(final String s) { final MainActivity m = MainActivity.inst; if (m != null) m.runOnUiThread(new Runnable() { public void run() { try { m.runJs("window.__av&&window.__av(" + JSONObject.quote(s) + ")"); } catch (Throwable t) { } } }); }
    /* ---------- 화면에서 부르는 것 ---------- */
    /* 삭제 방지: 켜 두면 시스템이 해피뮤직 삭제를 막음 */
    static ComponentName adm(Context c) { return new ComponentName(c, GuardAdmin.class); }
    DevicePolicyManager dpm() { return (DevicePolicyManager) c.getSystemService(Context.DEVICE_POLICY_SERVICE); }
    @JavascriptInterface public boolean admin(boolean on) {
        if (!on) { try { dpm().removeActiveAdmin(adm(c)); } catch (Throwable t) { return false; } return true; }
        return open(new Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN).putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, adm(c)).putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION, "다른 앱이 해피뮤직을 몰래 지우지 못하게 막아요. 화면 잠금, 비밀번호, 초기화 같은 권한은 쓰지 않아요. 해피뮤직 설정에서 언제든지 끌 수 있어요."));
    }
    @JavascriptInterface public boolean appInfo() { return open(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + c.getPackageName()))); }
    boolean open(Intent i) { try { Activity a = MainActivity.inst; if (a != null) a.startActivity(i); else c.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true; } catch (Throwable t) { return false; } }
    @JavascriptInterface public String state() {
        try {
            SharedPreferences s = sp(c); JSONObject f = found(c), g = new JSONObject(); PackageManager pm = c.getPackageManager(); Set<String> ad = admins(c);
            for (java.util.Iterator<String> k = f.keys(); k.hasNext(); ) { String id = k.next(); if (id.startsWith("/")) { if (!new File(id).exists()) continue; } else try { pm.getPackageInfo(id, 0); } catch (Exception e) { continue; } g.put(id, f.getJSONObject(id).put("adm", ad.contains(id))); }
            if (g.length() != f.length()) keep(c, g); JSONArray a = new JSONArray(); for (java.util.Iterator<String> k = g.keys(); k.hasNext(); ) a.put(g.getJSONObject(k.next()));
            JSONArray tr = new JSONArray(); for (String x : trust(c)) tr.put(x); db(c);
            return new JSONObject().put("admin", dpm().isAdminActive(adm(c))).put("sdk", Build.VERSION.SDK_INT).put("busy", busy).put("last", s.getLong("last", 0)).put("n", s.getInt("lastN", 0)).put("nf", s.getInt("lastF", 0))
                .put("found", a).put("trust", tr).put("apk", s.getString("apk", "")).put("db", dbDate).put("dbn", dbPk.size() + dbCt.size() + dbS1.size()).put("files", Build.VERSION.SDK_INT < 30 || Environment.isExternalStorageManager()).toString();
        } catch (Throwable t) { return "{}"; }
    }
    @JavascriptInterface public void scan() { EX.execute(new Runnable() { public void run() { full(c, false); } }); }
    @JavascriptInterface public void quick() { EX.execute(new Runnable() { public void run() { full(c, true); } }); }
    @JavascriptInterface public void cancel() { stop = true; }
    /* ---------- 해피뮤직 변조 확인 ---------- */
    static final String CERT = "9B67B5236308E2EEDE2E374F2BA21F3D6174FEAE32BF4FA276AAE90EAB3EA44E";
    static String sha256(byte[] b) { try { return hex(MessageDigest.getInstance("SHA-256").digest(b)); } catch (Exception e) { return ""; } }
    /** 서명이 공식 것인지, 누가 실행 중인 앱에 끼어들었는지. 정상은 빈 값 */
    @JavascriptInterface public String tamper() {
        List<String> r = new ArrayList<>();
        try {
            PackageInfo p = c.getPackageManager().getPackageInfo(c.getPackageName(), sigFlag()); Signature[] g = Build.VERSION.SDK_INT >= 28 && p.signingInfo != null ? p.signingInfo.getApkContentsSigners() : p.signatures;
            if (g == null || g.length != 1 || !sha256(g[0].toByteArray()).equals(CERT)) r.add("sig"); if ((c.getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0) r.add("dbg");
        } catch (Throwable t) { r.add("sig"); }
        if (android.os.Debug.isDebuggerConnected()) r.add("dbg");
        try (java.io.BufferedReader b = new java.io.BufferedReader(new java.io.FileReader("/proc/self/maps"))) { for (String s; (s = b.readLine()) != null; ) { String l = s.toLowerCase(java.util.Locale.ROOT); int z = l.lastIndexOf('/'); String n = z < 0 ? "" : l.substring(z + 1); if (n.startsWith("frida-agent") || n.startsWith("libfrida") || n.startsWith("xposedbridge") || n.startsWith("liblspd") || n.startsWith("lspd.dex")) { r.add("hook"); break; } } } catch (Throwable t) { }
        return android.text.TextUtils.join(",", r);
    }
    /** 내려받아 쓰는 화면 파일의 지문. 지금 쓰는 버전이 아니면 빈 값 */
    @JavascriptInterface public String webSha(String v) {
        try { File f = new File(c.getFilesDir(), "web_index.html"); if (!f.exists()) return ""; byte[] b = read(new FileInputStream(f), 32 << 20); return new String(b, "UTF-8").contains("const WEB_VERSION='" + v + "'") ? sha256(b) : ""; } catch (Throwable t) { return ""; }
    }
    /** 설치된 앱 파일의 지문 (수동 검사 때 계산) */
    static String apkSha(Context c) { try (FileInputStream i = new FileInputStream(c.getApplicationInfo().sourceDir)) { MessageDigest m = MessageDigest.getInstance("SHA-256"); byte[] b = new byte[131072]; for (int n; (n = i.read(b)) > 0; ) m.update(b, 0, n); return hex(m.digest()); } catch (Exception e) { return ""; } }

    /** 앱은 시스템 삭제 창을 띄우고, 파일은 검사에서 찾은 것만 지움 */
    @JavascriptInterface public boolean remove(String id) {
        if (!found(c).has(id)) return false;
        if (id.startsWith("/")) return new File(id).delete();
        if (admins(c).contains(id)) return open(new Intent().setComponent(new ComponentName("com.android.settings", "com.android.settings.DeviceAdminSettings"))) || open(new Intent(Settings.ACTION_SECURITY_SETTINGS));
        return open(new Intent(Intent.ACTION_DELETE, Uri.parse("package:" + id)));
    }
    @JavascriptInterface public void trust(String id, boolean on) {
        Set<String> t = trust(c); if (on) { t.add(tkey(c, id)); JSONObject f = found(c); f.remove(id); keep(c, f); } else t.remove(id); sp(c).edit().putStringSet("trust", t).apply();
    }
    /** 웹 자동 로그인 뒤 보던 화면(브라우저)으로 돌아가기 */
    @JavascriptInterface public boolean toBack() { final MainActivity m = MainActivity.inst; if (m == null) return false; m.runOnUiThread(new Runnable() { public void run() { m.moveTaskToBack(true); } }); return true; }
    @JavascriptInterface public boolean files() { return Build.VERSION.SDK_INT >= 30 && open(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, Uri.parse("package:" + c.getPackageName()))); }
}
