//go:build gtk

package main

import (
	"errors"
	"os/exec"
	"path/filepath"
	"sync/atomic"
)

// 해피 백신(리눅스): ClamAV 가 깔려 있을 때만, 누르면 받은 파일 폴더를 검사
var avCmd atomic.Pointer[exec.Cmd]

func avStatus() map[string]any {
	_, err := exec.LookPath("clamscan")
	return map[string]any{"ok": true, "def": err == nil, "av": []string{}, "sig": ""}
}

func avScan() int {
	dirs := []string{}
	for _, k := range []string{"DOWNLOAD", "DESKTOP"} {
		if d := userDir(k); d != "" {
			dirs = append(dirs, filepath.Clean(d))
		}
	}
	if len(dirs) == 0 {
		return 1
	}
	c := exec.Command("clamscan", append([]string{"-r", "-i", "--no-summary", "--"}, dirs...)...)
	avCmd.Store(c)
	defer avCmd.Store(nil)
	err := c.Run()
	if err == nil {
		return 0
	}
	var e *exec.ExitError
	if errors.As(err, &e) && e.ExitCode() == 1 {
		return 2
	}
	return 1
}

func avStop() {
	if c := avCmd.Load(); c != nil && c.Process != nil {
		c.Process.Kill()
	}
}
func avOpen() {}
