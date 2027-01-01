#!/bin/sh
# 해피뮤직 설치: 관리자 암호 없이 내 계정에만 깔린다.  지우기: ./install.sh --remove
set -e
D="${XDG_DATA_HOME:-$HOME/.local/share}"; B="$D/happymusic/bin"; H="$(cd "$(dirname "$0")" && pwd)"
if [ "$1" = "--remove" ]; then
  rm -f "$B/happymusic" "$D/applications/happymusic.desktop" "$D/icons/hicolor/512x512/apps/happymusic.png" "$HOME/.local/bin/happymusic"
  echo "해피뮤직을 지웠어요. 좋아요와 플레이리스트는 $D/happymusic 에 남아 있어요."; exit 0
fi
if ldd "$H/happymusic" 2>/dev/null | grep -q "not found"; then
  echo "먼저 아래 프로그램이 필요해요. 쓰는 리눅스에 맞는 줄을 실행한 뒤 다시 해 주세요."
  echo "  페도라:        sudo dnf install webkit2gtk4.1 gstreamer1-plugins-good gstreamer1-plugin-libav"
  echo "  아치·만자로:   sudo pacman -S webkit2gtk-4.1 gst-plugins-good gst-libav"
  echo "  오픈수세:      sudo zypper install libwebkit2gtk-4_1-0 gstreamer-plugins-good gstreamer-plugins-libav"
  echo "  우분투·데비안: sudo apt install libwebkit2gtk-4.1-0 gstreamer1.0-plugins-good gstreamer1.0-libav"
  exit 1
fi
mkdir -p "$B" "$D/applications" "$D/icons/hicolor/512x512/apps" "$HOME/.local/bin"
cp "$H/happymusic" "$B/happymusic.new"; chmod 755 "$B/happymusic.new"; mv -f "$B/happymusic.new" "$B/happymusic"
cp "$H/happymusic.png" "$D/icons/hicolor/512x512/apps/happymusic.png"
sed "s|^Exec=happymusic|Exec=\"$B/happymusic\"|" "$H/happymusic.desktop" > "$D/applications/happymusic.desktop"
ln -sf "$B/happymusic" "$HOME/.local/bin/happymusic"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$D/applications" 2>/dev/null || true
echo "다 됐어요! 앱 목록에서 해피뮤직을 열어 주세요."
