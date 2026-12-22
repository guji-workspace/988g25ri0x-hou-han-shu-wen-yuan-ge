#!/usr/bin/env python3
"""切分叠框图（只看几何，不判字；quad 横坐标一律 图x = W − x）。
python3 p1_overlay.py <包根(含<册>/row_segment)> <册> <页:列> [<页:列>…] [--out DIR] [--img-root data_full]
每个页:列出一张 PNG：该列及左右各半列，格框逐格编号（slot），长列自动缩放到高 ≤1800。"""
import json, os, sys
from PIL import Image, ImageDraw
a = [x for x in sys.argv[1:] if not x.startswith('--')]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/p1an/ov'
ir = sys.argv[sys.argv.index('--img-root') + 1] if '--img-root' in sys.argv else '/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge/data_full'
a = [x for x in a if x not in (out, ir)]
root, vol, specs = a[0], a[1], a[2:]
os.makedirs(out, exist_ok=True)
for s in specs:
    p, c = map(int, s.split(':'))
    im = Image.open(f'{ir}/{vol}/{p}.png').convert('RGB'); W, H = im.size
    d = json.load(open(f'{root}/{vol}/row_segment/p{p:04d}.json'))['cells']
    dr = ImageDraw.Draw(im); box = None
    for col in d['columns']:
        for k, ce in enumerate(col['cells']):
            q = [(W - x, y) for x, y in ce['quad_page']]
            hi = col['col'] == c
            dr.polygon(q, outline=(255, 0, 0) if hi else (0, 160, 255), width=3 if hi else 1)
            if hi:
                dr.text((q[0][0] - 28, q[0][1] + 2), f"{ce['slot']}{ce.get('sub') or ''}", fill=(255, 0, 0))
                xs = [x for x, _ in q]; ys = [y for _, y in q]
                box = [min(box[0], min(xs)), min(box[1], min(ys)), max(box[2], max(xs)), max(box[3], max(ys))] if box else [min(xs), min(ys), max(xs), max(ys)]
    if not box: print('无此列', s); continue
    w = box[2] - box[0]
    crop = im.crop((max(0, int(box[0] - w * .6)), max(0, int(box[1] - 40)), min(W, int(box[2] + w * .6)), min(H, int(box[3] + 40))))
    if crop.height > 1800: crop = crop.resize((int(crop.width * 1800 / crop.height), 1800))
    fn = f'{out}/{vol}_{p}_{c}.png'; crop.save(fn); print(fn, crop.size)
