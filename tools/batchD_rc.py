#!/usr/bin/env python3
"""批D：扫 经验/批量单号.tsv 里的 rerun-batchD/rerun-pageD 单，成功且还没交轮检的册，取「结果 pack」交 roundcheck（--rc-body）。
用法: batchD_rc.py [--dry]；输出每册状态；轮检单号追加到 批量单号.tsv（kind=roundcheck-batchD）。"""
import re, subprocess, sys, time
WS = "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge"
dry = "--dry" in sys.argv
def gj(*a):
    p = subprocess.run(["/home/user/gj.sh", *a], capture_output=True, text=True); return p.stdout + p.stderr
rows = [l.rstrip("\n").split("\t") for l in open(f"{WS}/经验/批量单号.tsv", encoding="utf-8") if l.strip()]
rerun = {}   # 册 -> 最新 rerun 单号
rc = {}      # 册 -> 已交轮检的 rerun 单号
for r in rows:
    if len(r) < 3: continue
    if r[1] in ("rerun-batchD", "rerun-pageD"): rerun[r[0]] = r[2]
    if r[1] == "roundcheck-batchD" and len(r) >= 5: rc[(r[0], r[4])] = r[2]
for v, j in sorted(rerun.items()):
    if (v, j) in rc: print(v, j, "已交轮检", rc[(v, j)]); continue
    out = gj("job", "show", j)
    head = next((l for l in out.splitlines() if re.match(r"^\S\s+#\d+ ", l)), "")
    if "succeeded" not in head:
        print(v, j, head[:60]); continue
    m = re.findall(r"结果 pack (\S+)", out)
    if not m: print(v, j, "成功但没读到结果 pack"); continue
    label = m[-1]
    if dry: print(v, j, "待提轮检", label); continue
    o = gj("job", "submit", "--kind", "roundcheck", "--book", v, "--book-id", "988g25ri0x", "--cv", "v0.11.29", "--manager-min", "0.8.24",
           "--corpus", "6", "--ws-repo", "guji-workspace/988g25ri0x-hou-han-shu-wen-yuan-ge", "--rc-pack", label, "--rc-body", "--priority", "5",
           "--why", f"后汉书批D页级 {v} 轮检")
    mm = re.search(r"已排队 #(\d+)", o)
    print(v, j, label, "→", mm.group(0) if mm else o[-200:])
    if mm:
        open(f"{WS}/经验/批量单号.tsv", "a", encoding="utf-8").write(f"{v}\troundcheck-batchD\t{mm.group(1)}\t{time.strftime('%FT%TZ', time.gmtime())}\t{j}\t{label}\n")
