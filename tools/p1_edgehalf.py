#!/usr/bin/env python3
"""边缘半列漏切筛查（后汉书线 12-22）：
用法 p1_edgehalf.py <册> <包根(含 <册>/border_detect,row_segment)> [标签]  → /home/user/edge_out/edgehalf-<册>-<标签>.tsv
每页：border_detect 最外竖线（右上原点 x：右缘距＝min，左缘距＝W−max）之外、页图边内的条带里量墨占比与字形块数；
并给 row_segment 首列(c1,右)/末列(cN,左)格数。候选＝条带宽≥70px 且(块数≥2 且 墨占比≥0.02)，或 首/末列空而其余满。只扫不改。"""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
v, root = sys.argv[1], sys.argv[2]; tag = sys.argv[3] if len(sys.argv) > 3 else 'p1'
BOOK = '/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge'
out = []
def strip_stat(im, x0, x1):
    s = im[:, x0:x1]
    if s.shape[1] < 20: return 0.0, 0, 0
    # 去掉整行近乎全黑的横线
    rowf = s.mean(axis=1); keep = rowf < 0.6
    s = s[keep]
    if s.size == 0: return 0.0, 0, 0
    dens = float(s.mean())
    lab, n = ndi.label(ndi.binary_closing(s, iterations=3))
    sizes = ndi.sum(s, lab, range(1, n + 1)) if n else []
    objs = ndi.find_objects(lab)
    # 字形块：宽高都在 35–230px、面积≥300（字大约 100px，边缘噪点/框线不满足）
    blocks = sum(1 for sz, o in zip(sizes, objs) if sz >= 300 and 35 <= (o[0].stop - o[0].start) <= 230 and 35 <= (o[1].stop - o[1].start) <= 230)
    return dens, blocks, int(s.shape[1])
for f in sorted(glob.glob(f'{root}/{v}/border_detect/p*.json')):
    p = int(os.path.basename(f)[1:5])
    try:
        b = json.load(open(f)); b = b.get('borders', b)
        vs = b['verticals']; h = b.get('height') or 2600
        xs = []
        for vv in vs:
            xs += [vv['x_at_top'], vv['x_at_top'] + (vv.get('slope') or 0) * h]
        if not xs: continue
        im = np.array(Image.open(f'{BOOK}/data_full/{v}/{p}.png').convert('L')) < 128
        H, W = im.shape
        xr = max(0, min(xs)); xl = W - max(xs)   # 右缘距、左缘距
        rs = strip_stat(im, int(W - xr + 6), W - 6) if xr > 70 else (0, 0, 0)
        ls = strip_stat(im, 6, int(W - max(xs) - 6)) if xl > 70 else (0, 0, 0)
        try:
            r = json.load(open(f'{root}/{v}/row_segment/p{p:04d}.json'))['cells']['columns']
            cc = {c['col']: len(c['cells']) for c in r}
            n = max(cc) if cc else 0
            c1, cn, med = cc.get(1, 0), cc.get(n, 0), sorted(cc.values())[len(cc) // 2] if cc else 0
        except Exception:
            c1 = cn = med = n = -1
        out.append((p, W, round(xr), round(xl), round(rs[0], 3), rs[1], round(ls[0], 3), ls[1], n, c1, cn, med))
    except Exception as e:
        print('skip', p, repr(e)[:80], file=sys.stderr)
os.makedirs('/home/user/edge_out', exist_ok=True)
fn = f'/home/user/edge_out/edgehalf-{v}-{tag}.tsv'
with open(fn, 'w') as fh:
    fh.write('页\tW\t右缘距\t左缘距\t右条墨占比\t右块数\t左条墨占比\t左块数\t列数\tc1格\tcN格\t列格中位\n')
    for r in out: fh.write('\t'.join(map(str, r)) + '\n')
print(fn, len(out))
