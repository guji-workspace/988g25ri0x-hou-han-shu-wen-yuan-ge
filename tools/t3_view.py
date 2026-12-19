#!/usr/bin/env python3
"""T3：看新包里钉过的列（叠框 W−x，绿框＝目标 pos 的 a/b，红＝大字，橙/蓝＝夹注 a/b），裁目标上下各 3 格。
用法: t3_view.py <册> <新产物根> <页:列:pos>…   输出 /tmp/t3v/<册>_<页>_<列>.png（需 data_full/<册> 原图）"""
import json, sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jz_boundary_scan as S
vol, root = sys.argv[1], sys.argv[2]
os.makedirs('/tmp/t3v', exist_ok=True)
for spec in sys.argv[3:]:
    page, col, pos = [int(x) for x in spec.split(':')]
    d = json.load(open(f'{root}/row_segment/p{page:04d}.json'))['cells']
    im = Image.open(f'data_full/{vol}/{page}.png').convert('RGB'); W = im.size[0]
    c = [x for x in d['columns'] if x['col'] == col][0]
    cs = sorted(c['cells'], key=lambda x: x['order'])
    tgt = [x for x in cs if x['pos'] == pos]
    dr = ImageDraw.Draw(im)
    for x in cs:
        a, b, cc, dd = S.cell_box(x, W)
        dr.rectangle([a, b, cc, dd], outline='lime' if x in tgt else {'jiazhu_a': 'orange', 'jiazhu_b': 'blue'}.get(x['kind'], 'red'), width=5 if x in tgt else 2)
    bx = [S.cell_box(x, W) for x in cs]
    tb = [S.cell_box(x, W) for x in tgt]
    if not tb:
        os.environ['FULL'] = '1'; tb = bx
    h = max(b[3] - b[1] for b in tb) if tb else 150
    ty0 = min(b[1] for b in tb); ty1 = max(b[3] for b in tb)
    if os.environ.get('FULL'):
        ty0 = min(b[1] for b in bx); ty1 = max(b[3] for b in bx); k = 0.0
    else:
        k = 3
    im.crop((int(min(b[0] for b in bx)) - 20, int(max(0, ty0 - k * h)), int(max(b[2] for b in bx)) + 20, int(min(im.size[1], ty1 + k * h)))).save(f'/tmp/t3v/{vol}_{page}_{col}{"_full" if k == 0 else ""}.png')
    print(vol, page, col, 'cells', len(cs), 'target', [(x['kind'], x.get('sub')) for x in tgt])
