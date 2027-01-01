package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"sync"
)

// 해피 백신(PC): 누를 때만 Windows 에 들어 있는 Defender 로 검사
var (
	avMu   sync.Mutex
	avBusy bool
	avCode = -1 // -1 아직 안 함, 0 깨끗함, 2 위험 발견, 1 실패
)

func avRoutes(m *http.ServeMux) {
	m.HandleFunc("/api/av/status", func(w http.ResponseWriter, r *http.Request) {
		s := avStatus()
		avMu.Lock()
		s["busy"], s["code"] = avBusy, avCode
		avMu.Unlock()
		json.NewEncoder(w).Encode(s)
	})
	m.HandleFunc("/api/av/poll", func(w http.ResponseWriter, r *http.Request) {
		avMu.Lock()
		defer avMu.Unlock()
		json.NewEncoder(w).Encode(map[string]any{"busy": avBusy, "code": avCode})
	})
	m.HandleFunc("/api/av/scan", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "POST" {
			http.Error(w, "method", 405)
			return
		}
		avMu.Lock()
		defer avMu.Unlock()
		if !avBusy {
			avBusy = true
			go func() {
				c := avScan()
				avMu.Lock()
				avBusy, avCode = false, c
				avMu.Unlock()
			}()
		}
		io.WriteString(w, "1")
	})
	m.HandleFunc("/api/av/stop", func(w http.ResponseWriter, r *http.Request) { avStop(); io.WriteString(w, "1") })
	// 변조 확인용 지문
	m.HandleFunc("/api/av/self", func(w http.ResponseWriter, r *http.Request) {
		sum := func(b []byte) string { h := sha256.Sum256(b); return fmt.Sprintf("%X", h[:]) }
		o := map[string]string{"exe": "", "web": ""}
		if p, err := os.Executable(); err == nil {
			if b, err := os.ReadFile(p); err == nil {
				o["exe"] = sum(b)
			}
		}
		if b, err := os.ReadFile(filepath.Join(dataDir, "web_index.html")); err == nil && webVer(string(b)) == r.URL.Query().Get("v") {
			o["web"] = sum(b)
		}
		json.NewEncoder(w).Encode(o)
	})
	m.HandleFunc("/api/av/open", func(w http.ResponseWriter, r *http.Request) { avOpen(); io.WriteString(w, "1") })
}
