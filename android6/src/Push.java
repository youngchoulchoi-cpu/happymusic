package com.turntable.player;
import android.content.Context;
import android.content.SharedPreferences;
import com.google.firebase.messaging.FirebaseMessaging;
import org.json.JSONObject;
/** 푸시 주소(토큰) 관리. 화면(JS)이 서버에 등록함 */
public class Push {
  static SharedPreferences pref(Context c) { return c.getSharedPreferences("push", 0); }
  static void js(final MainActivity a, final String s) { if (a != null) a.runOnUiThread(new Runnable() { public void run() { try { a.runJs(s); } catch (Throwable e) { } } }); }
  static void got(Context c, String t) { pref(c).edit().putString("tok", t).putString("err", "").apply(); js(MainActivity.inst, "window.onPushTok&&onPushTok()"); }
  public static void on(final Context c, String me) {
    pref(c).edit().putBoolean("on", true).putString("me", me == null ? "" : me).apply();
    try {
      FirebaseMessaging.getInstance().getToken().addOnCompleteListener(t -> {
        if (t.isSuccessful() && t.getResult() != null) got(c, t.getResult());
        else { pref(c).edit().putString("err", String.valueOf(t.getException())).apply(); js(MainActivity.inst, "window.onPushTok&&onPushTok()"); }
      });
    } catch (Throwable e) { pref(c).edit().putString("err", String.valueOf(e)).apply(); }
  }
  public static void off(Context c) {
    pref(c).edit().clear().apply();
    try { FirebaseMessaging.getInstance().deleteToken(); } catch (Throwable e) { }
  }
  public static String info(Context c) {
    try { SharedPreferences p = pref(c); return new JSONObject().put("on", p.getBoolean("on", false)).put("tok", p.getString("tok", "")).put("err", p.getString("err", "")).toString(); }
    catch (Throwable e) { return "{}"; }
  }
}
