#!/bin/bash
# 落册一册（--no-publish）：promote --main → 取包 → source pull → uid advance → anchor-fill → db sync → land
# 用法: tools/land_one.sh <册> <包标签> "<why>"   前提：轮检三项闸已读回过线；本机已 db pull（完整）
V=$1; L=$2; WHY=$3
cd /home/user/988g25ri0x-hou-han-shu-wen-yuan-ge || exit 1
export GUJI_ALLOW_NO_EVENTS=1
G=/home/user/gj.sh
P=$($G products pack promote $V -w . --label $L --main --why "$WHY" --note "WYG后汉书线" 2>&1)
echo "$P" | head -3 | cut -c1-200
echo "$P" | grep -q "已标 main" || { echo "promote 失败，中止 $V"; exit 2; }
rm -rf products/$V
$G products pack fetch $V -w . 2>&1 | tail -1 | cut -c1-160
$G source pull $V -w . 2>&1 | tail -1 | cut -c1-120
$G uid advance $V -w . 2>&1 | tail -1 | cut -c1-200
$G uid anchor-fill $V --ai --write -w . 2>&1 | tail -1 | cut -c1-200
$G db sync -w . --no-glyph --no-admit 2>&1 | grep -E "unpushed|pushed" | head -3
$G db status -w . 2>&1 | grep -E '"unpushed"'
$G land $V -w . --text-id 988g25ri0x --apply --no-publish 2>&1 | tail -3 | cut -c1-260
