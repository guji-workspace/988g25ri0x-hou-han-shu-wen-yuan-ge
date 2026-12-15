import json,glob,os,statistics,collections,sys
res=collections.defaultdict(list)   # (vol,page,col)->list of flags
cellflags={}                         # key->flags
perpage={}
rows=[]
for v in [f'{i:02d}' for i in range(1,33)]:
    bt=[];bb=[];bp={}
    for f in sorted(glob.glob(f'products/{v}/border_detect/p*.json')):
        pg=int(os.path.basename(f)[1:5])
        try:
            b=json.load(open(f))['borders']
            t=b['top']['y_at_right'];bo=b['bottom']['y_at_right']
        except Exception: continue
        bp[pg]=(t,bo);bt.append(t);bb.append(bo)
    mt=statistics.median(bt) if bt else None;mb=statistics.median(bb) if bb else None
    for pg,(t,bo) in bp.items():
        if abs(t-mt)>40 or abs(bo-mb)>40: res[(v,pg,'border')]=['border'];rows.append((v,pg,'border',round(t-mt),round(bo-mb)))
    for f in sorted(glob.glob(f'products/{v}/row_segment/p*.json')):
        pg=int(os.path.basename(f)[1:5])
        try: cols=json.load(open(f))['cells']['columns']
        except Exception: continue
        hs=[c2['y1']-c2['y0'] for c in cols for c2 in c['cells'] if c2['kind']=='char' and not c2.get('blank')]
        med=statistics.median(hs) if hs else None
        for c in cols:
            cx0,cx1=c.get('content_x') or (5,206);mid=(cx0+cx1)/2;wd=cx1-cx0
            cells=c['cells']
            by={}
            for ce in cells:
                if str(ce['kind']).startswith('jiazhu'): by.setdefault(ce['slot'],{})[ce['sub']]=ce
            for slot,ab in by.items():
                if 'a' in ab and 'b' in ab:
                    seam=ab['a']['x0']   # a: [x0,x1] 与 b 邻接于 a.x0 / b.x1
                    seam2=ab['b']['x1']
                    sm=(seam+seam2)/2
                    dev=(sm-mid)/wd
                    if abs(dev)>0.15:
                        k=f"{v}:{pg}:{c['col']}"
                        cellflags[f"{k}:{slot}a"]=cellflags.get(f"{k}:{slot}a",[])+['seam'];cellflags[f"{k}:{slot}b"]=cellflags.get(f"{k}:{slot}b",[])+['seam']
                        res[(v,pg,int(c['col']))].append('seam')
            if med:
                for ce in cells:
                    if ce['kind']=='char':
                        h=ce['y1']-ce['y0']
                        if h>1.5*med or h<0.6*med:
                            k=f"{v}:{pg}:{c['col']}:{ce['slot']}"
                            cellflags[k]=cellflags.get(k,[])+['height']
                            res[(v,pg,int(c['col']))].append('height')
json.dump({'rows':rows},open('/tmp/rs/border_rows.json','w'))
import pickle
pickle.dump((dict(res),cellflags),open('/tmp/rs/quant.pkl','wb'))
c=collections.Counter()
for k,v in res.items():
    for t in set(v): c[(k[2]=='border' and 'border') or t]+=1
print('cols/pages flagged by type',c)
print('border pages',len(rows),collections.Counter(r[0] for r in rows).most_common(8))
print('cells flagged',collections.Counter(t for v in cellflags.values() for t in set(v)))
