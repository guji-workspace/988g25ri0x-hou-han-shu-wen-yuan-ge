#!/bin/bash
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
for pair in "$@"; do
  V=${pair%%:*}; J=${pair##*:}
  echo "=== $V $J $(date -u +%T)"
  L=$(awk -F"\t" -v v=$V -v j=$J '$1==v && $2=="roundcheck-simp" && $5==j {l=$6} END{print l}' 经验/批量单号.tsv); [ -n "$L" ] || { echo 无标签 $V; continue; }
  tools/land_one.sh $V $L "简体字闸局部重算(cv0.11.29强简体清单)：轮检 gate 过、人裁不变、仅强简体格退审/换繁体" 
  printf "$V\tlanded-simp\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv
done
echo ALLDONE
