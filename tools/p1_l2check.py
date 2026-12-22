#!/usr/bin/env python3
"""P1 落册前自检：新包 char_decide 的文意 L2 是否真在跑。用法: p1_l2check.py <包根/册目录>
硬闸（12-22）：l2_unavailable=0 且 l2_ran>0。口径同 cv eval/decide_bench/d4_evidence.l2_unavailable_from_products。"""
import json, glob, sys
root = sys.argv[1]; cells = bad = ran = 0
for f in glob.glob(root + "/char_decide/p*.json"):
    for col in json.load(open(f))["char_decide"]["columns"]:
        for c in col["chars"]:
            cells += 1
            tr = ((c.get("evidence") or {}).get("group") or {}).get("solvers") or []
            if any(t.get("l2_unavailable") or t.get("why") == "abstain:no_encoder" for t in tr): bad += 1
            elif any("ctx_l2" in str(t.get("via") or "") for t in tr): ran += 1
ok = bad == 0 and ran > 0
print(f"{root}: 格 {cells} l2_unavailable {bad} l2_ran {ran} → {'通过' if ok else '不通过（不落册，到好环境重跑 char_decide）'}")
sys.exit(0 if ok else 1)
