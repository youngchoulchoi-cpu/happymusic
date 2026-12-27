package main

// 처음 열 때 "무슨 브라우저로 열까요?" 창과, 이 PC에 깔린 브라우저 찾기

import (
	"encoding/binary"
	"log"
	"os"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
	"sync/atomic"
	"syscall"
	"unsafe"

	"github.com/jchv/go-webview2/webviewloader"
	"golang.org/x/sys/windows/registry"
)

type opener struct{ Name, Exe string } // Exe 가 비면 해피뮤직 자체 창

var (
	pTaskDialog  = syscall.NewLazyDLL("comctl32.dll").NewProc("TaskDialogIndirect")
	pEnumWindows = user32.NewProc("EnumWindows")
	pGetClass    = user32.NewProc("GetClassNameW")
	pGetText     = user32.NewProc("GetWindowTextW")
	pIsVisible   = user32.NewProc("IsWindowVisible")
	choosing     atomic.Bool
)

var knownNames = map[string]string{"msedge": "Microsoft Edge", "chrome": "Google Chrome", "whale": "네이버 웨일", "firefox": "Firefox", "brave": "Brave", "vivaldi": "Vivaldi", "opera": "Opera"}

func exeBase(p string) string {
	return strings.TrimSuffix(strings.ToLower(filepath.Base(p)), ".exe")
}

// 앱 창(--app)과 전용 프로필을 쓸 수 있는 크롬 계열
func isChromium(p string) bool {
	switch exeBase(p) {
	case "msedge", "chrome", "whale", "brave", "vivaldi", "chromium":
		return true
	}
	return false
}

func cmdExe(c string) string {
	c = strings.TrimSpace(c)
	if strings.HasPrefix(c, `"`) {
		if i := strings.Index(c[1:], `"`); i >= 0 {
			return c[1 : 1+i]
		}
	}
	if i := strings.Index(strings.ToLower(c), ".exe"); i >= 0 {
		return c[:i+4]
	}
	return c
}

// 윈도우에 등록된 브라우저 전부 + 흔한 설치 위치
func findBrowsers() []opener {
	var out []opener
	seen := map[string]bool{}
	add := func(name, exe string) {
		if s, err := registry.ExpandString(exe); err == nil {
			exe = s
		}
		exe = filepath.Clean(exe)
		st, err := os.Stat(exe)
		if err != nil || st.IsDir() || seen[strings.ToLower(exe)] || exeBase(exe) == "iexplore" {
			return
		}
		seen[strings.ToLower(exe)] = true
		if n := knownNames[exeBase(exe)]; n != "" && !strings.Contains(strings.ToLower(name), "beta") && !strings.Contains(strings.ToLower(name), "dev") {
			name = n
		}
		if name == "" || strings.HasPrefix(name, "@") {
			name = filepath.Base(exe)
		}
		out = append(out, opener{name, exe})
	}
	const base = `SOFTWARE\Clients\StartMenuInternet`
	for _, r := range []struct {
		k registry.Key
		a uint32
	}{{registry.CURRENT_USER, 0}, {registry.LOCAL_MACHINE, registry.WOW64_64KEY}, {registry.LOCAL_MACHINE, registry.WOW64_32KEY}} {
		k, err := registry.OpenKey(r.k, base, registry.ENUMERATE_SUB_KEYS|r.a)
		if err != nil {
			continue
		}
		subs, _ := k.ReadSubKeyNames(-1)
		k.Close()
		for _, s := range subs {
			c, err := registry.OpenKey(r.k, base+`\`+s+`\shell\open\command`, registry.QUERY_VALUE|r.a)
			if err != nil {
				continue
			}
			cmd, _, _ := c.GetStringValue("")
			c.Close()
			name := s
			if n, err := registry.OpenKey(r.k, base+`\`+s, registry.QUERY_VALUE|r.a); err == nil {
				if v, _, err := n.GetStringValue(""); err == nil && v != "" {
					name = v
				}
				n.Close()
			}
			if cmd != "" {
				add(name, cmdExe(cmd))
			}
		}
	}
	for _, p := range []string{`Microsoft\Edge\Application\msedge.exe`, `Google\Chrome\Application\chrome.exe`, `Naver\Naver Whale\Application\whale.exe`, `Mozilla Firefox\firefox.exe`, `BraveSoftware\Brave-Browser\Application\brave.exe`, `Vivaldi\Application\vivaldi.exe`} {
		for _, env := range []string{"ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"} {
			if b := os.Getenv(env); b != "" {
				add("", filepath.Join(b, p))
			}
		}
	}
	rank := func(o opener) int {
		for i, n := range []string{"msedge", "chrome", "whale"} {
			if exeBase(o.Exe) == n {
				return i
			}
		}
		return 9
	}
	sort.SliceStable(out, func(a, b int) bool { return rank(out[a]) < rank(out[b]) })
	return out
}

func prefPath(n string) string { return filepath.Join(appDataDir(), n) }

func readPref(n string) (string, bool) {
	b, err := os.ReadFile(prefPath(n))
	return strings.TrimSpace(string(b)), err == nil
}

func openAsk() bool { v, ok := readPref("open_ask"); return !ok || v != "0" }

func setOpenAsk(on bool) {
	v := "0"
	if on {
		v = "1"
	}
	os.WriteFile(prefPath("open_ask"), []byte(v), 0o600)
}

func hasEngine() bool {
	v, err := webviewloader.GetInstalledVersion()
	if err != nil || v == "" {
		log.Printf("WebView2 runtime: %q %v", v, err)
		return false
	}
	return true
}

// 무엇으로 열지 정한다. ask 가 false 면 지난번 고른 것으로 (없으면 물어봄)
func pickOpener(ask bool) (opener, bool) {
	list := findBrowsers()
	if hasEngine() || len(list) == 0 {
		list = append([]opener{{"해피뮤직 창", ""}}, list...)
	}
	last, had := readPref("open_with")
	cur := -1
	for i, o := range list {
		if had && strings.EqualFold(o.Exe, last) {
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
	choosing.Store(true)
	i, keep, ok := askOpener(list, cur)
	choosing.Store(false)
	if !ok {
		return opener{}, false
	}
	os.WriteFile(prefPath("open_with"), []byte(list[i].Exe), 0o600)
	setOpenAsk(!keep)
	return list[i], true
}

func askOpener(list []opener, cur int) (int, bool, bool) {
	var keepAlive []*uint16
	str := func(s string) uint64 {
		p := u16(s)
		keepAlive = append(keepAlive, p)
		return uint64(uintptr(unsafe.Pointer(p)))
	}
	le := binary.LittleEndian
	var btn []byte
	for i, o := range list {
		d := "주소창 없는 앱 창으로 열려요"
		if o.Exe == "" {
			d = "앱 안 인터넷까지 모든 기능을 쓸 수 있어요 (추천)"
		} else if !isChromium(o.Exe) {
			d = "브라우저 창으로 열려요"
		}
		btn = le.AppendUint32(btn, uint32(100+i))
		btn = le.AppendUint64(btn, str(o.Name+"\n"+d))
	}
	// TASKDIALOGCONFIG (64비트, 1바이트 정렬, 160바이트)
	c := le.AppendUint32(nil, 160)
	c = le.AppendUint64(c, 0) // 부모 창
	h, _, _ := pGetModuleH.Call(0)
	c = le.AppendUint64(c, uint64(h))
	c = le.AppendUint32(c, 0x8|0x10) // 닫기 허용 | 큰 버튼 목록
	c = le.AppendUint32(c, 8)        // [취소]
	c = le.AppendUint64(c, str(appName))
	c = le.AppendUint64(c, 1) // 아이콘
	c = le.AppendUint64(c, str("무슨 브라우저로 열까요?"))
	c = le.AppendUint64(c, str("좋아요, 플레이리스트, 닉네임은 고른 곳마다 따로 저장돼요."))
	c = le.AppendUint32(c, uint32(len(list)))
	c = le.AppendUint64(c, uint64(uintptr(unsafe.Pointer(&btn[0]))))
	c = le.AppendUint32(c, uint32(100+cur))
	c = le.AppendUint32(c, 0)
	c = le.AppendUint64(c, 0)
	c = le.AppendUint32(c, 0)
	c = le.AppendUint64(c, str("다음부터 묻지 않고 이걸로 열기 (설정에서 바꿀 수 있어요)"))
	for len(c) < 156 {
		c = le.AppendUint64(c, 0)
	}
	c = le.AppendUint32(c, 0)
	var id, chk int32
	hr, _, _ := pTaskDialog.Call(uintptr(unsafe.Pointer(&c[0])), uintptr(unsafe.Pointer(&id)), 0, uintptr(unsafe.Pointer(&chk)))
	runtime.KeepAlive(keepAlive)
	runtime.KeepAlive(btn)
	runtime.KeepAlive(c)
	if int32(hr) < 0 {
		log.Printf("TaskDialog: %08x", uint32(hr))
		return cur, false, true
	}
	i := int(id) - 100
	return i, chk != 0, i >= 0 && i < len(list)
}

// 브라우저로 열린 해피뮤직 창 찾기 (제목이 지금 화면 제목으로 시작하는 브라우저 창)
var enumHit uintptr
var enumCB = syscall.NewCallback(func(h, _ uintptr) uintptr {
	if r, _, _ := pIsVisible.Call(h); r == 0 {
		return 1
	}
	var b [512]uint16
	pGetClass.Call(h, uintptr(unsafe.Pointer(&b[0])), 512)
	cls := syscall.UTF16ToString(b[:])
	if !strings.HasPrefix(cls, "Chrome_WidgetWin") && cls != "MozillaWindowClass" {
		return 1
	}
	b = [512]uint16{}
	pGetText.Call(h, uintptr(unsafe.Pointer(&b[0])), 512)
	if strings.HasPrefix(syscall.UTF16ToString(b[:]), lastTitle.Load().(string)) {
		enumHit = h
		return 0
	}
	return 1
})

func findAppWindow() uintptr {
	mu.Lock()
	defer mu.Unlock()
	enumHit = 0
	pEnumWindows.Call(enumCB, 0)
	return enumHit
}
