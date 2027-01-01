//go:build !windows && !gtk

package main

import "time"

func avStatus() map[string]any {
	return map[string]any{"ok": true, "def": true, "av": []string{"Windows Defender"}}
}
func avScan() int { time.Sleep(1500 * time.Millisecond); return 0 }
func avStop()     {}
func avOpen()     {}
