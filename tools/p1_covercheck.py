#!/usr/bin/env python3
"""cover_tpl_dp 列清单（12-22 改判据：旧包不是标准，CV2 看图证实 DP 新切法每字一格、旧切法一格两字）。
python3 p1_covercheck.py <新包册目录> [<旧main包册目录>]
列出新包里标 cover_tpl 的列：格数、格高中位、新旧格数；格数应等于题名字数（叠框看图：tools/p1_overlay.py）。
不再给「误切」结论，只给清单供看图（新包修好／新包回退／两者都错，只有后两种进分子）。"""
import json, glob, os, statistics, sys
new = sys.argv[1]; old = sys.argv[2] if len(sys.argv) > 2 else None
for f in sorted(glob.glob(new + '/row_segment/p*.json')):
    p = int(os.path.basename(f)[1:5])
    B = {}
    if old and os.path.exists(old + '/row_segment/' + os.path.basename(f)):
        B = {c['col']: c for c in json.load(open(old + '/row_segment/' + os.path.basename(f)))['cells']['columns']}
    for c in json.load(open(f))['cells']['columns']:
        if 'cover_tpl' not in (c.get('flags') or []): continue
        hs = [x['y1'] - x['y0'] for x in c['cells']]
        o = B.get(c['col'])
        print(f"p{p} 列{c['col']} 新格数{len(c['cells'])} 格高中位{statistics.median(hs):.0f}" + (f" 旧格数{len(o['cells'])}" if o else ''))
