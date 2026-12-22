#!/usr/bin/env python3
"""P1 落册前文意筛查·出盲判材料：python3 p1_wenyi_prep.py <册> <包根(含<册>/char_decide)> <工作目录> [--all]
1) CV4 scan_wenyi_ref.py（合并版）→ <工作目录>/scan.tsv；2) 取优先格(优先=1)（--all 取全部）的 u（feedback/uid 账）→ cells.json；
3) guji text wenyi-batch prep → blindA.txt/blindB.txt（再开两个子代理各判一路，写 outA.json/outB.json）；4) 之后跑 p1_wenyi_cmp.py。
环境：GUJI_WORKSPACE=<书仓>；book-text 在 /home/user/book-text。"""
import csv, json, os, subprocess, sys
vol, root, wd = sys.argv[1], sys.argv[2], sys.argv[3]
allc = '--all' in sys.argv
os.makedirs(wd, exist_ok=True)
S = '/home/user/ai-team/domain/CV/A24/开关缺省开扫描-1221/scan_wenyi_ref.py'
tsv = wd + '/scan.tsv'
subprocess.run([sys.executable, S, root, vol, '--out', tsv], check=True)
umap = {}
for line in open(f'/root/.guji-data/main/988g25ri0x/feedback/uid/{vol}.jsonl', encoding='utf-8'):
    umap.update(json.loads(line).get('map', {}))
G = ("己已巳", "日曰", "未末", "千干", "戍戌", "汨汩", "冑胄")
cells = []
for r in csv.DictReader(open(tsv, encoding='utf-8'), delimiter='\t'):
    if not allc and r['优先'] != '1': continue
    u = umap.get(r['格id'])
    if u is None: print('no u', r['格id']); continue
    cells.append({"vol": str(int(vol)), "cell": r['格id'], "u": u, "machine": r['放行字'], "ref": r['库首位'], "cand": next(g for g in G if r['放行字'] in g)})
json.dump(cells, open(wd + '/cells.json', 'w'), ensure_ascii=False)
print('cells', len(cells))
env = dict(os.environ)
subprocess.run(['/tmp/shim/guji', 'text', 'wenyi-batch', 'prep', wd, '--cells', wd + '/cells.json', '--book-text', '/home/user/book-text/Book/i/0/x/988g25ri0x/default'], check=True, env=env)
