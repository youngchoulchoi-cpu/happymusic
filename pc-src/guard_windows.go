package main

import (
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"sync/atomic"
	"time"
	"unicode/utf16"
)

var avCmd atomic.Pointer[exec.Cmd]

func psOut(script string) []byte {
	u := utf16.Encode([]rune("$ProgressPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + script))
	b := make([]byte, len(u)*2)
	for i, c := range u {
		binary.LittleEndian.PutUint16(b[i*2:], c)
	}
	c := hidden("powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", base64.StdEncoding.EncodeToString(b))
	t := time.AfterFunc(20*time.Second, func() {
		if c.Process != nil {
			c.Process.Kill()
		}
	})
	defer t.Stop()
	o, _ := c.Output()
	return o
}

func avStatus() map[string]any {
	s := map[string]any{"ok": false}
	o := psOut(`$a=@(Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct -ErrorAction SilentlyContinue|ForEach-Object{$_.displayName});$d=Get-MpComputerStatus -ErrorAction SilentlyContinue;$t='';if($d.AntivirusSignatureLastUpdated){$t=$d.AntivirusSignatureLastUpdated.ToString('yyyy-MM-dd')};@{ok=$true;av=$a;def=[bool]$d.AntivirusEnabled;sig=$t}|ConvertTo-Json -Compress`)
	json.Unmarshal(o, &s)
	return s
}

func mpCmd() string {
	l, _ := filepath.Glob(filepath.Join(os.Getenv("ProgramData"), "Microsoft", "Windows Defender", "Platform", "*", "MpCmdRun.exe"))
	if len(l) > 0 {
		sort.Slice(l, func(i, j int) bool { return vcmp(verDir(l[i]), verDir(l[j])) < 0 })
		return l[len(l)-1]
	}
	return filepath.Join(os.Getenv("ProgramFiles"), "Windows Defender", "MpCmdRun.exe")
}

// "4.18.24090.11-0" → "4.18.24090.11"
func verDir(p string) string {
	v := filepath.Base(filepath.Dir(p))
	for i, c := range v {
		if c == '-' {
			return v[:i]
		}
	}
	return v
}

func avScan() int {
	c := hidden(mpCmd(), "-Scan", "-ScanType", "1")
	avCmd.Store(c)
	defer avCmd.Store(nil)
	err := c.Run()
	if err == nil {
		return 0
	}
	var e *exec.ExitError
	if errors.As(err, &e) && e.ExitCode() == 2 {
		return 2
	}
	return 1
}
func avStop() { hidden(mpCmd(), "-Scan", "-Cancel").Run() }
func avOpen() { hidden("explorer.exe", "windowsdefender://threat").Start() }
