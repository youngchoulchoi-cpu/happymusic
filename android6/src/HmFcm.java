package com.turntable.player;
import android.content.SharedPreferences;
import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;
import java.util.Map;
/** 해피톡 푸시 받기 */
public class HmFcm extends FirebaseMessagingService {
  @Override public void onNewToken(String t) { Push.got(this, t); }
  @Override public void onMessageReceived(RemoteMessage m) {
    Map<String, String> d = m.getData();
    if (!"talk".equals(d.get("k"))) return;
    SharedPreferences p = Push.pref(this);
    String me = p.getString("me", "");
    // 로그아웃했거나 다른 계정이면 보여 주지 않음
    if (!p.getBoolean("on", false) || me.isEmpty() || !me.equals(d.get("to"))) return;
    final MainActivity a = MainActivity.inst;
    if (a != null && a.hasWindowFocus()) { Push.js(a, "window.onPushMsg&&onPushMsg()"); return; }
    TalkNotify.show(this, nz(d.get("t"), "해피톡"), nz(d.get("b"), "새 메시지"), nz(d.get("r"), ""));
  }
  private static String nz(String s, String d) { return s == null || s.isEmpty() ? d : s; }
}
