#!/bin/bash
# 리눅스판 만들기: linux/build.sh <결과 폴더>
# 필요: go, libwebkit2gtk-4.1-dev, dpkg-deb, imagemagick. 화면 파일은 web/index.html
set -e
O="$(realpath "$1")"; cd "$(dirname "$0")/.."; V=$(grep -o 'AppVersion = "[^"]*"' ver_gtk.go | cut -d'"' -f2); T=$(mktemp -d)
CGO_ENABLED=1 go build -tags gtk -trimpath -ldflags "-s -w" -o "$O/happymusic-$V-x86_64" .
R=$T/deb; mkdir -p $R/DEBIAN $R/usr/bin $R/usr/lib/happymusic $R/usr/share/applications $R/usr/share/doc/happymusic
install -m755 "$O/happymusic-$V-x86_64" $R/usr/lib/happymusic/happymusic; ln -s ../lib/happymusic/happymusic $R/usr/bin/happymusic
install -m644 linux/happymusic.desktop $R/usr/share/applications/
for s in 48 128 256 512; do mkdir -p $R/usr/share/icons/hicolor/${s}x$s/apps; convert web/icon.png -resize ${s}x$s $R/usr/share/icons/hicolor/${s}x$s/apps/happymusic.png; done
echo "HappyMusic https://github.com/youngchoulchoi-cpu/happymusic" > $R/usr/share/doc/happymusic/copyright
cat > $R/DEBIAN/control <<C
Package: happymusic
Version: $V
Architecture: amd64
Maintainer: HappyMusic <dev.happymusic.app@outlook.kr>
Installed-Size: $(du -sk $R/usr | cut -f1)
Depends: libc6 (>= 2.34), libgtk-3-0t64 | libgtk-3-0, libwebkit2gtk-4.1-0 (>= 2.40), gstreamer1.0-plugins-base, gstreamer1.0-plugins-good, xdg-utils
Recommends: gstreamer1.0-libav, fonts-noto-cjk, fonts-noto-color-emoji
Suggests: clamav, gstreamer1.0-plugins-bad
Section: sound
Priority: optional
Homepage: https://github.com/youngchoulchoi-cpu/happymusic
Description: 해피뮤직 - 음악 플레이어, 해피톡, 게임
 휴대폰 앱과 같은 화면을 쓰는 해피뮤직 리눅스판.
C
chmod -R go-w $R; fakeroot dpkg-deb -Zxz --build $R "$O/happymusic_${V}_amd64.deb" >/dev/null; cp "$O/happymusic_${V}_amd64.deb" "$O/happymusic_amd64.deb"
P=$T/HappyMusic; mkdir $P; cp "$O/happymusic-$V-x86_64" $P/happymusic; cp linux/install.sh linux/happymusic.desktop $P/; convert web/icon.png -resize 512x512 $P/happymusic.png; chmod 755 $P/happymusic $P/install.sh
tar -C $T --owner=0 --group=0 -czf "$O/HappyMusic-Linux-x86_64.tar.gz" HappyMusic; rm -rf $T; ls -la "$O"
