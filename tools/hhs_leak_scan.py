#!/usr/bin/env python3
"""后汉书整列/整页漏切扫描（只读）：hhs_leak_scan.py <册> <包根>
每页：border_detect_gate 页型/n_cols/expected_cols；row_segment 每列格数；column_geometry 列型。
候选：①body 页 n_cols<expected（缺列）②非版心列 0 格（原因=error 或 col_kind）③整页 0 格。TSV 输出。"""
import sys, json, glob, os
v, root = sys.argv[1], sys.argv[2]
print('\t'.join(['册','页','闸页型','n_cols','expected','页格数','0格列(列:列型:原因:窗宽)','n_cols缺列']))
for f in sorted(glob.glob(f'{root}/row_segment/p*.json')):
    p = int(os.path.basename(f)[1:5])
    try:
        rs = json.load(open(f))['cells']['columns']
        cg = {c['col']: c for c in json.load(open(f'{root}/column_geometry/p{p:04d}.json'))['column_geometry']['columns']}
        bg = json.load(open(f'{root}/border_detect_gate/p{p:04d}.json'))['border_detect_gate_manifest']
    except Exception:
        continue
    pt, nc, ex = bg.get('page_type'), bg.get('n_cols'), bg.get('expected_cols')
    ncell = sum(len(c.get('cells') or []) for c in rs)
    empt = []
    for c in rs:
        if not c.get('cells'):
            g = cg.get(c['col'], {}); cx = g.get('content_x') or c.get('content_x') or [0, 0]
            empt.append(f"{c['col']}:{g.get('col_kind','?')}:{(c.get('error') or '')[:12]}:{int(cx[1]-cx[0])}")
    short = (pt == 'body' and nc is not None and ex and nc < ex)
    if pt == 'body' and (empt or short or ncell == 0):
        print('\t'.join(map(str, [v, p, pt, nc, ex, ncell, ' '.join(empt), f'{nc}<{ex}' if short else ''])))
