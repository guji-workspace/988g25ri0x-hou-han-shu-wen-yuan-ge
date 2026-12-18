#!/bin/bash
# 批D 检测器单册：取 main 包与原图 → affected_pages.py（patch_line/no_table/seam_band；roster 书层已开不扫）
# 用法: tools/batchD_detect_one.sh <册号两位> ；输出 /home/user/ap_out/<册>.jsonl（含 --why v2）
# 需要：运行环境已 add_repo guji-dev-secret、cv 装进 runtime 环境（见 guji-agent runtime.py）、`guji model fetch` 过
V=$1
WS=${GUJI_WORKSPACE:-/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge}
cd "$WS"
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
P=$(ls -d /root/.guji/runtimes/manager-0.8.2*-*/ | tail -1)bin/python
export GUJI_WORKSPACE=$WS GUJI_PRODUCTS_DIR=$WS/products GUJI_CACHE_DIR=$WS/cache GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_MANAGER_VERSION=0.8.29
G="python3 /home/user/guji-agent/plugins/guji/mcp/runtime.py guji --"
mkdir -p /home/user/ap_out
[ -d products/$V ] || $G products pack fetch $V -w . >/dev/null 2>&1
[ -d data_full/$V ] || $G source pull $V -w . >/dev/null 2>&1
rm -f /home/user/ap_out/$V.jsonl
$P /home/user/open-guji-cv/scripts/affected_pages.py $V --items patch_line,no_table,seam_band --jsonl /home/user/ap_out/$V.jsonl --why v2 --out /home/user/ap_out/$V.json
echo "DONE $V $(date -u +%FT%TZ) $(cat /home/user/ap_out/$V.jsonl | wc -l) 行"
