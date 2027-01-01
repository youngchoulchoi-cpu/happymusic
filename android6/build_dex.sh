#!/bin/bash
# 자바 → classes5.dex. HmFcm/Push 는 out 에 있는 것을 그대로 씀
set -e; cd /home/claude/fcm; CP=$(ls jars/*.jar | grep -v zz-hm | tr '\n' ':')android.jar
rm -rf out2s; mkdir out2s; javac -source 8 -target 8 -nowarn -cp "$CP" -d out2s stub/com/turntable/player/*.java src/com/turntable/player/{Move,MoveActivity,Sec,TalkApp,MiniPlay,DocPrint,AdBlock,Guard,GuardAdmin,Edge,EdgeKb,EdgeMv}.java 2>&1 | grep -A3 "error" || true
cp out2s/com/turntable/player/{Move,Sec,TalkApp,MiniPlay,DocPrint,AdBlock,Guard,Edge}*.class out/com/turntable/player/; rm -f jars/zz-hm.jar; (cd out && zip -qr ../jars/zz-hm.jar com)
java -cp ref/r8.jar com.android.tools.r8.D8 --release --min-api 26 --lib android.jar --output dex jars/*.jar 2>&1 | grep -i "error" || true
cp dex/classes.dex /home/claude/hmkb/classes5.dex; ls out/com/turntable/player
