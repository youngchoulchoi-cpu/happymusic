package com.turntable.player;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
/** 폰 앱 목록의 '해피톡' 아이콘: 해피뮤직을 해피톡 화면으로 엶 */
public class TalkApp extends Activity {
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("happymusic://talk/app"), this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable e) { }
    finish(); overridePendingTransition(0, 0);
  }
}
