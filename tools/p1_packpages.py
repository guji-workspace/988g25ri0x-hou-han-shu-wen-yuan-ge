#!/usr/bin/env python3
"""P1 新包整页漏切筛查：每页 cell_shrink 的 char 格数（cell_type!=empty）× 原图墨量。
用法：p1_packpages.py <包根/册> <册> <data_full 根>  输出候选（零格墨量比≥0.45；低格<0.4×中位 且墨量比≥0.6）。"""
import json,sys,os,glob,statistics
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
root,v,droot=sys.argv[1:4]
def ink(p):
    im=Image.open(p).convert('L'); w,h=im.size; a=np.asarray(im.resize((w//6,h//6))); H,W=a.shape
    a=a[int(H*.1):int(H*.9),int(W*.08):int(W*.92)]; return float((a<110).mean())
ns={}
for f in glob.glob(os.path.join(root,'cell_shrink','p*.json')):
    pg=int(os.path.basename(f)[1:5]); d=json.load(open(f))['char_index']
    ns[pg]=sum(1 for c in d['columns'] for ch in c['chars'] if ch['cell_type']!='empty')
med=statistics.median([n for n in ns.values() if n>0] or [0])
inks={pg:ink(os.path.join(droot,v,f'{pg}.png')) for pg in ns if os.path.exists(os.path.join(droot,v,f'{pg}.png'))}
base=statistics.median([inks[pg] for pg,n in ns.items() if n>=0.7*med and pg in inks] or [1e-9])
print('册\t页\t格数\t墨量比\t册中位\t类')
for pg,n in sorted(ns.items()):
    if pg not in inks: continue
    r=inks[pg]/base
    if (n==0 and r>=0.45) or (0<n<0.4*med and r>=0.6): print(f'{v}\t{pg}\t{n}\t{r:.2f}\t{med}\t{"零格" if n==0 else "低格"}')
