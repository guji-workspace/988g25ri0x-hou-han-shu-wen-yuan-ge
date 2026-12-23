#!/bin/bash
# 用法: cands321.sh <册>   为 /tmp/nocands.json 里该册的格补候选字
V=$1
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export 2>/dev/null)" >/dev/null 2>&1
export GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
CELLS=$(python3 -c "import json;print(' '.join(json.load(open('/tmp/nocands.json'))['$V']))")
PAGES=$(python3 -c "import json;print(','.join(sorted({c.split(':')[0] for c in json.load(open('/tmp/nocands.json'))['$V']},key=int)))")
rm -rf products/$V
/tmp/shim/guji products pack fetch $V -w . 2>&1 | tail -1 | cut -c1-120
/tmp/shim/guji cache warm --book $V --pages $PAGES -w . 2>&1 | tail -2 | cut -c1-160
/tmp/shim/guji pending cands $V $CELLS -w . 2>&1 | tail -3 | cut -c1-200
rm -rf products/$V
