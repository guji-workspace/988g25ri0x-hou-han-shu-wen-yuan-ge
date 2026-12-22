#!/bin/bash
# P1 统一整册重放（12-21）：一册一条命令。
# 用法: tools/p1_submit.sh <册号两位> [--dry]
#  1) 册 yaml cv_version 改 0.12.3（12-21 21:25Z 规划线口径：新交单用 0.12.3，已跑 0.12.1 的包照落；08/20/31 试点用 0.12.1）（与整册重放同时改，不单改）并 db sync（组钉 @25 已在书层 book_defaults.yaml）
#  2) 整册重放：--fresh --pages all（从第一步起、不用旧包铺底：main 包是 cv0.11.29，铺底会被拒）
#  3) 单号记入 经验/批量单号.tsv（kind=rerun-P1）；之后用 KIND=P1 CV=v0.12.1 tools/t3_rc.py <册> 交轮检
set -e
V=$1; DRY=$2
[ -n "$V" ] || { echo "用法: $0 <册号> [--dry]"; exit 2; }
WS=/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge
cd $WS
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
GJ=${GJ:-/tmp/shim/guji}
[ -x $GJ ] || { mkdir -p /tmp/shim; printf '#!/bin/bash\nexport GUJI_MANAGER_VERSION=0.8.29 PYTHONPATH=/home/user/guji-manager\nexec /root/.guji/runtimes/manager-0.8.29-cee10af0548b/bin/guji "$@"\n' > /tmp/shim/guji; chmod +x /tmp/shim/guji; }
export GUJI_WORKSPACE=$WS GUJI_ACTOR=WYG-后汉书 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
Y=/root/.guji-data/main/988g25ri0x/books/$V.yaml
[ -f $Y ] || { echo "没有 $Y"; exit 2; }
# period_prior 对后汉书不开（12-21 20 册试点：先验收窄自相关窗口，考證页周期估错）；p1_juanshou.py 仅在书层开 period_prior 时用：SKIP_JUANSHOU=0
if [ -z "$DRY" ] && [ "${SKIP_JUANSHOU:-1}" = "0" ]; then
  rm -rf $WS/products/$V; $GJ products pack fetch $V -w . >/dev/null 2>&1
  python3 $WS/tools/p1_juanshou.py $V --write; rm -rf $WS/products/$V
fi
CVV=${CVV:-0.12.3}; CVT=v$CVV
[ -n "$DRY" ] || { grep -q "^cv_version: $CVV\$" $Y || sed -i "s/^cv_version: .*/cv_version: $CVV/" $Y
  $GJ db sync -w . 2>&1 | tail -3
  UP=$($GJ db status -w . 2>&1 | python3 -c "import sys,re,json;t=sys.stdin.read();m=re.search(r'\"unpushed\": \\[(.*?)\\]',t,re.S);print(m.group(1).strip() if m else 'unknown')")
  [ -z "$UP" ] || { echo "❌ db sync 后仍有未推：$UP；中止，不交单"; exit 3; }; }
OUT=$($GJ job submit --kind rerun --book $V --book-id 988g25ri0x --ws-repo guji-workspace/988g25ri0x-hou-han-shu-wen-yuan-ge --cv $CVT --manager-min ${MGRMIN:-0.8.64} \
  --fresh --pages all --corpus 6 --no-base-check --priority ${PRIO:-3} --why "后汉书 P1 整册重放 $V（wenyuange@25＋cv $CVT）" --note "WYG后汉书线 P1" ${DRY:+--dry-run} 2>&1)
if [ -n "$DRY" ]; then echo "$OUT" | tail -5; exit 0; fi
J=$(echo "$OUT" | grep -o "已排队 #[0-9]*" | grep -o "[0-9]*")
echo "$V P1 job=$J"
[ -n "$J" ] && printf "$V\trerun-P1\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv || echo "$OUT" | tail -n 5
