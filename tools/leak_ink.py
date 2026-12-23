#!/usr/bin/env python3
"""对 leak_out/<册>.tsv 里每个 0 格列量原图墨量比（该列窗墨占比 / 同页非空列中位）；整页 0 格量页内墨占比。用法 leak_ink.py <册> <包根>"""
import sys, json, os, glob, statistics, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
v, root = sys.argv[1], sys.argv[2]
BOOK='/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge'
out=open(f'/home/user/leak_out/{v}.ink.tsv','w')
out.write('册\t页\t列\t窗墨占比\t同页有格列中位\t比值\t整页墨占比\n')
for ln in list(open(f'/home/user/leak_out/{v}.tsv'))[1:]:
    f=ln.rstrip('\n').split('\t'); p=int(f[1]); ncell=int(f[5])
    try:
        b=json.load(open(f'{root}/border_detect/p{p:04d}.json')); b=b.get('borders',b)
        im=np.array(Image.open(f'{BOOK}/data_full/{v}/{p}.png').convert('L'))<128
        H,W=im.shape
        xs=sorted(vv['x_at_top'] for vv in b['verticals'])   # 右→左
        sl={vv['x_at_top']:vv.get('slope') or 0 for vv in b['verticals']}
        y0,y1=int(.1*H),int(.9*H); ym=(y0+y1)//2
        def xi(x): return int(W-(x+sl[x]*ym))
        wins=[(xi(xs[i+1]),xi(xs[i])) for i in range(len(xs)-1)]   # col i+1 = (左x, 右x)
        def dens(w):
            a,c=w; a,c=max(0,a+6),min(W,c-6)
            return float(im[y0:y1,a:c].mean()) if c-a>20 else 0.0
        d=[dens(w) for w in wins]
        pageink=float(im[int(.1*H):int(.9*H),int(.1*W):int(.9*W)].mean())
        empt=[int(t.split(':')[0]) for t in f[6].split(' ') if t and t.split(':')[0].isdigit()]
        full=[d[i] for i in range(len(d)) if (i+1) not in empt]
        med=statistics.median(full) if full else 0
        for c in empt:
            if c-1<len(d): out.write(f'{v}\t{p}\t{c}\t{d[c-1]:.3f}\t{med:.3f}\t{(d[c-1]/med if med else 0):.2f}\t{pageink:.3f}\n')
            else: out.write(f'{v}\t{p}\t{c}\t-\t-\t-\t{pageink:.3f}\n')
    except Exception as e:
        out.write(f'{v}\t{p}\terr\t{repr(e)[:60]}\n')
