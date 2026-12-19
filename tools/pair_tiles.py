#!/usr/bin/env python3
"""异体对决策页备料（后汉书线 12-19）：从 pending-stats cells.tsv 取 variant_pair 头部字对，
每字取最多 N 格（整理本字＝该字）裁字块图（读 products/<册>/row_segment，x=W−x），输出 codepoint 页 items.json。
用法: pair_tiles.py <cells.tsv> <输出目录> [字对数=10] [每字格数=4]"""
import csv, json, re, sys, collections, os
from PIL import Image
WS = os.environ.get("GUJI_WORKSPACE", "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge")
tsv, out = sys.argv[1], sys.argv[2]
npair = int(sys.argv[3]) if len(sys.argv) > 3 else 10
per = int(sys.argv[4]) if len(sys.argv) > 4 else 4
os.makedirs(out + "/tiles", exist_ok=True)
rows = [r for r in csv.DictReader(open(tsv), delimiter="\t") if r["pending_reason"] == "variant_pair"]
by = collections.defaultdict(list)
for r in rows: by[r["detail"]].append(r)
cache = {}
def crop(vol, cid, dest):
    m = re.match(r"(\d+):(\d+):(\d+)([ab]?)", cid); p, ci, sl, sub = int(m[1]), int(m[2]), int(m[3]), m[4]
    v2 = vol[-2:]
    k = (v2, p)
    if k not in cache:
        im = Image.open(f"{WS}/data_full/{v2}/{p}.png").convert("L")
        d = json.load(open(f"{WS}/products/{v2}/row_segment/p{p:04d}.json"))["cells"]
        cache[k] = (im, d)
    im, d = cache[k]; W, H = im.size
    col = next((c for c in d["columns"] if c.get("col") == ci), d["columns"][ci - 1])
    for c in col["cells"]:
        if c["slot"] == sl and (c.get("sub") or "") == sub:
            pts = [(W - x, y) for x, y in c["quad_page"]]
            xs = [a for a, b in pts]; ys = [b for a, b in pts]
            pad = 6
            t = im.crop((int(max(0, min(xs) - pad)), int(max(0, min(ys) - pad)), int(min(W, max(xs) + pad)), int(min(H, max(ys) + pad))))
            sc = 96 / max(t.size); t = t.resize((max(1, int(t.size[0] * sc)), max(1, int(t.size[1] * sc))))
            t.save(dest); return True
    return False
items = []
for pair, rs in sorted(by.items(), key=lambda kv: -len(kv[1]))[:npair]:
    chars = pair.split("/")
    rowsd = {}
    for ch in chars:
        tiles = []
        for r in rs:
            if r["ref"] == ch and len(tiles) < per:
                cid = f"{r['vol'][-2:]}:{r['cell']}"
                dest = f"{out}/tiles/{cid.replace(':','_')}.png"
                try:
                    if crop(r["vol"], r["cell"], dest): tiles.append([cid, dest])
                except Exception as e: print("跳过", cid, e)
        rowsd[ch] = {"adm": 0, "kr": sum(1 for r in rs if r["ref"] == ch), "tiles": tiles}
    items.append({"key": pair, "chars": chars, "pre": None, "hint": f"待审 {len(rs)} 格；每字下面是「整理本写该字」的原书字块", "rows": rowsd})
json.dump(items, open(out + "/items.json", "w"), ensure_ascii=False, indent=1)
print(len(items), "组", [ (i["key"], {c: len(v["tiles"]) for c, v in i["rows"].items()}) for i in items])
