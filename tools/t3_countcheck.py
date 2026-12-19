#!/usr/bin/env python3
"""T3：钉过的列在新旧包里的格数差应恰好 +1（大字格→夹注 a/b）。用法: t3_countcheck.py <册> <旧产物根> <新产物根> <页:列>…"""
import json, sys
v, a, b = sys.argv[1:4]
for pc in sys.argv[4:]:
    p, c = [int(x) for x in pc.split(":")]
    n = []
    for root in (a, b):
        d = json.load(open(f"{root}/row_segment/p{p:04d}.json"))["cells"]
        col = [x for x in d["columns"] if x["col"] == c][0]
        n.append(len(col["cells"]))
    print(v, pc, "旧", n[0], "新", n[1], "OK" if n[1] - n[0] == 1 else "★异常")
