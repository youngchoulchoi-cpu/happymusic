//go:build gtk && hmtest

package main

// 자동 시험용 (배포판에는 안 들어감): 화면에 코드를 실행하고 답을 받는다
import (
	"io"
	"net/http"
	"strconv"
)

/*
#include "ui_gtk.h"
*/
import "C"

func init() {
	ans := make(chan string, 1)
	m := http.NewServeMux()
	m.HandleFunc("/ans", func(w http.ResponseWriter, r *http.Request) { b, _ := io.ReadAll(r.Body); ans <- string(b) })
	m.HandleFunc("/js", func(w http.ResponseWriter, r *http.Request) {
		b, _ := io.ReadAll(r.Body)
		js := "(async()=>{let a;try{a=JSON.stringify(await (window.__e||eval)(" + strconv.Quote(string(b)) + "))}catch(e){a='ERR '+e}fetch('http://127.0.0.1:47999/ans',{method:'POST',mode:'no-cors',body:String(a)})})()"
		onUI(func() { withC(js, func(c *C.char) { C.hm_eval(c) }) })
		io.WriteString(w, <-ans)
	})
	go http.ListenAndServe("127.0.0.1:47999", m)
}
