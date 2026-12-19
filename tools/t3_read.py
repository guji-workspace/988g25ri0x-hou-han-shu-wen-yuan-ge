#!/usr/bin/env python3
"""T3：读回各册轮检单的一行结论（gate、放行字变、待审升降、变了的列、人裁警告）。用法: t3_read.py [册…]"""
import re, subprocess, sys
WS = "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge"
want = set(sys.argv[1:])
last = {}
for l in open(f"{WS}/经验/批量单号.tsv", encoding="utf-8"):
    r = l.rstrip("\n").split("\t")
    if len(r) >= 3 and r[1] == "roundcheck-" + __import__("os").environ.get("KIND","T3"): last[r[0]] = r[2]
for v, j in sorted(last.items()):
    if want and v not in want: continue
    p = subprocess.run(["/home/user/gj.sh", "job", "show", j], capture_output=True, text=True); out = p.stdout
    head = next((l for l in out.splitlines() if re.match(r"^\S\s+#\d+ ", l)), "")
    st = re.search(r"#\d+ (\w+)", head)
    st = st.group(1) if st else "?"
    if st != "succeeded": print(v, j, st); continue
    line = next((l.split("收轮检查 ", 1)[1] for l in out.splitlines() if "收轮检查 " + v in l and "对 " in l and "premain" in l), "")
    chg = re.search(r"\*\*变了的列\*\*：([^\n]+)", out)
    warn = "缺人裁事件目录" in out
    g = re.search(r"逐格\*\*：([^\n]+)", out)
    short = re.sub(r".*?(不能标 main|可标 main)", r"\1", line, count=1)
    short = re.sub(r"｜库自检.*", "", short)
    print(v, j, st, "【人裁警告】" if warn else "", "|变：", chg.group(1)[:60] if chg else "", "|格：", g.group(1)[:60] if g else "", "|", short[:260])
