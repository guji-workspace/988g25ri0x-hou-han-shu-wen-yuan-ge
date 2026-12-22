#!/usr/bin/env python3
"""整页/半页漏切筛查：book-text char.json 每页格数 vs 原图墨量。
用法：p1_emptypages.py <book-text 版本目录> <data_full 根> [--vols 01,02]  输出 TSV：册 页 格数 墨量比 册中位格数。
墨量比＝本页内区暗像素占比 / 本册「格数≥0.7×中位」页的中位暗像素占比。
候选：零格且墨量比≥0.25；或 0<格数<0.4×中位 且墨量比≥0.6。"""
import json, sys, glob, os, statistics
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
vdir, droot = sys.argv[1], sys.argv[2]
vols=None
if '--vols' in sys.argv: vols=sys.argv[sys.argv.index('--vols')+1].split(',')
def ink(p):
    im=Image.open(p).convert('L'); w,h=im.size
    im=im.resize((w//6,h//6))
    a=np.asarray(im); H,W=a.shape
    a=a[int(H*.1):int(H*.9), int(W*.08):int(W*.92)]
    return float((a<110).mean())
print('册\t页\t格数\t墨量\t墨量比\t册中位格数\t类')
for f in sorted(glob.glob(os.path.join(vdir,'[0-9][0-9].char.json'))):
    v=os.path.basename(f)[:2]
    if vols and v not in vols: continue
    d=json.load(open(f))
    ns={p['page']:sum(len(c['cells']) for c in p['columns']) for p in d['pages']}
    med=statistics.median([n for n in ns.values() if n>0] or [0])
    inks={}
    for pg in ns:
        p=os.path.join(droot,v,f'{pg}.png')
        if os.path.exists(p): inks[pg]=ink(p)
    base=statistics.median([inks[pg] for pg,n in ns.items() if n>=0.7*med and pg in inks] or [1e-9])
    for pg,n in sorted(ns.items()):
        if pg not in inks: continue
        r=inks[pg]/base
        if (n==0 and r>=0.25) or (0<n<0.4*med and r>=0.6):
            print(f'{v}\t{pg}\t{n}\t{inks[pg]:.4f}\t{r:.2f}\t{med}\t{"零格" if n==0 else "低格"}')
