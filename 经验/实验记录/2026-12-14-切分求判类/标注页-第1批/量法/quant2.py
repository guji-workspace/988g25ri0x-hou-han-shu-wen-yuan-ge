import json,glob,os,statistics,collections,numpy as np
user=json.load(open('/tmp/rs/colcheck1.json'))
badcells=set(user['bad']);usercols={k:v for k,v in user['cols'].items()}
SEAM=0.10;HLO,HHI=0.65,1.45;BDEV=60
cell={}   # key->set flags
colf=collections.defaultdict(set)
bpages=set()
stats=collections.Counter()
volstat={}
for v in [f'{i:02d}' for i in range(1,33)]:
    Hs={}
    for f in sorted(glob.glob(f'products/{v}/border_detect/p*.json')):
        pg=int(os.path.basename(f)[1:5])
        try:
            b=json.load(open(f))['borders'];Hs[pg]=b['bottom']['y_at_right']-b['top']['y_at_right']
        except Exception: pass
    mh=statistics.median(Hs.values())
    nb=0
    for pg,h in Hs.items():
        if abs(h-mh)>BDEV: bpages.add((v,pg));nb+=1
    ns=nh=nc=0
    for f in sorted(glob.glob(f'products/{v}/row_segment/p*.json')):
        pg=int(os.path.basename(f)[1:5])
        try: cols=json.load(open(f))['cells']['columns']
        except Exception: continue
        hs=[x['y1']-x['y0'] for c in cols for x in c['cells'] if x['kind']=='char']
        med=statistics.median(hs) if hs else None
        for c in cols:
            nc+=1
            cx0,cx1=c.get('content_x') or (5,206);mid=(cx0+cx1)/2;wd=cx1-cx0
            by={}
            for ce in c['cells']:
                if str(ce['kind']).startswith('jiazhu'): by.setdefault(ce['slot'],{})[ce['sub']]=ce
            k=f"{v}:{pg}:{c['col']}"
            for s,ab in by.items():
                if 'a' in ab and 'b' in ab and abs((ab['a']['x0']-mid)/wd)>SEAM:
                    cell.setdefault(f"{k}:{s}a",set()).add('seam');cell.setdefault(f"{k}:{s}b",set()).add('seam');colf[k].add('seam');ns+=1
            if med:
                for ce in c['cells']:
                    if ce['kind']=='char':
                        h=ce['y1']-ce['y0']
                        if h>HHI*med or h<HLO*med:
                            cell.setdefault(f"{k}:{ce['slot']}",set()).add('height');colf[k].add('height');nh+=1
    volstat[v]=(nc,ns,nh,nb)
print('vol: cols, seam cells, height cells, border pages')
for v,s in volstat.items(): print(v,*s)
print('TOTAL',[sum(x[i] for x in volstat.values()) for i in range(4)])
# overlap with user
ub=collections.Counter();
for b in badcells:
    fl=cell.get(b,set())
    ub['bad_total']+=1
    for t in ('seam','height'):
        if t in fl: ub[t]+=1
    if not fl: ub['none']+=1
print('user-bad cells flagged:',dict(ub))
badcols={k for k,v in usercols.items() if v.get('label')=='bad'};okcols={k for k,v in usercols.items() if v.get('label')=='ok'}
for nm,S in (('bad cols',badcols),('ok cols',okcols)):
    c=collections.Counter()
    for k in S:
        fs=colf.get(k,set())
        for t in ('seam','height'):
            if t in fs:c[t]+=1
        if fs:c['any']+=1
        pg=tuple(k.split(':')[:2]);
        if (pg[0],int(pg[1])) in bpages:c['border_page']+=1
    print(nm,len(S),dict(c))
json.dump({'borderpages':sorted(bpages)},open('/tmp/rs/bpages.json','w'))
