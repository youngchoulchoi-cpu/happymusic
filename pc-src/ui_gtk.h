#include <gtk/gtk.h>
#include <webkit2/webkit2.h>

int hm_init(void);
void hm_post(guint id);
int hm_open(const char *url, const char *data, const char *cache, const char *title, int dark, const char *rules, const void *icon, int iconLen);
void hm_loop(void);
void hm_quit(void);
void hm_dark(int dark);
void hm_title(const char *t);
void hm_present(void);
void hm_eval(const char *js);
void hm_br_open(const char *u, int x, int y, int w, int h);
void hm_br_load(const char *u);
void hm_br_bounds(int x, int y, int w, int h);
void hm_br_cmd(int op);
int hm_choose(char **names, char **descs, int n, int cur, int *keep);
void hm_dl(const char *name);
