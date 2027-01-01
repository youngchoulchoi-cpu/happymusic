package main

// 광고 차단: 광고 회사 주소를 못 찾게 해서 막는다.
// 해피뮤직 창(WebView2)과 크롬 계열 앱 창 모두 같은 규칙으로 켠다. 켜고 끈 것은 다음에 열 때 적용

import (
	"os"
	"path/filepath"
	"strings"
)

// 각 주소와 그 아래 주소를 모두 막음
const adHosts = `doubleclick.net googlesyndication.com googleadservices.com 2mdn.net admob.com adservice.google.com adservice.google.co.kr amazon-adsystem.com msads.net
criteo.com criteo.net taboola.com outbrain.com zemanta.com revcontent.com mgid.com marketgid.com adskeeper.co.uk adskeeper.com lentainform.com
dable.io adop.cc mobon.net mediacategory.com realclick.co.kr veta.naver.com ad.daum.net adpopcorn.com tenping.kr cauly.co.kr acrosspf.com interworksmedia.co.kr ad4989.co.kr
adnxs.com adsrvr.org rubiconproject.com pubmatic.com openx.net smartadserver.com casalemedia.com contextweb.com lijit.com sonobi.com gumgum.com yieldmo.com 3lift.com
sharethrough.com teads.tv springserve.com spotxchange.com tremorhub.com tubemogul.com adap.tv fwmrm.net aniview.com connatix.com unrulymedia.com vertamedia.com videohub.tv
media.net advertising.com adtechus.com adtech.de atwola.com serving-sys.com flashtalking.com innovid.com adform.net adroll.com dotomi.com bidswitch.net bidr.io simpli.fi
turn.com mathtag.com rfihub.com w55c.net deepintent.com stackadapt.com kargo.com emxdgt.com justpremium.com undertone.com tribalfusion.com buysellads.com adzerk.net adswizz.com
adblade.com adpushup.com ayads.co smartclip.net innity.com i-mobile.co.jp microad.jp socdm.com fout.jp nend.net adingo.jp amoad.com ad-stir.com genieesspv.jp i2i.jp appier.net aralego.com
inmobi.com applovin.com chartboost.com vungle.com supersonicads.com adcolony.com mopub.com startappservice.com tapjoy.com smaato.net fqtag.com
moatads.com moatpixel.com adsafeprotected.com doubleverify.com imrworldwide.com
popads.net popunder.ru popcash.net propellerads.com propeller-tracking.com adsterra.com hilltopads.net clickadu.com onclickads.net zeroredirect1.com zeroredirect2.com
exoclick.com exosrv.com juicyads.com trafficjunky.net trafficfactory.biz ero-advertising.com adultadworld.com livejasmin.com adultfriendfinder.com
coin-hive.com crypto-loot.com bidgear.com speakol.com adsparc.com adsparc.net adblade.com zedo.com intellitxt.com skimresources.com`

func adOn() bool { v, ok := readPref("adblock"); return !ok || v != "0" }

func setAdOn(on bool) {
	v := "0"
	if on {
		v = "1"
	}
	os.WriteFile(prefPath("adblock"), []byte(v), 0o600)
}

// 크롬 엔진에 주는 옵션. 꺼져 있으면 빈 값
func adArg() string {
	if !adOn() {
		return ""
	}
	seen := map[string]bool{}
	var r []string
	for _, h := range strings.Fields(adHosts) {
		if !seen[h] {
			seen[h] = true
			r = append(r, "MAP "+h+" ~NOTFOUND", "MAP *."+h+" ~NOTFOUND")
		}
	}
	return "--host-resolver-rules=" + strings.Join(r, ",")
}

func prefPath(n string) string { return filepath.Join(appDataDir(), n) }

func readPref(n string) (string, bool) {
	b, err := os.ReadFile(prefPath(n))
	return strings.TrimSpace(string(b)), err == nil
}
