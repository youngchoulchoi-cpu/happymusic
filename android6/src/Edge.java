package com.turntable.player;
import android.app.Activity;
import android.app.Application;
import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
/** API 35+ 는 앱을 상태바·내비게이션바 밑까지 그리므로, 겹치지 않게 그만큼 안쪽으로 밀어 줌 */
public class Edge extends ContentProvider implements Application.ActivityLifecycleCallbacks {
  static final String MAIN = "com.turntable.player.MainActivity", DICT = "com.dictation.app.MainActivity", KB = "com.happy.keyboard.MainActivity", MV = "com.turntable.player.MoveActivity";
  static int barColor = 0;
  @Override public boolean onCreate() {
    if (Build.VERSION.SDK_INT >= 35) try { ((Application) getContext().getApplicationContext()).registerActivityLifecycleCallbacks(this); } catch (Throwable e) { }
    return true;
  }
  @Override public void onActivityCreated(Activity a, Bundle b) {
    final String n = a.getClass().getName();
    if (!n.equals(MAIN) && !n.equals(DICT) && !n.equals(KB) && !n.equals(MV)) return;
    try {
      final View c = a.findViewById(android.R.id.content);
      if (n.equals(MAIN)) { if (barColor != 0) c.setBackgroundColor(barColor); }
      else if (!n.equals(MV)) {
        c.setBackgroundColor(n.equals(DICT) ? 0xfff6f5f1 : 0xfffafafa);
        if (n.equals(KB)) { int l = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; a.getWindow().getInsetsController().setSystemBarsAppearance(l, l); }
      }
      c.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
        @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets in) {
          if (!in.isVisible(WindowInsets.Type.statusBars()) && !in.isVisible(WindowInsets.Type.navigationBars())) { v.setPadding(0, 0, 0, 0); return WindowInsets.CONSUMED; } // 동영상 전체 화면
          Insets s = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()), k = in.getInsets(WindowInsets.Type.ime());
          v.setPadding(s.left, s.top, s.right, Math.max(s.bottom, k.bottom));
          return WindowInsets.CONSUMED;
        }
      });
      c.requestApplyInsets();
    } catch (Throwable e) { }
  }
  /** 해피뮤직 테마를 바꾸면 바 색도 같이 (BarTask 에서 부름) */
  public static void bar(Activity a, int color) {
    barColor = color;
    if (Build.VERSION.SDK_INT >= 35) try { a.findViewById(android.R.id.content).setBackgroundColor(color); } catch (Throwable e) { }
  }
  @Override public void onActivityStarted(Activity a) { }
  @Override public void onActivityResumed(Activity a) { }
  @Override public void onActivityPaused(Activity a) { }
  @Override public void onActivityStopped(Activity a) { }
  @Override public void onActivitySaveInstanceState(Activity a, Bundle b) { }
  @Override public void onActivityDestroyed(Activity a) { }
  @Override public Cursor query(Uri u, String[] p, String s, String[] a, String o) { return null; }
  @Override public String getType(Uri u) { return null; }
  @Override public Uri insert(Uri u, ContentValues v) { return null; }
  @Override public int delete(Uri u, String s, String[] a) { return 0; }
  @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
