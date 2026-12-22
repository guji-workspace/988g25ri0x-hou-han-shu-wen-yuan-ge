#!/usr/bin/env python3
"""P1：cover_tpl_dp 误切预检（轮检前先跑，省一轮）。
python3 p1_covercheck.py <新包册目录> <旧main包册目录> [--list]
列出新包里标 cover_tpl 的列：新末格 y1 比旧包末格 y1 小 >300px（题列被压成小格、尾部墨迹漏切，轮检会报「漏切tail」）。
输出页号汇总，用来写 page_switches（row_segment cover_tpl_dp:false，册＋页）。"""
import json, glob, os, sys
new, old = sys.argv[1], sys.argv[2]
bad = {}
for f in sorted(glob.glob(new + '/row_segment/p*.json')):
    p = int(os.path.basename(f)[1:5]); g = old + '/row_segment/' + os.path.basename(f)
    if not os.path.exists(g): continue
    A = json.load(open(f))['cells']['columns']; B = {c['col']: c for c in json.load(open(g))['cells']['columns']}
    for c in A:
        if 'cover_tpl' not in (c.get('flags') or []): continue
        o = B.get(c['col'])
        if not o or not c['cells'] or not o['cells']: continue
        d = max(x['y1'] for x in o['cells']) - max(x['y1'] for x in c['cells'])
        if d > 300: bad.setdefault(p, []).append((c['col'], round(d)))
print('误切页:', sorted(bad)); [print(p, v) for p, v in sorted(bad.items())]
