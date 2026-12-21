#!/usr/bin/env python3
"""P1 预备：列手钉（manual-cells）按册、按类统计，并给出「算法大概率覆盖不到」候选。
用法: p1_pins.py [--tsv]   读中心库本地副本 feedback/verdicts/char-segmentation/manual-cells/items.jsonl
类：确认(看图确认切分对)／T3(夹注大字交界)／首尾截字(列首尾框外墨)／并格拆开补格(并格、补首格、印章手给格线)／其它
"""
import json, sys, collections, re
P = "/root/.guji-data/main/988g25ri0x/feedback/verdicts/char-segmentation/manual-cells/items.jsonl"
def cls(w, cells):
    if "框外连续墨" in w or re.search(r"列[首尾]格被截字", w): return "首尾截字"
    if w.startswith("T3") or "夹注与大字交界" in w: return "T3"
    if re.search(r"并格|拆开|补首格|补格|手给格线|印章遮挡", w): return "并格拆开补格"
    if "确认" in w or "切分对" in w or "切分正确" in w: return "确认"
    if "col_check" in w or "坏列" in w: return "col_check坏列"
    return "其它"
rows = [json.loads(l) for l in open(P, encoding="utf-8") if l.strip()]
out = []
for r in rows:
    if r.get("status") != "active": continue
    w = (r.get("history") or [{}])[0].get("why", "")
    a = r["anchor"]; cells = (r.get("expected") or {}).get("cells", [])
    nb = sum(1 for c in cells if c.get("kind") == "blank")
    out.append((a["book"], a["page"], a["col"], cls(w, cells), len(cells), nb, w[:60]))
if "--tsv" in sys.argv:
    for o in sorted(out): print("\t".join(map(str, o)))
else:
    byv = collections.defaultdict(collections.Counter)
    for o in out: byv[o[0]][o[3]] += 1; byv[o[0]]["合计"] += 1
    for v in sorted(byv): print(v, dict(byv[v]))
    print("总计", len(out), dict(collections.Counter(o[3] for o in out)))
