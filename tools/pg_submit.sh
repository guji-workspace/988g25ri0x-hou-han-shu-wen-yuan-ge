#!/bin/bash
# 用法: jz_submit.sh <册> <页,页…>   T3 钉子后页级重放（from row_segment）
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
RT=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)
export PATH=$RT/bin:$PATH GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
V=$1; PG=$2
OUT=$(guji job submit --kind rerun --book $V --book-id 988g25ri0x --ws-repo guji-workspace/988g25ri0x-hou-han-shu-wen-yuan-ge --cv v0.11.29 --manager-min 0.8.24 --from ${FROM:-row_segment} --pages $PG --no-base-check --why "后汉书 ${KIND:-T3} 页级重放 $V" --note "WYG后汉书线 ${KIND:-T3}" 2>&1)
J=$(echo "$OUT" | grep -o "已排队 #[0-9]*" | grep -o "[0-9]*")
echo "$V $PG job=$J"
[ -n "$J" ] && printf "$V\trerun-${KIND:-T3}\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv || echo "$OUT" | tail -n 3
