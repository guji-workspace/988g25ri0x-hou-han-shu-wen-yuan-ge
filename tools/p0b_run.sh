#!/bin/bash
# P0-B 回归：对一册目标页跑 row_segment（end_ink_absorb），再对比手钉。用法: p0b_run.sh <册> <页,页,..>
set -u
v=$1; pages=$2
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export GUJI_MANAGER_VERSION=0.8.29 GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0 GUJI_DATA_HOME=/tmp/gd
export GUJI_WORKSPACE=/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
cd $GUJI_WORKSPACE
G=/root/.guji/runtimes/manager-0.8.29-cee10af0548b/bin/guji
[ -d products/$v/row_segment ] || $G products pack fetch $v -w . >/tmp/tp/fetch_$v.log 2>&1
$G source pull $v -w . >/tmp/tp/src_$v.log 2>&1
$G step row_segment $v --pages $pages --force --no-prep --allow-cv-mismatch --why "P0-B 回归 e85be10b end_ink_absorb" --allow-missing-deps --override '{"params":{"row_segment":{"end_ink_absorb":true}}}' -w . >/tmp/tp/step_$v.log 2>&1 || { echo "$v step 失败"; tail -3 /tmp/tp/step_$v.log; }
python3 /home/user/tp/p0b_cmp.py $v
