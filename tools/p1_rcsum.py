#!/usr/bin/env python3
"""P1 轮检结果摘要：python3 p1_rcsum.py <job json（guji job show N --json）>
打印 gate 结论、回退列、diff 逐格数、人裁掉格、premain、缺人裁事件目录警告。"""
import json, re, sys
d = json.load(open(sys.argv[1]))
R = {x["name"]: x["data"] for x in d["results"]}
print(d.get("spec", {}).get("kind"), d.get("status"))
g = R.get("seg_gate", {})
print("gate blocked=%s regress=%s bad_pages=%s" % (g.get("blocked"), g.get("n_regress"), g.get("n_bad_pages")))
t = g.get("text", "")
m = re.search(r"## 回退.*?\n\n(.*?)\n\n##", t, re.S)
print("回退:", (m.group(1) if m else "").strip()[:600])
print("premain:", json.dumps({k: R.get("seg_premain", {}).get(k) for k in ("hits", "cols", "pass")}))
t = R.get("diff", {}) if "diff" in R else next((v for k, v in R.items() if k.startswith("vs ")), {})
txt = t.get("text", "")
m = re.search(r"\*\*逐格\*\*：(.*)", txt); print("逐格:", m.group(1) if m else "")
print("人裁掉格:", (R.get("human_lost", {}).get("text") or "")[:400])
ev = json.dumps(d.get("events", ""), ensure_ascii=False)
print("缺人裁事件目录警告:", "缺人裁事件目录" in ev or "缺人裁事件目录" in json.dumps(d, ensure_ascii=False))
