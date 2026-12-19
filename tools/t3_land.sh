#!/bin/bash
# 用法: t3_land.sh <册>:<轮检单号>…   T3 页级钉子落册（--no-publish）。标签取台账 roundcheck-T3 行第 6 列
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
for pair in "$@"; do
  V=${pair%%:*}; J=${pair##*:}
  echo "=== $V $J $(date -u +%T)"
  L=$(awk -F"\t" -v v=$V -v j=$J '$1==v && $2=="roundcheck-T3" && $3==j {l=$6} END{print l}' 经验/批量单号.tsv); [ -n "$L" ] || { echo 无标签 $V; continue; }
  tools/land_one.sh $V $L "T3 夹注/大字交界钉子页级重放：轮检 gate 过、人裁掉格 0、仅钉过的列变化"
  printf "$V\tlanded-T3\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv
done
echo ALLDONE
