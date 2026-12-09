import json,glob,random,os,sys
from PIL import Image
SEED=1209
random.seed(SEED)
cols=[]
for v in ('01','02','10','25'):
    for f in sorted(glob.glob(f'/home/user/pd/{v}/cell_shrink/p*.json')):
        pg=int(os.path.basename(f)[1:5])
        d=json.load(open(f))['char_index']['columns']
        for c in d:
            if not c.get('ok') or len(c['chars'])<4: continue
            cells=[ch for ch in c['chars'] if ch.get('bbox_page')]
            if len(cells)<4: continue
            jz=any(ch.get('sub') for ch in cells)
            cols.append((v,pg,c['col'],jz,cells))
print(len(cols))
body=[c for c in cols if not c[3]]; jz=[c for c in cols if c[3]]
print(len(body),len(jz))
n_jz=min(50,len(jz)); n_body=150-n_jz
pick=random.sample(body,n_body)+random.sample(jz,n_jz)
random.shuffle(pick)
items=[];meta=[]
for v,pg,col,hasjz,cells in pick:
    im=Image.open(f'/home/user/img{v}/{pg}.png').convert('L')
    xs=[b for ch in cells for b in (ch['bbox_page'][0],ch['bbox_page'][2])]
    ys=[b for ch in cells for b in (ch['bbox_page'][1],ch['bbox_page'][3])]
    pad=8
    x0=max(0,int(min(xs))-pad);x1=min(im.width,int(max(xs))+pad);y0=max(0,int(min(ys))-pad);y1=min(im.height,int(max(ys))+pad)
    crop=im.crop((x0,y0,x1,y1)); fn=f'/home/user/c2c/cols/{v}_{pg}_{col}.png'; crop.save(fn)
    items.append({"id":f"{v}:{pg}:{col}","vol":v,"page":pg,"col":col,"img":fn,
      "cells":[{"key":ch['id'],"kind":ch.get('cell_type'),"box":[ch['bbox_page'][0]-x0,ch['bbox_page'][1]-y0,ch['bbox_page'][2]-x0,ch['bbox_page'][3]-y0]} for ch in cells],
      "note":"小注列" if hasjz else "正文列"})
with open('/home/user/c2c/colcheck_items.jsonl','w') as f:
    for i in items: f.write(json.dumps(i,ensure_ascii=False)+'\n')
json.dump({"seed":SEED,"n":len(items),"strata":{"body":n_body,"jiazhu":n_jz},"ids":[i['id'] for i in items],"universe":{"body":len(body),"jiazhu":len(jz)}},open('/home/user/c2c/colcheck_sample.json','w'),ensure_ascii=False)
print(len(items))
