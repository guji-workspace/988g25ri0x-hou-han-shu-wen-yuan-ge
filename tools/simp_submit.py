#!/usr/bin/env python3
"""简体字闸（cv v0.11.29 强简体清单）局部重算：对 main 包里放行字在 simplified_strong 的格所在页，glyph_match→char_decide 页级重放。
输入 /home/user/ap_out/simp_cells.json（由扫描生成：{册:{页:[格…]}}）；用法: simp_submit.py [册…] [--dry]"""
import json, re, subprocess, sys, time
WS = "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge"
dry = "--dry" in sys.argv
want = [a for a in sys.argv[1:] if not a.startswith("--")]
d = json.load(open("/home/user/ap_out/simp_cells.json", encoding="utf-8"))
for v, pg in sorted(d.items()):
    if want and v not in want: continue
    pages = ",".join(str(p) for p in sorted(int(x) for x in pg))
    cmd = ["/home/user/gj.sh", "job", "submit", "--kind", "rerun", "--book", v, "--book-id", "988g25ri0x", "--ws-repo", "guji-workspace/988g25ri0x-hou-han-shu-wen-yuan-ge",
           "--cv", "v0.11.29", "--manager-min", "0.8.24", "--from", "glyph_match", "--to", "char_decide", "--pages", pages, "--no-base-check", "--no-merge-pages",
           "--why", f"后汉书简体字闸局部重算 {v}（cv0.11.29 强简体清单，{sum(len(x) for x in pg.values())} 格 {len(pg)} 页）", "--note", "WYG后汉书线 简体字闸"]
    if dry: print(" ".join(cmd[-8:])); continue
    o = subprocess.run(cmd, capture_output=True, text=True); out = o.stdout + o.stderr
    m = re.search(r"已排队 #(\d+)", out)
    print(v, pages, "→", m.group(0) if m else out[-200:])
    if m: open(f"{WS}/经验/批量单号.tsv", "a", encoding="utf-8").write(f"{v}\trerun-simp\t{m.group(1)}\t{time.strftime('%FT%TZ', time.gmtime())}\n")
