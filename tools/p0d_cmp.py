import json,sys
v=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]
def cols(path):
    d=json.load(open(path))['cells']['columns']
    return {c['col']:c for c in d}
for p in pages:
    try:
        a=cols(f'/tmp/tp/d0/{v}/p{p:04d}.json'); b=cols(f'products/{v}/row_segment/p{p:04d}.json')
    except Exception as e:
        print(v,p,'读产物失败',e); continue
    ch=[]
    for c in sorted(b):
        fa=len([x for x in a[c]['cells'] if x['kind']=='char']) if c in a else None
        fb=len([x for x in b[c]['cells'] if x['kind']=='char'])
        ca=[(round(x['y0']),round(x['y1'])) for x in a[c]['cells']] if c in a else None
        cb=[(round(x['y0']),round(x['y1'])) for x in b[c]['cells']]
        tag='cover_tpl' in (b[c].get('flags') or [])
        if ca!=cb or tag: ch.append((c,fa,fb,tag))
    print(v,p,'变化列(col,基线格数,开后格数,打cover_tpl旗):',ch if ch else '无')
