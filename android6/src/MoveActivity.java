package com.turntable.player;
import android.app.Activity;
import android.app.ActivityManager;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.os.Process;
import java.util.List;
/** 따로 도는 작은 창(:mv). 앱의 다른 부분을 모두 끈 다음 자료를 바꾸고 앱을 다시 엶 */
public class MoveActivity extends Activity {
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    new Thread(new Runnable() { public void run() {
      for (int i = 0; i < 2; i++) { kill(); try { Thread.sleep(400); } catch (Exception e) { } }
      final boolean ok = Move.apply(MoveActivity.this);
      // 미리 알림은 앱이 바뀌면 다시 예약해야 울림
      try { HRem.schedule(MoveActivity.this); } catch (Throwable e) { }
      startActivity(new Intent(MoveActivity.this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK).putExtra("moved", ok));
      finish(); try { Thread.sleep(700); } catch (Exception e) { } Process.killProcess(Process.myPid());
    } }).start();
  }
  private void kill() {
    int pid = getIntent().getIntExtra("pid", 0); if (pid > 0 && pid != Process.myPid()) Process.killProcess(pid);
    List<ActivityManager.RunningAppProcessInfo> l = ((ActivityManager) getSystemService(Context.ACTIVITY_SERVICE)).getRunningAppProcesses();
    if (l != null) for (ActivityManager.RunningAppProcessInfo p : l) if (p.uid == Process.myUid() && p.pid != Process.myPid()) Process.killProcess(p.pid);
  }
}
