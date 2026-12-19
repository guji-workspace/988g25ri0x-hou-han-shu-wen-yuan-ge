#!/bin/bash
# cut-gate 全分数段（min 0.3）扫描（三国志线判据，后汉书线 12-19）（cv scripts/cellq_scan.py，CPU torch）。用法: cq_scan_vol.sh <册…>  输出 /home/user/cq_low/<册>.tsv
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
RT=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)
export PATH=$RT/bin:$PATH GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
mkdir -p /home/user/cq_low /tmp/cqprod
for V in "$@"; do
  [ -s /home/user/cq_low/$V.tsv ] && continue
  rm -rf /tmp/cqprod/$V
  guji products pack fetch $V -w . --to /tmp/cqprod >/dev/null 2>&1
  guji source pull $V -w . >/dev/null 2>&1
  python /home/user/open-guji-cv/scripts/cellq_scan.py -w . --book $V --products /tmp/cqprod --net cellq_v1 --min 0.3 --out /home/user/cq_low/$V.tsv > /home/user/cq_low/$V.log 2>&1 || echo "扫描失败 $V" >> /home/user/cq_low/fail.log
  rm -rf /tmp/cqprod/$V
done
echo DONE "$@" >> /home/user/cq_low/summary.log
