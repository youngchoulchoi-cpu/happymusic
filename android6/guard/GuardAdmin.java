package com.turntable.player;
import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
/** 삭제 방지용 기기 관리자. 정책(잠금·초기화 등)은 하나도 쓰지 않음 */
public class GuardAdmin extends DeviceAdminReceiver {
  @Override public void onEnabled(Context c, Intent i) { Guard.js("av:adm"); }
  @Override public void onDisabled(Context c, Intent i) { Guard.js("av:adm"); }
  @Override public CharSequence onDisableRequested(Context c, Intent i) { return "끄면 다른 앱이 해피뮤직을 지울 수 있어요. 직접 끄는 게 아니라면 취소하세요."; }
}
