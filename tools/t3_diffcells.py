#!/usr/bin/env python3
"""T3：对比旧包与新包 char_decide 的逐格差异（只列变了的格）。用法: t3_diffcells.py <旧产物根> <新产物根> <页…>"""
import json, sys
a_root, b_root, pages = sys.argv[1], sys.argv[2], sys.argv[3:]
def load(root, p):
    d = json.load(open(f"{root}/char_decide/p{int(p):04d}.json"))["char_decide"]
    return {c["id"]: (c["char"], c["admit"], c.get("provenance")) for col in d["columns"] for c in col["chars"]}
for p in pages:
    a, b = load(a_root, p), load(b_root, p)
    for k in sorted(set(a) | set(b), key=lambda s: [int(x) if x.isdigit() else 0 for x in s.replace(":", " ").split()]):
        if a.get(k) != b.get(k): print(p, k, "旧", a.get(k), "新", b.get(k))
