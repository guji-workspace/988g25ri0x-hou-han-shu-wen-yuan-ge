#!/usr/bin/env python3
"""批D 页级单：把某册检测器输出（/home/user/ap_out/<册>.jsonl）并入中心库 corpus/page_switches.jsonl、
册 yaml 写 page_switches: page_switches.jsonl，推库，再提页级重放单（cv v0.11.29，--from row_segment 或 cell_shrink）。
用法: batchD_submit.py <册> [--dry]
注：中心库数据目录 /root/.guji-data/main/988g25ri0x；调用前设好令牌（gj.sh 同款）。
"""
import json, os, re, subprocess, sys
vol = sys.argv[1]; dry = "--dry" in sys.argv
WS = "/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge"
D = "/root/.guji-data/main/988g25ri0x"
GJ = ["/home/user/gj.sh"]
rows = [json.loads(l) for l in open(f"/home/user/ap_out/{vol}.jsonl", encoding="utf-8") if l.strip()]
rows = [r for r in rows if r["step"] in ("cell_shrink", "row_segment", "cut_gate")]
if not rows:
    print(vol, "无命中，不提单"); sys.exit(0)
def run(*a):
    p = subprocess.run(GJ + list(a), capture_output=True, text=True); return p.returncode, (p.stdout + p.stderr)
if not dry:
    run("db", "pull", "--force", "--only", "corpus/page_switches.jsonl", f"books/{vol}.yaml", "-w", ".")
pf = f"{D}/corpus/page_switches.jsonl"
have = set(l.strip() for l in open(pf, encoding="utf-8")) if os.path.exists(pf) else set()
new = [json.dumps(r, ensure_ascii=False) for r in rows if json.dumps(r, ensure_ascii=False) not in have]
if not dry and new:
    open(pf, "a", encoding="utf-8").write("\n".join(new) + "\n")
yp = f"{D}/books/{vol}.yaml"; s = open(yp, encoding="utf-8").read()
if "page_switches:" not in s and not dry:
    s = re.sub(r"^(corpus: .*\n)", r"\1page_switches: page_switches.jsonl\n", s, count=1, flags=re.M)
    assert "page_switches:" in s, "yaml 没改成"
    open(yp, "w", encoding="utf-8").write(s)
if not dry:
    rc, out = run("db", "sync", "--only", "corpus/page_switches.jsonl", f"books/{vol}.yaml", "-w", "."); print(out[-300:])
pages = []
for r in rows:
    pages += [str(p) for p in r["pages"]]
frm = "row_segment" if any(r["step"] == "row_segment" for r in rows) else "cell_shrink"
pg = ",".join(pages)
cnt = {f'{r["step"]}.{list(r["set"])[0]}': len(pages) for r in rows}
why = f"后汉书批D页级重放 {vol}：" + "、".join(f'{r["set"] and list(r["set"])[0]}' for r in rows) + "（检测器v2，cv0.11.29）"
cmd = ["job", "submit", "--kind", "rerun", "--book", vol, "--book-id", "988g25ri0x", "--ws-repo", "guji-workspace/988g25ri0x-hou-han-shu-wen-yuan-ge",
       "--cv", "v0.11.29", "--manager-min", "0.8.24", "--from", frm, "--pages", pg, "--no-base-check", "--why", why, "--note", "WYG后汉书线 批D页级"]
if dry: cmd.append("--dry-run")
rc, out = run(*cmd); print(out[-400:])
m = re.search(r"已排队 #(\d+)", out)
if m:
    open(f"{WS}/经验/批量单号.tsv", "a").write(f"{vol}\trerun-batchD\t{m.group(1)}\t{__import__("time").strftime("%FT%TZ", __import__("time").gmtime())}\n")
