#!/usr/bin/env python3
"""扫某册 main 包 char_decide：放行格里有没有「强简体字」（simplified_strong.txt）。用法: scan_simplified.py <册> [products 根]"""
import json, sys, glob, os
vol = sys.argv[1]
root = sys.argv[2] if len(sys.argv) > 2 else "products"
strong = set()
for l in open("/home/user/open-guji-cv/config/dicts/simplified_strong.txt", encoding="utf-8"):
    l = l.split("#")[0].strip()
    strong |= set(l.replace(",", " ").split()) if l else set()
strong = {c for c in strong if len(c) == 1}
n_adm = hit = 0
hits = []
for f in sorted(glob.glob(f"{root}/{vol}/char_decide/p*.json")):
    d = json.load(open(f))["char_decide"]
    for col in d["columns"]:
        for c in col["chars"]:
            if c.get("admit"):
                n_adm += 1
                if c["char"] in strong:
                    hit += 1; hits.append((c["id"], c["char"], c.get("channel")))
print(vol, "放行", n_adm, "强简体放行", hit, hits[:10])
