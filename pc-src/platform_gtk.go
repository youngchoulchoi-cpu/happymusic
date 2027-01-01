//go:build gtk

package main

// 리눅스: 창(GTK 3 + WebKitGTK), 업데이트, 브라우저로 열기

/*
#cgo pkg-config: gtk+-3.0 webkit2gtk-4.1
#cgo CFLAGS: -Wno-deprecated-declarations
#include <stdlib.h>
#include "ui_gtk.h"
*/
import "C"

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"unsafe"
)

const appName = "해피뮤직"

var (
	gtkOK   bool
	winOn   atomic.Bool
	jobMu   sync.Mutex
	jobs    = map[uint32]func(){}
	jobN    uint32
	chooseN atomic.Bool
)

func init() { runtime.LockOSThread() }

// 화면 일은 모두 창을 만든 스레드에서
func onUI(f func()) {
	if !gtkOK {
		return
	}
	jobMu.Lock()
	jobN++
	id := jobN
	jobs[id] = f
	jobMu.Unlock()
	C.hm_post(C.guint(id))
}

func withC(s string, f func(*C.char)) { c := C.CString(s); defer C.free(unsafe.Pointer(c)); f(c) }

//export goRun
func goRun(id C.guint) {
	jobMu.Lock()
	f := jobs[uint32(id)]
	delete(jobs, uint32(id))
	jobMu.Unlock()
	if f != nil {
		f()
	}
}

//export goOpen
func goOpen(u *C.char) { openURL(C.GoString(u)) }

//export goLog
func goLog(s *C.char) { log.Print("ui: ", C.GoString(s)) }

//export goAd
func goAd() C.int {
	if adOn() {
		return 1
	}
	return 0
}

// 답해 둔 권한: 없으면 -1. 마이크를 거절한 것은 기억하지 않아 다음에 다시 묻는다
//
//export goPerm
func goPerm(k *C.char, v C.int) C.int {
	n := C.GoString(k)
	if v >= 0 {
		if v == 1 || n != "perm_mic" {
			os.WriteFile(prefPath(n), []byte(fmt.Sprint(int(v))), 0o600)
		}
		return v
	}
	switch p, _ := readPref(n); p {
	case "1":
		return 1
	case "0":
		return 0
	}
	return -1
}

//export goDest
func goDest(n *C.char) *C.char {
	d := userDir("DOWNLOAD")
	if d == "" {
		h, _ := os.UserHomeDir()
		d = filepath.Join(h, "Downloads")
		os.MkdirAll(d, 0o755)
	}
	name := strings.TrimLeft(filepath.Base(C.GoString(n)), ".")
	if name == "" || name == "/" {
		name = "download"
	}
	p := filepath.Join(d, name)
	ext := filepath.Ext(name)
	for i := 1; i < 1000; i++ {
		if _, err := os.Lstat(p); err != nil {
			break
		}
		p = filepath.Join(d, fmt.Sprintf("%s (%d)%s", strings.TrimSuffix(name, ext), i, ext))
	}
	withC(filepath.Base(p), func(c *C.char) { C.hm_dl(c) })
	return C.CString(p)
}

// 값은 항상 JSON 으로 다시 만들어 넣으므로 웹페이지가 메인 화면에 코드를 넣을 수 없다
//
//export goBr
func goBr(e, u, t *C.char, p, b, f C.int) {
	cut := func(s string, n int) string {
		if r := []rune(s); len(r) > n {
			return string(r[:n])
		}
		return s
	}
	j, _ := json.Marshal(map[string]any{"e": C.GoString(e), "u": cut(C.GoString(u), 4096), "t": cut(C.GoString(t), 300), "p": int(p), "b": b != 0, "f": f != 0})
	withC("window.onBrowser&&onBrowser("+string(j)+")", func(c *C.char) { C.hm_eval(c) })
}

// ---------- 시작 ----------

func selfExe() string {
	p, err := os.Executable()
	if err != nil {
		return os.Args[0]
	}
	if r, err := filepath.EvalSymlinks(p); err == nil {
		p = r
	}
	return p
}

// 앱 안 업데이트로 받은 프로그램 자리 (관리자 암호 없이 바꿀 수 있는 내 폴더)
func userBin() string { return filepath.Join(appDataDir(), "bin", "happymusic") }

func platformPreflight(args []string) bool {
	for i, a := range args {
		if a == "--version" {
			fmt.Println(AppVersion)
			return true
		}
		if strings.HasPrefix(a, "file://") {
			args[i] = uriPath(a)
		}
	}
	// 깔린 것보다 새것을 받아 뒀으면 그걸로 켠다. 깔린 게 더 새것이면 받아 둔 것은 지운다
	if ub := userBin(); selfExe() != ub && os.Getenv("HM_NOSWITCH") == "" {
		if _, err := os.Stat(ub); err == nil {
			if v := exeVersion(ub); v != "" && vcmp(v, AppVersion) > 0 {
				log.Print(syscall.Exec(ub, append([]string{ub}, args...), os.Environ()))
			} else if strings.HasPrefix(selfExe(), "/usr/") {
				os.Remove(ub)
			}
		}
	}
	return false
}

func appDataDir() string {
	if d := os.Getenv("HM_DATA"); d != "" {
		return d
	}
	if d := os.Getenv("XDG_DATA_HOME"); filepath.IsAbs(d) {
		return filepath.Join(d, "happymusic")
	}
	h, _ := os.UserHomeDir()
	return filepath.Join(h, ".local", "share", "happymusic")
}

var udRe = regexp.MustCompile(`(?m)^XDG_(\w+)_DIR="([^"]+)"`)

// 음악·다운로드 폴더 (한글 이름이어도 찾는다)
func userDir(k string) string {
	h, _ := os.UserHomeDir()
	cfg := os.Getenv("XDG_CONFIG_HOME")
	if cfg == "" {
		cfg = filepath.Join(h, ".config")
	}
	b, _ := os.ReadFile(filepath.Join(cfg, "user-dirs.dirs"))
	p := filepath.Join(h, map[string]string{"MUSIC": "Music", "DOWNLOAD": "Downloads", "DESKTOP": "Desktop"}[k])
	for _, m := range udRe.FindAllStringSubmatch(string(b), -1) {
		if m[1] == k {
			p = filepath.Clean(strings.Replace(m[2], "$HOME", h, 1))
		}
	}
	if st, err := os.Stat(p); err != nil || !st.IsDir() || p == filepath.Clean(h) {
		return ""
	}
	return p
}

func scanRoots() []string {
	if s := os.Getenv("HM_SCAN"); s != "" {
		return strings.Split(s, string(os.PathListSeparator))
	}
	var out []string
	if m := userDir("MUSIC"); m != "" {
		out = append(out, m)
	}
	h, _ := os.UserHomeDir()
	out = append(out, h)
	u := filepath.Base(h)
	for _, d := range []string{"/media/" + u, "/run/media/" + u, "/mnt"} {
		if st, err := os.Stat(d); err == nil && st.IsDir() {
			out = append(out, d)
		}
	}
	return out
}

func cleanupOld() {}

func fatal(msg string) {
	fmt.Fprintln(os.Stderr, msg)
	for _, c := range [][]string{{"zenity", "--error", "--title=" + appName, "--text=" + msg}, {"kdialog", "--error", msg}} {
		if p, err := exec.LookPath(c[0]); err == nil {
			exec.Command(p, c[1:]...).Run()
			break
		}
	}
	os.Exit(1)
}

func installUpdate(newExe string) error {
	dst := userBin()
	if err := os.MkdirAll(filepath.Dir(dst), 0o755); err != nil {
		return err
	}
	if st, err := os.Stat(newExe); err != nil || st.Size() < 1<<20 {
		return errors.New("bad update")
	}
	if err := os.Chmod(newExe, 0o755); err != nil {
		return err
	}
	// 켜지지 않는 파일이면 바꾸지 않는다 (시스템이 너무 오래됐을 때)
	c := exec.Command(newExe, "--version")
	c.Env = append(os.Environ(), "HM_NOSWITCH=1")
	if o, err := c.Output(); err != nil || vcmp(strings.TrimSpace(string(o)), AppVersion) <= 0 {
		return fmt.Errorf("new program does not start: %q %v", o, err)
	}
	// 켜져 있는 파일도 이름 바꾸기로는 안전하게 갈아 끼울 수 있다
	if err := os.Rename(newExe, dst); err != nil {
		return err
	}
	flag := "--wait"
	if !winOn.Load() {
		flag = "--noopen"
	}
	n := exec.Command(dst, flag)
	n.SysProcAttr = &syscall.SysProcAttr{Setsid: true}
	return n.Start()
}

// ---------- 창 ----------

func openWindow(first, ask bool) {
	if !first {
		openBrowser(readOpener())
		return
	}
	// 엔비디아 드라이버에서 창이 하얗게만 나오는 WebKitGTK 문제를 피한다
	if _, err := os.Stat("/proc/driver/nvidia/version"); err == nil && os.Getenv("WEBKIT_DISABLE_DMABUF_RENDERER") == "" {
		C.setenv(C.CString("WEBKIT_DISABLE_DMABUF_RENDERER"), C.CString("1"), 1)
	}
	gtkOK = C.hm_init() != 0
	if !gtkOK {
		log.Print("no display")
		fatal("화면을 열 수 없어요. 데스크톱에 로그인한 상태에서 켜 주세요.")
	}
	o, ok := pickOpener(ask)
	if !ok {
		os.Remove(filepath.Join(appDataDir(), "booting"))
		requestQuit()
		return
	}
	if o.Exe != "" {
		openBrowser(o.Exe)
		return
	}
	runWindow()
	requestQuit()
}

func runWindow() {
	dark := 0
	if o, err := exec.Command("gsettings", "get", "org.gnome.desktop.interface", "color-scheme").Output(); err == nil && strings.Contains(string(o), "dark") {
		dark = 1
	}
	data := filepath.Join(appDataDir(), "webview")
	cache := filepath.Join(appDataDir(), "cache")
	os.MkdirAll(data, 0o700)
	os.MkdirAll(cache, 0o700)
	cs := []*C.char{C.CString(localURL()), C.CString(data), C.CString(cache), C.CString(appName), C.CString(adRules())}
	C.hm_open(cs[0], cs[1], cs[2], cs[3], C.int(dark), cs[4], unsafe.Pointer(&iconPNG[0]), C.int(len(iconPNG)))
	for _, c := range cs {
		C.free(unsafe.Pointer(c))
	}
	winOn.Store(true)
	C.hm_loop()
	winOn.Store(false)
}

// 광고 회사 주소를 막는 WebKit 규칙
func adRules() string {
	if !adOn() {
		return ""
	}
	type m = map[string]any
	var r []m
	seen := map[string]bool{}
	for _, h := range strings.Fields(adHosts) {
		if !seen[h] {
			seen[h] = true
			r = append(r, m{"trigger": m{"url-filter": `^https?://([^/:]+\.)?` + strings.ReplaceAll(h, ".", `\.`) + `[/:]`}, "action": m{"type": "block"}})
		}
	}
	j, _ := json.Marshal(r)
	return string(j)
}

func uiTitleBar(dark bool, color string) {
	d := C.int(0)
	if dark {
		d = 1
	}
	onUI(func() { C.hm_dark(d) })
}

func uiTitle(t string) {
	if t != "" {
		onUI(func() { withC(t, func(c *C.char) { C.hm_title(c) }) })
	}
}

func uiFocus() bool {
	if !winOn.Load() && !chooseN.Load() {
		return false
	}
	onUI(func() { C.hm_present() })
	return true
}

func uiQuit()     { onUI(func() { C.hm_quit() }) }
func allowFocus() {}

// ---------- 앱 안 인터넷 ----------

func safeURL(u string) bool {
	l := strings.ToLower(strings.TrimSpace(u))
	return strings.HasPrefix(l, "https://") || strings.HasPrefix(l, "http://")
}

func brHas() bool { return winOn.Load() }

func uiBrOpen(u string, x, y, w, h int) bool {
	if !winOn.Load() {
		return false
	}
	if !safeURL(u) {
		u = ""
	}
	onUI(func() {
		withC(u, func(c *C.char) { C.hm_br_open(c, C.int(x), C.int(y), C.int(w), C.int(h)) })
	})
	return true
}

func uiBrLoad(u string) {
	if safeURL(u) {
		onUI(func() { withC(u, func(c *C.char) { C.hm_br_load(c) }) })
	}
}
func uiBrBounds(x, y, w, h int) {
	onUI(func() { C.hm_br_bounds(C.int(x), C.int(y), C.int(w), C.int(h)) })
}
func uiBrCmd(op int) { onUI(func() { C.hm_br_cmd(C.int(op)) }) }

func openURL(u string) bool {
	if !safeURL(u) && !strings.HasPrefix(strings.ToLower(u), "mailto:") {
		return false
	}
	c := exec.Command("xdg-open", u)
	if err := c.Start(); err != nil {
		log.Print("open: ", err)
		return false
	}
	go c.Wait()
	return true
}

func openSysSettings(u string) bool { return false }

// ---------- 무엇으로 열지 ----------

type opener struct{ Name, Exe string } // Exe 가 비면 해피뮤직 자체 창

var linuxBrowsers = []struct {
	name string
	cmd  []string
	app  bool
}{
	{"Google Chrome", []string{"google-chrome-stable", "google-chrome"}, true},
	{"네이버 웨일", []string{"naver-whale-stable", "naver-whale"}, true},
	{"Microsoft Edge", []string{"microsoft-edge-stable", "microsoft-edge"}, true},
	{"Chromium", []string{"chromium", "chromium-browser"}, true},
	{"Brave", []string{"brave-browser", "brave"}, true},
	{"Vivaldi", []string{"vivaldi-stable", "vivaldi"}, true},
	{"Firefox", []string{"firefox"}, false},
}

func findBrowsers() []opener {
	var out []opener
	for _, b := range linuxBrowsers {
		for _, c := range b.cmd {
			if p, err := exec.LookPath(c); err == nil {
				out = append(out, opener{b.name, p})
				break
			}
		}
	}
	return out
}

func isChromium(p string) bool {
	for _, b := range linuxBrowsers {
		for _, c := range b.cmd {
			if c == filepath.Base(p) {
				return b.app
			}
		}
	}
	return false
}

// 스냅 브라우저는 숨김 폴더에 전용 프로필을 못 만든다
func isSnap(p string) bool {
	if strings.HasPrefix(p, "/snap/") {
		return true
	}
	r, err := filepath.EvalSymlinks(p)
	if err != nil {
		return false
	}
	if filepath.Base(r) == "snap" {
		return true
	}
	f, err := os.Open(r)
	if err != nil {
		return false
	}
	defer f.Close()
	b, _ := io.ReadAll(io.LimitReader(f, 4096))
	return strings.HasPrefix(string(b), "#!") && strings.Contains(string(b), "/snap/bin/")
}

func openAsk() bool { v, ok := readPref("open_ask"); return !ok || v != "0" }
func setOpenAsk(on bool) {
	v := "0"
	if on {
		v = "1"
	}
	os.WriteFile(prefPath("open_ask"), []byte(v), 0o600)
}
func readOpener() string { v, _ := readPref("open_with"); return v }

func pickOpener(ask bool) (opener, bool) {
	list := append([]opener{{"해피뮤직 창", ""}}, findBrowsers()...)
	last, had := readPref("open_with")
	cur := -1
	for i, o := range list {
		if had && o.Exe == last {
			cur = i
		}
	}
	if len(list) == 1 {
		return list[0], true
	}
	if cur >= 0 && (!ask || !openAsk()) {
		return list[cur], true
	}
	if cur < 0 {
		cur = 0
	}
	n := len(list)
	sz := C.size_t(n) * C.size_t(unsafe.Sizeof(uintptr(0)))
	nm, ds := (**C.char)(C.malloc(sz)), (**C.char)(C.malloc(sz))
	a, b := unsafe.Slice(nm, n), unsafe.Slice(ds, n)
	for i, o := range list {
		d := "주소창 없는 앱 창으로 열려요"
		if o.Exe == "" {
			d = "앱 안 인터넷까지 모든 기능을 쓸 수 있어요 (추천)"
		} else if !isChromium(o.Exe) {
			d = "브라우저 창으로 열려요"
		}
		a[i], b[i] = C.CString(o.Name), C.CString(d)
	}
	var keep C.int
	chooseN.Store(true)
	i := int(C.hm_choose(nm, ds, C.int(n), C.int(cur), &keep))
	chooseN.Store(false)
	for k := range list {
		C.free(unsafe.Pointer(a[k]))
		C.free(unsafe.Pointer(b[k]))
	}
	C.free(unsafe.Pointer(nm))
	C.free(unsafe.Pointer(ds))
	if i < 0 {
		return opener{}, false
	}
	os.WriteFile(prefPath("open_with"), []byte(list[i].Exe), 0o600)
	setOpenAsk(keep == 0)
	return list[i], true
}

func openBrowser(b string) {
	if b == "" {
		openURL(localURL())
		return
	}
	arg, track := []string{localURL()}, false
	if isChromium(b) {
		arg = []string{"--app=" + localURL()}
		if !isSnap(b) {
			track = true
			arg = append(arg, "--user-data-dir="+filepath.Join(appDataDir(), "browser-"+filepath.Base(b)), "--no-first-run", "--no-default-browser-check",
				"--disable-features=Translate", "--window-size=1280,820", "--autoplay-policy=no-user-gesture-required")
			if a := adArg(); a != "" {
				arg = append(arg, a)
			}
		}
	}
	c := exec.Command(b, arg...)
	if err := c.Start(); err != nil {
		log.Print("browser: ", err)
		openURL(localURL())
		return
	}
	if track && !browserOn {
		browserOn = true
		go func() { c.Wait(); close(browserDone) }()
	} else {
		go c.Wait()
	}
}
