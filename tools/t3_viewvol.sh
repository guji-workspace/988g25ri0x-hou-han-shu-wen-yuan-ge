#!/bin/bash
# 用法: t3_viewvol.sh <册> <新包标签>  取新包到 /tmp/pVVnew，按钉过的列出叠框图到 /tmp/t3v/
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
V=$1; L=$2
declare -A PIN=( [04]="1:6 195:1 83:2 120:2" [05]="1:1" [08]="119:4" [09]="10:2 37:5" [11]="144:6 187:8" [15]="84:1" [18]="146:5 146:8" [21]="58:6" [22]="237:1" [23]="135:3" [24]="11:7" [25]="33:2 163:1" [29]="35:8" [30]="39:1" )
[ -d /tmp/p${V}new/$V ] || /home/user/gj.sh products pack fetch $V -w . --label $L --to /tmp/p${V}new >/dev/null 2>&1
[ -d data_full/$V ] || /home/user/gj.sh source pull $V -w . >/dev/null 2>&1
SPECS=""
for pc in ${PIN[$V]}; do
  pos=$(awk -F"\t" -v p=${pc%%:*} -v c=${pc##*:} '$2==p && $3==c {print $4; exit}' /home/user/ai-team/全书整理/二十四史/T3工具-夹注大字交界-后汉书线-2026-12-19/后汉书候选/$V.tsv)
  SPECS="$SPECS $pc:$pos"
done
python3 tools/t3_view.py $V /tmp/p${V}new/$V $(for s in $SPECS; do p=${s%%:*}; r=${s#*:}; echo "$p:$r"; done)
