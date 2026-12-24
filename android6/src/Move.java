package com.turntable.player;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.os.Process;
import java.io.File;
/** 예전 앱(com.turntable.player)에서 이사 오기: 압축 파일을 풀어 확인하고, 모든 창을 닫은 뒤 자료를 바꿔 넣음 */
public class Move {
  static final String[] DIRS = {"app_webview", "shared_prefs", "databases", "files"};
  static File in(Context c) { return new File(c.getDataDir(), "move_in"); }
  /** 돌려주는 값: "ok" 또는 이유 */
  public static String prep(Context c, String zip) {
    try {
      File z = new File(zip); if (!z.isFile() || z.length() < 100) return "nofile"; if (!z.canRead()) return "noread";
      File d = in(c); FileTools.rmTree(d);
      if (c.getDataDir().getUsableSpace() < z.length() * 3 + 50000000L) return "space";
      int n = FileTools.unzip(zip, d.getPath());
      if (n < 3 || !new File(d, "app_webview").isDirectory() || !new File(d, "shared_prefs").isDirectory()) { FileTools.rmTree(d); return "bad"; }
      return "ok";
    } catch (Throwable e) { FileTools.rmTree(in(c)); return "err " + e; }
  }
  public static void go(Activity a) { a.startActivity(new Intent(a, MoveActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK).putExtra("pid", Process.myPid())); }
  static boolean skip(String dir, String n) {
    if (dir.equals("files")) return n.equals("web_index.html") || n.equals("web_tmp.html") || n.equals("crash.txt") || n.startsWith("PersistedInstallation") || n.startsWith("generatefid") || n.equals("profileInstalled");
    if (dir.equals("shared_prefs")) return n.startsWith("WebView") || n.startsWith("com.google") || n.equals("push.xml") || n.contains("FirebaseHeartBeat");
    if (dir.equals("databases")) return n.startsWith("com.google");
    return false;
  }
  static boolean apply(Context c) {
    File d = in(c); if (!d.isDirectory()) return false; boolean ok = true;
    for (String k : DIRS) {
      File s = new File(d, k), t = new File(c.getDataDir(), k); if (!s.isDirectory()) continue;
      if (k.equals("app_webview")) { FileTools.rmTree(t); ok &= s.renameTo(t); continue; }
      t.mkdirs(); File[] l = s.listFiles(); if (l == null) continue;
      for (File f : l) { if (skip(k, f.getName())) continue; File o = new File(t, f.getName()); FileTools.rmTree(o); ok &= f.renameTo(o); }
    }
    FileTools.rmTree(d); return ok;
  }
}
