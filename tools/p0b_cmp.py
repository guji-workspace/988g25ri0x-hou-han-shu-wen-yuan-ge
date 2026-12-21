#!/usr/bin/env python3
"""P0-B 回归对比：沙盒里关掉目标列的钉子后用 end_ink_absorb 重跑 row_segment，与手钉的首／尾格 y0/y1 比。
用法(书仓根目录): p0b_cmp.py <册> → 每个目标列一行：手钉首尾格框 vs 算法首尾格框、算法 flags。"""
import json,sys
v=sys.argv[1]
pins={f"{p['anchor']['book']}:{p['anchor']['page']}:{p['anchor']['col']}":p for p in json.load(open('/tmp/p0b_pins.json'))}
tg=[t for t in json.load(open('/tmp/p0b_targets.json')) if t.startswith(v+':')]
tail={}
for l in open('/home/user/hhs_tail40.tsv'):
    f=l.rstrip("\n").split("\t"); tail[f"{int(f[0]):02d}:{int(f[1])}:{int(f[2])}"]=f[3]
for t in tg:
    _,p,c=t.split(':'); p=int(p); c=int(c)
    d=json.load(open(f'products/{v}/row_segment/p{p:04d}.json'))
    cols=d['cells']['columns']
    col=next((x for x in cols if x.get('col',x.get('index'))==c),None)
    if col is None: print(t,'列没了'); continue
    cells=col['cells']
    cs=sorted([x for x in cells if x.get('kind') in('char','jiazhu_a','jiazhu_b','jiazhu_solo')],key=lambda x:(x['y0']))
    pin=pins.get(t)
    which=tail.get(t,'neg')
    fl=[f for f in col.get('flags',[]) if f.startswith('end_')]
    new_first=(round(cs[0]['y0']),round(cs[0]['y1'])); new_last=(round(max(cs,key=lambda x:x['y1'])['y0']),round(max(cs,key=lambda x:x['y1'])['y1']))
    if pin:
        pc=sorted(pin['expected']['cells'],key=lambda x:x['y0'])
        pf=(round(pc[0]['y0']),round(pc[0]['y1'])); pl=(round(pc[-1]['y0']),round(pc[-1]['y1']))
        print(t,which,'n 钉/算',len(pc),len(cs),'首 钉',pf,'算',new_first,'尾 钉',pl,'算',new_last,fl)
    else:
        print(t,which,'(无钉)','n',len(cs),'首',new_first,'尾',new_last,fl)
