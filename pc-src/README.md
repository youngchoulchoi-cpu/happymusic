# 해피뮤직 PC (Windows)

휴대폰 앱과 **같은 화면 파일**(`web/index.html`)을 씁니다. 화면 업데이트(`update.json`의 `version`/`web`)는 휴대폰과 PC에 동시에 적용돼요.

- `update.json`의 `native`/`apkUrl` → 안드로이드 앱, `pc`/`pcUrl` → PC 프로그램 업데이트
- 빌드: `cp ../index.html web/index.html && GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o HappyMusic-Setup.exe .`
- 아이콘·버전 정보: `res/` → `llvm-rc` + `llvm-cvtres`로 `rsrc_windows_amd64.syso` 생성

## 1.1
- WebView2(윈도우 내장 Edge 엔진)를 프로그램 창에 직접 넣음 → 브라우저 창이 아닌 진짜 프로그램 창
- 의존성: github.com/jchv/go-webview2, go-winloader, golang.org/x/sys v0.30.0 (`third_party/`에 넣고 go.mod replace로 빌드)
- `third_party/go-webview2-webview.go.patched`: 확대/축소·상태 표시줄·브라우저 단축키를 끈 수정본

## 2.4
- 광고 차단 (`adblock.go`): 광고 회사 주소를 `--host-resolver-rules`로 못 찾게 함. 해피뮤직 창과 크롬 계열 앱 창 모두 적용, 켜고 끄기는 다시 열 때 적용
- 받은 화면을 지우고 내장 화면으로 돌아가는 조건을 "세 번 내보냈는데 한 번도 안 떴을 때"로 바꿈

## 리눅스 1.0
- 같은 Go 코드에 `-tags gtk` 를 붙여 빌드. 창은 GTK 3 + WebKitGTK 4.1 (`ui_gtk.c`, `platform_gtk.go`), 버전은 `ver_gtk.go`
- `linux/build.sh <결과 폴더>` → `.deb`, `.tar.gz`, 업데이트용 프로그램 파일
- `update.json`의 `linux`/`linuxUrl`/`linuxSha` → 리눅스 프로그램 업데이트. 받은 파일은 `~/.local/share/happymusic/bin`에 두고 그걸로 켬
