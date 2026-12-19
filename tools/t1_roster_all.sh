#!/bin/bash
# T1：32 册各跑一遍 roster_title_dp 检测（affected_pages --items roster），结果 /home/user/ap_roster/<册>.{json,jsonl}
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
for V in "$@"; do
  [ -s /home/user/ap_roster/$V.jsonl ] && continue
  tools/t1_roster_detect.sh $V >> /home/user/ap_roster/summary.log 2>&1
  rm -rf products/$V
done
echo ALLDONE >> /home/user/ap_roster/summary.log
