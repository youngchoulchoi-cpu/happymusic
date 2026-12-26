package com.turntable.player;
import android.app.Activity;
import android.content.*;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.database.Cursor;
import android.graphics.*;
import android.graphics.drawable.*;
import android.media.*;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.text.TextUtils;
import android.view.*;
import android.widget.*;
import java.io.File;
import java.text.Collator;
import java.util.*;
/** 파일 앱에서 음악 파일을 누르면 뜨는 작은 플레이어 */
public class MiniPlay extends Activity implements MediaPlayer.OnPreparedListener, MediaPlayer.OnCompletionListener, MediaPlayer.OnErrorListener, AudioManager.OnAudioFocusChangeListener {
  static final Uri LIB = MediaStore.Audio.Media.EXTERNAL_CONTENT_URI;
  static class Song { Uri uri; String name; long id = -1; }
  final Handler h = new Handler(Looper.getMainLooper());
  boolean dark, ko, ready, wantPlay, drag, resumeOnGain, handed;
  int gen, ink, mute, soft;
  MediaPlayer mp; AudioManager am; AudioFocusRequest fr;
  Song now; String mime = "audio/*"; List<Song> list = new ArrayList<>(); int at = -1;
  FrameLayout root; LinearLayout card; ImageView art; TextView title, tCur, tEnd; SeekBar bar; Ico play, prev, next;
  final Runnable tick = new Runnable() { public void run() { if (mp != null && ready && !drag) { bar.setProgress(mp.getCurrentPosition()); tCur.setText(time(mp.getCurrentPosition())); } h.postDelayed(this, 250); } };
  final BroadcastReceiver noisy = new BroadcastReceiver() { public void onReceive(Context c, Intent i) { pause(); } };

  /** 해피 파일에서 바로 부름 */
  public static boolean open(Activity a, Uri u, String type) {
    if (u == null || type == null || !type.startsWith("audio/")) return false;
    try { a.startActivity(new Intent(Intent.ACTION_VIEW).setClass(a, MiniPlay.class).setDataAndType(u, type).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)); return true; } catch (Throwable e) { return false; }
  }
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    ko = "ko".equals(getResources().getConfiguration().getLocales().get(0).getLanguage());
    am = (AudioManager) getSystemService(AUDIO_SERVICE); setVolumeControlStream(AudioManager.STREAM_MUSIC);
    Window w = getWindow(); w.addFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND); w.setDimAmount(.55f);
    w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS); w.setStatusBarColor(0); w.setNavigationBarColor(0);
    build();
    registerReceiver(noisy, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY));
    h.post(tick); start(getIntent());
  }
  @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); if (handed) { handed = false; h.removeCallbacksAndMessages(null); h.post(tick); root.setVisibility(View.VISIBLE); getWindow().setDimAmount(.55f); } start(i); }
  void start(Intent i) {
    final Uri u = i == null ? null : i.getData(); if (u == null) { finish(); return; }
    if (i.getType() != null) mime = i.getType();
    list = new ArrayList<>(); at = -1;
    Song s = new Song(); s.uri = u; s.name = u.getLastPathSegment(); if (s.name != null) s.name = s.name.substring(s.name.lastIndexOf('/') + 1);
    load(s); final int g = gen;
    new Thread() { public void run() { look(u, g); } }.start();
  }
  /** 파일 이름, 보관함 번호, 같은 폴더의 노래들 */
  void look(Uri u, final int g) {
    String name = null, path = null; long size = -1, id = -1;
    try {
      if ("file".equals(u.getScheme())) { path = u.getPath(); name = new File(path).getName(); }
      else try (Cursor c = getContentResolver().query(u, null, null, null, null)) {
        if (c != null && c.moveToFirst()) { int k = c.getColumnIndex("_display_name"); if (k >= 0) name = c.getString(k); k = c.getColumnIndex("_size"); if (k >= 0 && !c.isNull(k)) size = c.getLong(k); }
      }
    } catch (Throwable e) { }
    final List<Song> out = new ArrayList<>(); int pos = -1;
    try {
      String[] cols = {"_id", "_data"};
      String q = null; String[] a = null;
      if (path != null) { q = "_data=?"; a = new String[]{path}; }
      else if (String.valueOf(u).matches("content://media/external[^/]*/audio/media/\\d+")) { q = "_id=?"; a = new String[]{u.getLastPathSegment()}; }
      else if (name != null && size > 0) { q = "_display_name=? AND _size=?"; a = new String[]{name, "" + size}; }
      if (q != null) try (Cursor c = getContentResolver().query(LIB, cols, q, a, null)) { if (c != null && c.moveToFirst()) { id = c.getLong(0); path = c.getString(1); } }
      if (id >= 0 && path != null) {
        final String dir = path.substring(0, path.lastIndexOf('/') + 1);
        try (Cursor c = getContentResolver().query(LIB, cols, "_data>=? AND _data<?", new String[]{dir, dir.substring(0, dir.length() - 1) + "0"}, null)) {
          while (c != null && c.moveToNext()) { String p = c.getString(1); if (p == null || !p.startsWith(dir) || p.indexOf('/', dir.length()) >= 0) continue;
            Song s = new Song(); s.id = c.getLong(0); s.uri = ContentUris.withAppendedId(LIB, s.id); s.name = p.substring(dir.length()); out.add(s); }
        }
        final Collator k = Collator.getInstance();
        Collections.sort(out, new Comparator<Song>() { public int compare(Song x, Song y) { return k.compare(x.name, y.name); } });
        for (int i = 0; i < out.size(); i++) if (out.get(i).id == id) pos = i;
      }
    } catch (Throwable e) { }
    final String n = name; final long fid = id; final int fp = pos;
    h.post(new Runnable() { public void run() { if (g != gen || isFinishing()) return; if (n != null) { now.name = n; title.setText(n); } now.id = fid; if (fp >= 0) { list = out; at = fp; } nav(); } });
  }
  void load(final Song s) {
    final int g = ++gen; now = s; ready = false; wantPlay = true; release();
    title.setText(s.name == null ? "" : s.name); tCur.setText("00:00"); tEnd.setText("--:--"); bar.setProgress(0); bar.setEnabled(false); art.setImageDrawable(new Cover(s.name)); nav();
    try {
      mp = new MediaPlayer(); mp.setWakeMode(getApplicationContext(), PowerManager.PARTIAL_WAKE_LOCK);
      mp.setAudioAttributes(attrs()); mp.setOnPreparedListener(this); mp.setOnCompletionListener(this); mp.setOnErrorListener(this);
      mp.setDataSource(this, s.uri); mp.prepareAsync();
    } catch (Throwable e) { fail(); return; }
    new Thread() { public void run() {
      final Bitmap b = cover(s.uri); if (b != null) h.post(new Runnable() { public void run() { if (g == gen) art.setImageBitmap(b); } });
    } }.start();
  }
  Bitmap cover(Uri u) {
    MediaMetadataRetriever r = new MediaMetadataRetriever();
    try { r.setDataSource(this, u); byte[] b = r.getEmbeddedPicture(); if (b == null) return null;
      BitmapFactory.Options o = new BitmapFactory.Options(); o.inJustDecodeBounds = true; BitmapFactory.decodeByteArray(b, 0, b.length, o);
      int n = 1; while (Math.min(o.outWidth, o.outHeight) / (n * 2) >= dp(64)) n *= 2; o = new BitmapFactory.Options(); o.inSampleSize = n;
      return BitmapFactory.decodeByteArray(b, 0, b.length, o);
    } catch (Throwable e) { return null; } finally { try { r.release(); } catch (Throwable e) { } }
  }
  AudioAttributes attrs() { return new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build(); }
  @Override public void onPrepared(MediaPlayer m) { if (m != mp) return; ready = true; int d = Math.max(0, m.getDuration()); bar.setMax(Math.max(1, d)); bar.setEnabled(d > 0); tEnd.setText(d > 0 ? time(d) : "--:--"); if (wantPlay) go(); nav(); }
  @Override public void onCompletion(MediaPlayer m) { if (m != mp || !ready) return; wantPlay = false; m.seekTo(0); drop(); nav(); }
  @Override public boolean onError(MediaPlayer m, int a, int b) { if (m == mp) fail(); return true; }
  void fail() { release(); ready = false; wantPlay = false; nav(); Toast.makeText(this, ko ? "이 파일은 재생할 수 없어요" : "Can't play this file", Toast.LENGTH_LONG).show(); }
  void go() {
    if (mp == null || !ready) return;
    if (fr == null) fr = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attrs()).setOnAudioFocusChangeListener(this, h).build();
    wantPlay = am.requestAudioFocus(fr) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED; if (wantPlay) mp.start(); nav();
  }
  void pause() { wantPlay = false; if (mp != null && ready && mp.isPlaying()) mp.pause(); nav(); }
  void drop() { if (fr != null) am.abandonAudioFocusRequest(fr); }
  void release() { if (mp != null) { MediaPlayer m = mp; mp = null; try { m.release(); } catch (Throwable e) { } } }
  @Override public void onAudioFocusChange(int f) {
    if (mp == null || !ready) return;
    if (f == AudioManager.AUDIOFOCUS_GAIN) { mp.setVolume(1, 1); if (resumeOnGain) { resumeOnGain = false; go(); } }
    else if (f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK) mp.setVolume(.3f, .3f);
    else { resumeOnGain = f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT && wantPlay; pause(); }
  }
  void step(int d) {
    if (d < 0 && mp != null && ready && mp.getCurrentPosition() > 3000) { mp.seekTo(0); bar.setProgress(0); return; }
    int i = at + d; if (at < 0 || i < 0 || i >= list.size()) { if (d < 0 && mp != null && ready) mp.seekTo(0); return; }
    at = i; load(list.get(i));
  }
  void nav() {
    play.kind(wantPlay ? 1 : 0); play.setContentDescription(wantPlay ? (ko ? "일시정지" : "Pause") : (ko ? "재생" : "Play"));
    on(next, at >= 0 && at < list.size() - 1); on(prev, at > 0);
  }
  void on(View v, boolean e) { v.setEnabled(e); v.setAlpha(e ? 1f : .35f); }
  /** 해피뮤직 본 앱으로 넘기기 */
  void toApp() {
    pause(); drop(); Uri u = now.id >= 0 ? ContentUris.withAppendedId(LIB, now.id) : now.uri;
    try { startActivity(new Intent(Intent.ACTION_VIEW).setClass(this, MainActivity.class).setDataAndType(u, mime).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION)); } catch (Throwable e) { return; }
    // 읽기 허락은 이 창이 살아 있는 동안만 유효해서, 본 앱이 다 읽을 때까지 숨어서 기다림
    handed = true; root.setVisibility(View.GONE); getWindow().setDimAmount(0); h.postDelayed(new Runnable() { public void run() { finish(); } }, now.id >= 0 ? 0 : 20000);
  }
  @Override protected void onStop() {
    super.onStop(); PowerManager p = (PowerManager) getSystemService(POWER_SERVICE);
    if (p.isInteractive()) pause(); // 화면만 꺼졌을 땐 계속 재생
  }
  @Override protected void onDestroy() { gen++; h.removeCallbacksAndMessages(null); release(); drop(); try { unregisterReceiver(noisy); } catch (Throwable e) { } super.onDestroy(); }
  @Override public void onConfigurationChanged(Configuration c) { super.onConfigurationChanged(c); size(); }

  /* ---- 화면 ---- */
  int dp(float v) { return Math.round(v * getResources().getDisplayMetrics().density); }
  static String time(int ms) { int s = ms / 1000; return s >= 3600 ? String.format(Locale.US, "%d:%02d:%02d", s / 3600, s / 60 % 60, s % 60) : String.format(Locale.US, "%02d:%02d", s / 60, s % 60); }
  GradientDrawable box(int color, float r) { GradientDrawable g = new GradientDrawable(); g.setColor(color); g.setCornerRadius(dp(r)); return g; }
  void size() { FrameLayout.LayoutParams p = (FrameLayout.LayoutParams) card.getLayoutParams(); p.width = Math.min(dp(getResources().getConfiguration().screenWidthDp - 20), dp(520)); card.setLayoutParams(p); }
  TextView text(float sp, int color, boolean bold) { TextView t = new TextView(this); t.setTextSize(sp); t.setTextColor(color); t.setSingleLine(true); t.setEllipsize(TextUtils.TruncateAt.END); if (bold) t.setTypeface(Typeface.DEFAULT_BOLD); return t; }
  TextView link(String s) { TextView t = text(13.5f, mute, false); t.setText(s + " ↗"); t.setGravity(Gravity.CENTER_VERTICAL); t.setMinHeight(dp(36)); t.setPadding(0, 0, dp(14), 0); return t; }
  Ico ico(int k, int size, int pad) { Ico v = new Ico(this); v.kind(k); v.col = ink; v.pad = dp(pad); v.setBackground(new RippleDrawable(ColorStateList.valueOf(soft), null, box(-1, size / 2f))); v.setLayoutParams(new LinearLayout.LayoutParams(dp(size), dp(size))); return v; }
  void build() {
    dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
    int bg = dark ? 0xff2d2d30 : 0xffffffff, blue = 0xff3f7bff, track = dark ? 0xff68696f : 0xffd5d7dd; ink = dark ? 0xfffafafa : 0xff1b1c20; mute = dark ? 0xffc3c4ca : 0xff5e6068; soft = dark ? 0xff46474d : 0xffeceef1;
    root = new FrameLayout(this);
    card = new LinearLayout(this); card.setOrientation(LinearLayout.VERTICAL); card.setBackground(box(bg, 30)); card.setPadding(dp(22), dp(22), dp(22), dp(16)); card.setClickable(true); card.setClipToPadding(false); card.setElevation(dp(8));
    LinearLayout top = new LinearLayout(this); top.setGravity(Gravity.CENTER_VERTICAL);
    art = new ImageView(this); art.setScaleType(ImageView.ScaleType.CENTER_CROP); art.setBackground(box(soft, 12)); art.setClipToOutline(true); top.addView(art, new LinearLayout.LayoutParams(dp(58), dp(58)));
    LinearLayout mid = new LinearLayout(this); mid.setOrientation(LinearLayout.VERTICAL); mid.setPadding(dp(14), 0, dp(10), 0);
    title = text(17, ink, true); title.setEllipsize(TextUtils.TruncateAt.MARQUEE); title.setMarqueeRepeatLimit(-1); title.setSelected(true); mid.addView(title);
    LinearLayout ln = new LinearLayout(this); TextView a = link(ko ? "해피뮤직에서 열기" : "Open in HappyMusic"); ln.addView(a); mid.addView(ln);
    top.addView(mid, new LinearLayout.LayoutParams(0, -2, 1));
    Ico x = ico(4, 40, 13); x.setBackground(new RippleDrawable(ColorStateList.valueOf(track), box(soft, 20), null)); x.setContentDescription(ko ? "닫기" : "Close"); top.addView(x); card.addView(top);
    bar = new SeekBar(this); bar.setPadding(dp(10), 0, dp(10), 0); bar.setSplitTrack(false);
    GradientDrawable th = new GradientDrawable(); th.setShape(GradientDrawable.OVAL); th.setColor(bg); th.setStroke(dp(3), blue); th.setSize(dp(20), dp(20)); bar.setThumb(th); bar.setThumbOffset(dp(10));
    LayerDrawable ld = new LayerDrawable(new Drawable[]{box(track, 3), new ClipDrawable(box(blue, 3), Gravity.START, ClipDrawable.HORIZONTAL)}); ld.setId(0, android.R.id.background); ld.setId(1, android.R.id.progress);
    for (int i = 0; i < 2; i++) { ld.setLayerHeight(i, dp(5)); ld.setLayerGravity(i, Gravity.CENTER_VERTICAL | Gravity.FILL_HORIZONTAL); } bar.setProgressDrawable(ld);
    bar.setContentDescription(ko ? "재생 위치" : "Position");
    LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-1, dp(44)); bp.topMargin = dp(12); bp.leftMargin = bp.rightMargin = -dp(10); card.addView(bar, bp);
    LinearLayout tm = new LinearLayout(this); tCur = text(13.5f, mute, false); tEnd = text(13.5f, mute, false); tm.addView(tCur, new LinearLayout.LayoutParams(0, -2, 1)); tm.addView(tEnd); card.addView(tm);
    LinearLayout ct = new LinearLayout(this); ct.setGravity(Gravity.CENTER); prev = ico(2, 56, 17); play = ico(0, 64, 18); next = ico(3, 56, 17); prev.setContentDescription(ko ? "이전 곡" : "Previous"); next.setContentDescription(ko ? "다음 곡" : "Next");
    ct.addView(prev); LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(dp(64), dp(64)); pp.leftMargin = pp.rightMargin = dp(26); ct.addView(play, pp); ct.addView(next);
    LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, -2); cp.topMargin = dp(8); card.addView(ct, cp);
    FrameLayout.LayoutParams rp = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL); rp.bottomMargin = dp(12); root.addView(card, rp); size(); setContentView(root);
    if (Build.VERSION.SDK_INT >= 35) root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() { public WindowInsets onApplyWindowInsets(View v, WindowInsets in) { Insets s = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()); v.setPadding(s.left, s.top, s.right, s.bottom); return WindowInsets.CONSUMED; } });
    x.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { finish(); } });
    a.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { toApp(); } });
    play.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { if (mp == null) load(now); else if (!ready) { wantPlay = !wantPlay; nav(); } else if (mp.isPlaying()) pause(); else go(); } });
    prev.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { step(-1); } });
    next.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { step(1); } });
    bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
      public void onProgressChanged(SeekBar s, int p, boolean u) { if (u) { tCur.setText(time(p)); if (!drag && mp != null && ready) mp.seekTo(p); } }
      public void onStartTrackingTouch(SeekBar s) { drag = true; }
      public void onStopTrackingTouch(SeekBar s) { drag = false; if (mp != null && ready) mp.seekTo(s.getProgress()); }
    });
  }
  /** 재생·일시정지·이전·다음·닫기 그림 */
  static class Ico extends View {
    int k, col, pad; final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); final Path t = new Path();
    Ico(Context c) { super(c); setClickable(true); setFocusable(true); }
    @Override public CharSequence getAccessibilityClassName() { return "android.widget.Button"; }
    void kind(int n) { if (k != n) { k = n; invalidate(); } }
    void tri(Canvas c, float x1, float x2, float s) { t.reset(); t.moveTo(x1, .12f * s); t.lineTo(x2, .5f * s); t.lineTo(x1, .88f * s); t.close(); c.drawPath(t, p); }
    @Override protected void onDraw(Canvas c) {
      float s = getWidth() - pad * 2; c.translate(pad, pad); p.setColor(col); p.setStrokeJoin(Paint.Join.ROUND); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeWidth(s * .1f); p.setStyle(Paint.Style.FILL_AND_STROKE);
      if (k == 0) tri(c, .22f * s, .86f * s, s);
      else if (k == 1) { c.drawRoundRect(.2f * s, .1f * s, .36f * s, .9f * s, 4, 4, p); c.drawRoundRect(.64f * s, .1f * s, .8f * s, .9f * s, 4, 4, p); }
      else if (k == 2) { tri(c, .44f * s, .02f * s, s * 1f); tri(c, .96f * s, .54f * s, s); }
      else if (k == 3) { tri(c, .04f * s, .46f * s, s); tri(c, .56f * s, .98f * s, s); }
      else { p.setStrokeWidth(s * .14f); c.drawLine(0, 0, s, s, p); c.drawLine(s, 0, 0, s, p); }
    }
  }
  /** 그림이 없는 노래의 기본 커버 (해피뮤직과 같은 막대 모양) */
  static class Cover extends Drawable {
    final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); final float hue; static final float[] B = {.24f, .46f, .72f, .95f, .62f, .46f, .24f};
    Cover(String n) { hue = ((n == null ? 0 : n.hashCode()) & 0x7fffffff) % 360; }
    @Override public void draw(Canvas c) {
      Rect r = getBounds(); float w = r.width(), hh = r.height();
      p.setShader(new LinearGradient(0, 0, 0, hh, Color.HSVToColor(new float[]{hue, .42f, .75f}), Color.HSVToColor(new float[]{hue, .55f, .6f}), Shader.TileMode.CLAMP)); c.drawRect(r, p); p.setShader(null); p.setColor(0xebffffff);
      for (int i = 0; i < 7; i++) { float x = w * (.24f + i * .078f), b = hh * .46f * B[i] / 2; c.drawRoundRect(x, hh / 2 - b, x + w * .052f, hh / 2 + b, w * .026f, w * .026f, p); }
    }
    @Override public void setAlpha(int a) { } @Override public void setColorFilter(ColorFilter f) { } @Override public int getOpacity() { return PixelFormat.OPAQUE; }
  }
}
