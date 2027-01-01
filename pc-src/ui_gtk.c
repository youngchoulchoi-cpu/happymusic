//go:build gtk

// 리눅스 창: GTK 3 + WebKitGTK. 메인 화면 위에 앱 안 인터넷 화면을 겹쳐 놓는다.
#include <string.h>
#include "ui_gtk.h"
#include "_cgo_export.h"

static GtkWidget *win, *over, *mainv, *brv;
static WebKitWebContext *ctx;
static WebKitUserContentFilter *filter;
static WebKitUserContentManager *mainm, *brm;
static GtkWidget *dlg, *askw;
static int quitting;
static char *home_url;
static GdkRectangle brb = {0, 0, 10, 10};

int hm_init(void) {
  g_set_prgname("happymusic");
  g_set_application_name("해피뮤직");
  return gtk_init_check(NULL, NULL);
}
static gboolean post_cb(gpointer p) { goRun(GPOINTER_TO_UINT(p)); return G_SOURCE_REMOVE; }
void hm_post(guint id) { g_idle_add(post_cb, GUINT_TO_POINTER(id)); }

static int is_web(const char *u) { return u && (!g_ascii_strncasecmp(u, "http://", 7) || !g_ascii_strncasecmp(u, "https://", 8)); }
static int is_home(const char *u) { return u && home_url && !strncmp(u, home_url, strlen(home_url)); }

static WebKitSettings *settings(void) {
  WebKitSettings *s = webkit_settings_new();
  webkit_settings_set_media_playback_requires_user_gesture(s, FALSE);
  webkit_settings_set_enable_webaudio(s, TRUE);
  webkit_settings_set_default_charset(s, "EUC-KR");
  webkit_settings_set_enable_webgl(s, TRUE);
  webkit_settings_set_enable_media_stream(s, TRUE);
  webkit_settings_set_enable_mediasource(s, TRUE);
  webkit_settings_set_enable_developer_extras(s, FALSE);
  webkit_settings_set_enable_back_forward_navigation_gestures(s, FALSE);
  return s;
}

/* 메인 화면은 해피뮤직만. 다른 주소는 기본 브라우저나 메일 앱으로 */
static gboolean main_policy(WebKitWebView *v, WebKitPolicyDecision *d, WebKitPolicyDecisionType t, gpointer x) {
  if (t != WEBKIT_POLICY_DECISION_TYPE_NAVIGATION_ACTION && t != WEBKIT_POLICY_DECISION_TYPE_NEW_WINDOW_ACTION) return FALSE;
  WebKitNavigationAction *a = webkit_navigation_policy_decision_get_navigation_action(WEBKIT_NAVIGATION_POLICY_DECISION(d));
  const char *u = webkit_uri_request_get_uri(webkit_navigation_action_get_request(a));
  if (u && !g_ascii_strncasecmp(u, "mailto:", 7)) { goOpen((char *)u); webkit_policy_decision_ignore(d); return TRUE; }
  if (t == WEBKIT_POLICY_DECISION_TYPE_NEW_WINDOW_ACTION) {
    if (is_web(u)) goOpen((char *)u);
    webkit_policy_decision_ignore(d);
    return TRUE;
  }
  /* 사용자가 누른 링크만 본다: 안쪽 프레임(지도, 영상 등)은 그대로 둔다 */
  if (is_web(u) && !is_home(u) && webkit_navigation_action_get_navigation_type(a) == WEBKIT_NAVIGATION_TYPE_LINK_CLICKED && webkit_navigation_action_get_frame_name(a) == NULL) {
    goOpen((char *)u); webkit_policy_decision_ignore(d); return TRUE;
  }
  return FALSE;
}
static GtkWidget *main_create(WebKitWebView *v, WebKitNavigationAction *a, gpointer x) {
  const char *u = webkit_uri_request_get_uri(webkit_navigation_action_get_request(a));
  if (is_web(u)) goOpen((char *)u);
  return NULL;
}
static gboolean ask(const char *t) {
  GtkWidget *m = gtk_message_dialog_new(GTK_WINDOW(win), GTK_DIALOG_MODAL, GTK_MESSAGE_QUESTION, GTK_BUTTONS_NONE, "%s", t);
  gtk_dialog_add_buttons(GTK_DIALOG(m), "아니요", GTK_RESPONSE_NO, "허용", GTK_RESPONSE_YES, NULL);
  askw = m;
  int r = gtk_dialog_run(GTK_DIALOG(m));
  askw = NULL;
  gtk_widget_destroy(m);
  return r == GTK_RESPONSE_YES;
}
/* 해피뮤직 화면의 권한은 한 번만 묻고 기억한다 */
static gboolean ask_once(const char *key, const char *t) {
  int v = goPerm((char *)key, -1);
  if (v < 0) { v = ask(t); if (!quitting) goPerm((char *)key, v); }
  return v;
}
static gboolean main_perm(WebKitWebView *v, WebKitPermissionRequest *r, gpointer x) {
  int ok = is_home(webkit_web_view_get_uri(v)) &&
    (WEBKIT_IS_NOTIFICATION_PERMISSION_REQUEST(r) ||
     (WEBKIT_IS_USER_MEDIA_PERMISSION_REQUEST(r) && ask_once("perm_mic", "해피뮤직에서 마이크나 카메라를 쓸까요?")) ||
     (WEBKIT_IS_GEOLOCATION_PERMISSION_REQUEST(r) && ask_once("perm_geo", "날씨를 보여 주려고 해피뮤직이 지금 위치를 볼까요?")));
  if (ok) webkit_permission_request_allow(r); else webkit_permission_request_deny(r);
  return TRUE;
}
static gboolean br_perm(WebKitWebView *v, WebKitPermissionRequest *r, gpointer x) {
  int ok = 0;
  if (WEBKIT_IS_USER_MEDIA_PERMISSION_REQUEST(r)) {
    char *t = g_strdup_printf("이 사이트에서 마이크나 카메라를 쓸까요?\n%.200s", webkit_web_view_get_uri(v));
    ok = ask(t); g_free(t);
  }
  if (ok) webkit_permission_request_allow(r); else webkit_permission_request_deny(r);
  return TRUE;
}
static gboolean main_menu(WebKitWebView *v, WebKitContextMenu *m, GdkEvent *e, WebKitHitTestResult *h, gpointer x) {
  return !(webkit_hit_test_result_context_is_editable(h) || webkit_hit_test_result_context_is_selection(h));
}
static void main_dead(WebKitWebView *v, WebKitWebProcessTerminationReason r, gpointer x) { goLog("web process ended"); webkit_web_view_load_uri(v, home_url); }

static void emit(const char *e, int p) {
  if (!brv) return;
  WebKitWebView *b = WEBKIT_WEB_VIEW(brv);
  const char *u = webkit_web_view_get_uri(b), *t = webkit_web_view_get_title(b);
  goBr((char *)e, (char *)(u ? u : ""), (char *)(t ? t : ""), p, webkit_web_view_can_go_back(b), webkit_web_view_can_go_forward(b));
}
static void br_load(WebKitWebView *v, WebKitLoadEvent e, gpointer x) {
  if (e == WEBKIT_LOAD_COMMITTED) emit("start", 10);
  else if (e == WEBKIT_LOAD_FINISHED) emit("finish", 100);
}
static void br_title(GObject *o, GParamSpec *p, gpointer x) { emit("title", -1); }
static void br_uri(GObject *o, GParamSpec *p, gpointer x) { if (!webkit_web_view_is_loading(WEBKIT_WEB_VIEW(o))) emit("hist", -1); }
static void br_prog(GObject *o, GParamSpec *p, gpointer x) { emit("prog", (int)(webkit_web_view_get_estimated_load_progress(WEBKIT_WEB_VIEW(o)) * 100)); }
/* 받은 파일은 다운로드 폴더에, 같은 이름이 있으면 번호를 붙여 저장 */
static gboolean dl_dest(WebKitDownload *d, const char *name, gpointer x) {
  char *p = goDest((char *)name), *u = g_filename_to_uri(p, NULL, NULL);
  if (u) webkit_download_set_destination(d, u);
  g_free(u); free(p);
  return TRUE;
}
static void dl_start(WebKitWebContext *c, WebKitDownload *d, gpointer x) { g_signal_connect(d, "decide-destination", G_CALLBACK(dl_dest), NULL); }
static GtkWidget *br_create(WebKitWebView *v, WebKitNavigationAction *a, gpointer x) {
  const char *u = webkit_uri_request_get_uri(webkit_navigation_action_get_request(a));
  if (is_web(u)) webkit_web_view_load_uri(v, u);
  return NULL;
}
static gboolean br_policy(WebKitWebView *v, WebKitPolicyDecision *d, WebKitPolicyDecisionType t, gpointer x) {
  if (t != WEBKIT_POLICY_DECISION_TYPE_NAVIGATION_ACTION) return FALSE;
  const char *u = webkit_uri_request_get_uri(webkit_navigation_action_get_request(webkit_navigation_policy_decision_get_navigation_action(WEBKIT_NAVIGATION_POLICY_DECISION(d))));
  if (u && !g_ascii_strncasecmp(u, "file:", 5)) { webkit_policy_decision_ignore(d); return TRUE; }
  return FALSE;
}

static GtkWidget *view(WebKitUserContentManager *m) {
  WebKitWebsitePolicies *p = webkit_website_policies_new_with_policies("autoplay", WEBKIT_AUTOPLAY_ALLOW, NULL);
  WebKitSettings *s = settings();
  GtkWidget *v = g_object_new(WEBKIT_TYPE_WEB_VIEW, "web-context", ctx, "settings", s, "user-content-manager", m, "website-policies", p, NULL);
  g_object_unref(p); g_object_unref(s);
  return v;
}
static gboolean place(GtkOverlay *o, GtkWidget *w, GdkRectangle *r, gpointer x) { if (w != brv) return FALSE; *r = brb; return TRUE; }

static void filter_ready(GObject *o, GAsyncResult *r, gpointer x) {
  GError *e = NULL;
  filter = webkit_user_content_filter_store_save_finish(WEBKIT_USER_CONTENT_FILTER_STORE(o), r, &e);
  if (!filter) { goLog(e ? e->message : "filter"); g_clear_error(&e); return; }
  webkit_user_content_manager_add_filter(mainm, filter);
  if (brm) webkit_user_content_manager_add_filter(brm, filter);
}

int hm_open(const char *url, const char *data, const char *cache, const char *title, int dark, const char *rules, const void *icon, int iconLen) {
  home_url = g_strdup(url);
  hm_dark(dark);
  GInputStream *is = g_memory_input_stream_new_from_data(icon, iconLen, NULL);
  GdkPixbuf *pb = gdk_pixbuf_new_from_stream(is, NULL, NULL);
  g_object_unref(is);
  if (pb) { gtk_window_set_default_icon(pb); g_object_unref(pb); }

  WebKitWebsiteDataManager *dm = webkit_website_data_manager_new("base-data-directory", data, "base-cache-directory", cache, NULL);
  ctx = webkit_web_context_new_with_website_data_manager(dm);
  g_signal_connect(ctx, "download-started", G_CALLBACK(dl_start), NULL);
  char *ck = g_build_filename(data, "cookies.sqlite", NULL);
  webkit_cookie_manager_set_persistent_storage(webkit_web_context_get_cookie_manager(ctx), ck, WEBKIT_COOKIE_PERSISTENT_STORAGE_SQLITE);
  g_free(ck);

  win = gtk_window_new(GTK_WINDOW_TOPLEVEL);
  gtk_window_set_title(GTK_WINDOW(win), title);
  int w = 1280, h = 820;
  GdkMonitor *mon = gdk_display_get_monitor(gdk_display_get_default(), 0);
  if (mon) { GdkRectangle g; gdk_monitor_get_workarea(mon, &g); if (g.width > 0) w = MIN(w, g.width * 92 / 100); if (g.height > 0) h = MIN(h, g.height * 88 / 100); }
  gtk_window_set_default_size(GTK_WINDOW(win), w, h);
  gtk_window_set_position(GTK_WINDOW(win), GTK_WIN_POS_CENTER);
  gtk_widget_set_size_request(win, MIN(w, 640), MIN(h, 480));
  g_signal_connect(win, "destroy", G_CALLBACK(gtk_main_quit), NULL);

  over = gtk_overlay_new();
  gtk_container_add(GTK_CONTAINER(win), over);
  mainm = webkit_user_content_manager_new();
  mainv = view(mainm);
  gtk_container_add(GTK_CONTAINER(over), mainv);
  g_signal_connect(over, "get-child-position", G_CALLBACK(place), NULL);
  g_signal_connect(mainv, "decide-policy", G_CALLBACK(main_policy), NULL);
  g_signal_connect(mainv, "create", G_CALLBACK(main_create), NULL);
  g_signal_connect(mainv, "permission-request", G_CALLBACK(main_perm), NULL);
  g_signal_connect(mainv, "context-menu", G_CALLBACK(main_menu), NULL);
  g_signal_connect(mainv, "web-process-terminated", G_CALLBACK(main_dead), NULL);
  if (rules && *rules) {
    char *fd = g_build_filename(cache, "filters", NULL);
    WebKitUserContentFilterStore *st = webkit_user_content_filter_store_new(fd);
    GBytes *b = g_bytes_new(rules, strlen(rules));
    webkit_user_content_filter_store_save(st, "ads", b, NULL, filter_ready, NULL);
    g_bytes_unref(b); g_free(fd);
  }
  webkit_web_view_load_uri(WEBKIT_WEB_VIEW(mainv), url);
  gtk_widget_show_all(win);
  gtk_widget_grab_focus(mainv);
  return 1;
}
void hm_loop(void) { gtk_main(); win = mainv = brv = NULL; }
static gboolean quit_cb(gpointer p) {
  if (askw) { gtk_dialog_response(GTK_DIALOG(askw), GTK_RESPONSE_CANCEL); return G_SOURCE_CONTINUE; }
  if (win) gtk_widget_destroy(win);
  return G_SOURCE_REMOVE;
}
/* 묻는 창이 떠 있으면 먼저 닫고 끝낸다 */
void hm_quit(void) { if (dlg) gtk_dialog_response(GTK_DIALOG(dlg), GTK_RESPONSE_CANCEL); quitting = 1; g_timeout_add(30, quit_cb, NULL); }
void hm_dark(int dark) { g_object_set(gtk_settings_get_default(), "gtk-application-prefer-dark-theme", dark ? TRUE : FALSE, NULL); }
void hm_title(const char *t) { if (win) gtk_window_set_title(GTK_WINDOW(win), t); }
void hm_present(void) { GtkWidget *w = dlg ? dlg : win; if (w) gtk_window_present_with_time(GTK_WINDOW(w), GDK_CURRENT_TIME); }
void hm_eval(const char *js) { if (mainv) webkit_web_view_evaluate_javascript(WEBKIT_WEB_VIEW(mainv), js, -1, NULL, NULL, NULL, NULL, NULL); }

static const char *AD_CSS = "ins.adsbygoogle,ins.kakao_ad_area,[id^=google_ads_iframe],[id^=div-gpt-ad],[id^=dablewidget],[id^=taboola-],.OUTBRAIN{display:none!important}";
void hm_br_bounds(int x, int y, int w, int h) {
  if (!win) return;
  /* 화면이 실제 픽셀로 보내므로 GTK 단위로 되돌린다 */
  int s = gtk_widget_get_scale_factor(win);
  brb.x = x / s; brb.y = y / s; brb.width = MAX(1, w / s); brb.height = MAX(1, h / s);
  if (brv) gtk_widget_queue_resize(brv);
}
void hm_br_open(const char *u, int x, int y, int w, int h) {
  if (!win) return;
  if (!brv) {
    brm = webkit_user_content_manager_new();
    if (filter) webkit_user_content_manager_add_filter(brm, filter);
    if (goAd()) {
      WebKitUserStyleSheet *c = webkit_user_style_sheet_new(AD_CSS, WEBKIT_USER_CONTENT_INJECT_ALL_FRAMES, WEBKIT_USER_STYLE_LEVEL_USER, NULL, NULL);
      webkit_user_content_manager_add_style_sheet(brm, c);
      webkit_user_style_sheet_unref(c);
    }
    brv = view(brm);
    g_signal_connect(brv, "load-changed", G_CALLBACK(br_load), NULL);
    g_signal_connect(brv, "notify::title", G_CALLBACK(br_title), NULL);
    g_signal_connect(brv, "notify::uri", G_CALLBACK(br_uri), NULL);
    g_signal_connect(brv, "notify::estimated-load-progress", G_CALLBACK(br_prog), NULL);
    g_signal_connect(brv, "create", G_CALLBACK(br_create), NULL);
    g_signal_connect(brv, "decide-policy", G_CALLBACK(br_policy), NULL);
    g_signal_connect(brv, "permission-request", G_CALLBACK(br_perm), NULL);
    gtk_overlay_add_overlay(GTK_OVERLAY(over), brv);
  }
  hm_br_bounds(x, y, w, h);
  gtk_widget_show(brv);
  if (u && *u) webkit_web_view_load_uri(WEBKIT_WEB_VIEW(brv), u);
}
void hm_br_load(const char *u) { if (brv) webkit_web_view_load_uri(WEBKIT_WEB_VIEW(brv), u); }
void hm_br_cmd(int op) {
  if (!brv) return;
  WebKitWebView *b = WEBKIT_WEB_VIEW(brv);
  switch (op) {
    case 2: webkit_web_view_go_back(b); break;
    case 3: webkit_web_view_go_forward(b); break;
    case 4: webkit_web_view_reload(b); break;
    case 5: webkit_web_view_stop_loading(b); break;
    case 6: case 9:
      gtk_widget_hide(brv); gtk_widget_grab_focus(mainv);
      if (op == 9) webkit_web_view_load_uri(b, "about:blank");
      break;
    case 7: gtk_widget_show(brv); break;
  }
}

/* 무엇으로 열지 고르는 창. 고른 번호, 닫으면 -1 */
static void pick(GtkButton *b, gpointer x) { gtk_dialog_response(GTK_DIALOG(dlg), GPOINTER_TO_INT(x) + 100); }
int hm_choose(char **names, char **descs, int n, int cur, int *keep) {
  dlg = gtk_dialog_new();
  gtk_window_set_title(GTK_WINDOW(dlg), "해피뮤직");
  gtk_window_set_position(GTK_WINDOW(dlg), GTK_WIN_POS_CENTER);
  gtk_window_set_resizable(GTK_WINDOW(dlg), FALSE);
  GtkWidget *bx = gtk_dialog_get_content_area(GTK_DIALOG(dlg)), *l = gtk_label_new(NULL), *c;
  gtk_container_set_border_width(GTK_CONTAINER(bx), 18);
  gtk_box_set_spacing(GTK_BOX(bx), 10);
  gtk_label_set_markup(GTK_LABEL(l), "<span size='x-large' weight='bold'>무엇으로 열까요?</span>");
  gtk_label_set_xalign(GTK_LABEL(l), 0);
  gtk_box_pack_start(GTK_BOX(bx), l, FALSE, FALSE, 0);
  l = gtk_label_new("좋아요, 플레이리스트, 닉네임은 고른 곳마다 따로 저장돼요.");
  gtk_label_set_xalign(GTK_LABEL(l), 0);
  gtk_box_pack_start(GTK_BOX(bx), l, FALSE, FALSE, 0);
  for (int i = 0; i < n; i++) {
    GtkWidget *b = gtk_button_new(), *t = gtk_label_new(NULL);
    char *m = g_markup_printf_escaped("<b>%s</b>\n<small>%s</small>", names[i], descs[i]);
    gtk_label_set_markup(GTK_LABEL(t), m); g_free(m);
    gtk_label_set_xalign(GTK_LABEL(t), 0);
    g_object_set(t, "margin", 6, NULL);
    gtk_container_add(GTK_CONTAINER(b), t);
    g_signal_connect(b, "clicked", G_CALLBACK(pick), GINT_TO_POINTER(i));
    gtk_box_pack_start(GTK_BOX(bx), b, FALSE, FALSE, 0);
    if (i == cur) { gtk_style_context_add_class(gtk_widget_get_style_context(b), "suggested-action"); gtk_widget_grab_focus(b); }
  }
  c = gtk_check_button_new_with_label("다음부터 묻지 않고 이걸로 열기 (설정에서 바꿀 수 있어요)");
  gtk_box_pack_start(GTK_BOX(bx), c, FALSE, FALSE, 4);
  gtk_widget_show_all(dlg);
  int r = gtk_dialog_run(GTK_DIALOG(dlg));
  *keep = gtk_toggle_button_get_active(GTK_TOGGLE_BUTTON(c));
  gtk_widget_destroy(dlg); dlg = NULL;
  while (gtk_events_pending()) gtk_main_iteration();
  return r >= 100 && r < 100 + n ? r - 100 : -1;
}
/* 앱 안 인터넷에서 받을 때만 알림을 띄운다 */
void hm_dl(const char *name) { if (brv && gtk_widget_get_visible(brv)) goBr("dl", "", (char *)name, 100, webkit_web_view_can_go_back(WEBKIT_WEB_VIEW(brv)), webkit_web_view_can_go_forward(WEBKIT_WEB_VIEW(brv))); }
