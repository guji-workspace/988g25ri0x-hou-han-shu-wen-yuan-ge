#!/usr/bin/env python3
"""少见字备料第一步：刷新线上待审（/api/pending，间隔≥8秒）→ reports/少见字备料/pending/NN.json；再聚类。
用法: rare_fetch.py fetch [册…] | cluster"""
import json, os, sys, time, urllib.request, collections
WS = os.environ.get("GUJI_WORKSPACE", "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge")
D = f"{WS}/reports/少见字备料"
os.makedirs(f"{D}/pending", exist_ok=True)
def fetch(vols):
    for v in vols:
        for t in range(3):
            try:
                with urllib.request.urlopen(f"https://www.openguji.com/api/pending?book=988g25ri0x&vol={v}", timeout=60) as r:
                    d = json.load(r)
                json.dump(d, open(f"{D}/pending/{v}.json", "w"), ensure_ascii=False)
                print(v, len(d["cells"]), flush=True); break
            except Exception as e:
                print(v, "重试", e, flush=True); time.sleep(10)
        time.sleep(8.5)
def cluster():
    rows = []
    for f in sorted(os.listdir(f"{D}/pending")):
        v = f[:2]
        for c in json.load(open(f"{D}/pending/{f}"))["cells"]:
            rows.append((v, c["cell"], c.get("pending_reason"), (c.get("ref") or {}).get("c"), c.get("pending_reason_detail"), (c.get("lib_top") or [{}])[0].get("c") if c.get("lib_top") else None))
    print("总待审", len(rows))
    print(collections.Counter(r[2] for r in rows).most_common())
    rare = [r for r in rows if r[2] in ("lib_missing", "lib_unrecognized")]
    by = collections.defaultdict(list)
    for r in rare: by[r[3]].append(r)
    with open(f"{D}/rare_cells.tsv", "w", encoding="utf-8") as o:
        o.write("册\t格\t原因\t整理本字\t明细\t库首位\n")
        for r in rare: o.write("\t".join(str(x) for x in r) + "\n")
    with open(f"{D}/rare_by_char.tsv", "w", encoding="utf-8") as o:
        o.write("整理本字\t格数\t册数\t格\n")
        for ch, rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
            o.write(f"{ch}\t{len(rs)}\t{len({r[0] for r in rs})}\t{' '.join(r[0]+':'+r[1] for r in rs[:8])}\n")
    print("少见字格", len(rare), "字头", len(by))
if sys.argv[1] == "fetch": fetch(sys.argv[2:] or [f"{i:02d}" for i in range(1, 33)])
else: cluster()
