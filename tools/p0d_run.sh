#!/bin/bash
# P0-D 验证：对一册卷首叶页，基线(关)与 cover_tpl_dp(开) 各跑一遍 row_segment，输出变化列与 [cover_tpl] 行
v=$1; pages=$2
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export GUJI_MANAGER_VERSION=0.8.29 GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0 GUJI_DATA_HOME=/tmp/gd
export GUJI_WORKSPACE=/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
cd $GUJI_WORKSPACE
G=/root/.guji/runtimes/manager-0.8.29-cee10af0548b/bin/guji
[ -d products/$v/row_segment ] || $G products pack fetch $v -w . >/tmp/tp/fetch_$v.log 2>&1
$G source pull $v -w . >/tmp/tp/src_$v.log 2>&1
run(){ $G step row_segment $v --pages $pages --force --no-prep --allow-cv-mismatch --why "P0-D cover_tpl_dp 验证 f590f8fd" --allow-missing-deps --override "$1" -w . ; }
run '{}' >/tmp/tp/d0_$v.log 2>&1
mkdir -p /tmp/tp/d0/$v; cp products/$v/row_segment/p*.json /tmp/tp/d0/$v/ 2>/dev/null
COVER_TPL_DEBUG=1 run '{"params":{"row_segment":{"cover_tpl_dp":true}}}' >/tmp/tp/d1_$v.log 2>&1 || { echo "$v 开关跑失败"; tail -3 /tmp/tp/d1_$v.log; }
grep -h "cover_tpl" /tmp/tp/d1_$v.log | head -40 > /tmp/tp/dbg_$v.txt
python3 /home/user/tp/p0d_cmp.py $v "$pages"
