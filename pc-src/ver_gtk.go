//go:build gtk

package main

// 리눅스판은 버전을 따로 센다 (update.json 의 linux)
const (
	AppVersion = "1.0"
	osName     = "linux"
	updateName = "update.bin"
	exeMagic   = "\x7fE"
)
