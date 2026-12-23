import csv,json,re,glob,collections,yaml
V='11 15 16 17 18 19 21 22 23 24 25 26 27 28 29 30 32'.split()
C='/root/.guji-data/main/988g25ri0x'
rz=set()
for r in csv.reader(open('/home/user/ai-team/domain/CV/WYG/整理-1222/后汉书-待重拆页单-1223.tsv',encoding='utf-8'),delimiter='\t'):
    if r and r[0].isdigit(): rz.add((r[0].zfill(2),int(r[3])))
pins=set()
for ln in open(C+'/feedback/verdicts/char-segmentation/manual-cells/items.jsonl',encoding='utf-8'):
    e=json.loads(ln); a=e.get('anchor',{})
    if e.get('status')=='active': pins.add((str(a['book']).zfill(2),int(a['page'])))
def expand(pl):
    s=set()
    for x in pl:
        if isinstance(x,int): s.add(x)
        elif isinstance(x,str) and '-' in x: a,b=x.split('-'); s|=set(range(int(a),int(b)+1))
        else:
            try:s.add(int(x))
            except:pass
    return s
sw=collections.defaultdict(list)
for ln in open(C+'/corpus/page_switches.jsonl',encoding='utf-8'):
    e=json.loads(ln); b=str(e['book']).zfill(2)
    for p in expand(e.get('pages',[])): sw[(b,p)].append(e['step'])
hl=set()
for v in V:
    try: y=yaml.safe_load(open(f'{C}/books/{v}.yaml',encoding='utf-8'))
    except Exception: continue
    bd=((y.get('params') or {}).get('border_detect') or {})
    for p in (bd.get('hline_hints') or {}): hl.add((v,int(p)))
    for p in (bd.get('vline_overrides') or {}): hl.add((v,int(p)))
edge={}
for v in V:
    for r in list(csv.reader(open(f'/home/user/edge_out/edgehalf-{v}-leak1223.tsv'),delimiter='\t'))[1:]:
        p,W,xr,xl,rd,rb,ld,lb,n,c1,cn,med=[float(x) for x in r]
        if n!=8: continue
        f=[]
        if xr>=120 and rb>=8: f.append(f'右缘外带{int(xr)}px/{int(rb)}块')
        if xl>=120 and lb>=8: f.append(f'左缘外带{int(xl)}px/{int(lb)}块')
        if f: edge[(v,int(p))]='，'.join(f)
ink={}
for v in V:
    try:
        for ln in list(open(f'/home/user/leak_out/{v}.ink.tsv'))[1:]:
            f=ln.rstrip('\n').split('\t'); ink[(v,int(f[1]),f[2])]=f
    except FileNotFoundError: pass
blank={('11',158),('15',2),('16',52),('17',4),('19',38),('24',103),('26',138),('27',144),('28',166),('29',4),('30',147)}
sparse0={('16',57),('16',58),('17',94),('18',118),('19',40),('21',158),('26',139),('32',2)}
def cov(v,p):
    c=[]
    if (v,p) in rz: c.append('在37开重拆单')
    if (v,p) in pins: c.append('有手钉')
    if (v,p) in sw: c.append('页开关:'+'/'.join(sorted(set(sw[(v,p)]))))
    if (v,p) in hl: c.append('hline/vline覆盖')
    return '；'.join(c) or '无'
out=[]
for v in V:
    for ln in list(open(f'/home/user/leak_out/{v}.tsv'))[1:]:
        f=ln.rstrip('\n').split('\t'); p=int(f[1]); ncell=int(f[5])
        if (v,p) in blank: out.append((v,p,'-','整页空白(真空,非漏)','整页0格，仅版心列有墨',cov(v,p))); continue
        if (v,p) in sparse0: out.append((v,p,'整页','整页0格·稀疏有墨(页型待核)',f'n_cols={f[3]}，页墨占比低',cov(v,p))); continue
        toks=re.findall(r'(\d+):(\w+):(.*?):(\d+)(?= \d+:|$)',f[6])
        kinds=collections.defaultdict(list)
        for c,kind,err,w in toks:
            kinds['split' if kind=='split' else ('banxin' if kind=='banxin' else 'dp')].append(c)
        for k,cs in kinds.items():
            if k=='dp':
                sparse=float(ink[(v,p,cs[0])][6])<0.07
                typ='DP无解·稀疏页(短题名/短列)' if sparse else 'DP无解·满页正文列'
            elif k=='split': typ='假竖线劈列(split)'
            else: typ='末列判版心(中缝当界线型)'
            out.append((v,p,'、'.join(cs),typ,f'页格数{ncell}',cov(v,p)))
for (v,p),t in sorted(edge.items()):
    side='L' if t.startswith('左') else 'R'
    xin = (p%2==1 and side=='L') or (p%2==0 and side=='R')   # 奇数页版心在左，偶数页版心在右（28册 93/94 看图核过）
    if xin: out.append((v,p,'边缘列','版心侧外带(版心字,非漏)',t,cov(v,p)))
    else: out.append((v,p,'边缘列','版心对面/页缘外带候选',t,cov(v,p)))
out.sort(key=lambda r:(r[0],r[1],r[3]))
with open('/home/user/ai-team/domain/CV/WYG/漏列页覆盖与rc依赖-1223-后汉书17册逐页.tsv','w',encoding='utf-8') as fh:
    fh.write('册\t页\t列\t类型\t依据\t已有覆盖/去向\n')
    for r in out: fh.write('\t'.join(map(str,r))+'\n')
tot=collections.Counter(r[3] for r in out); print(tot)
real=[r for r in out if r[3]!='整页空白(真空,非漏)' and not r[3].startswith('版心侧外带')]
pg=collections.defaultdict(set)
for r in real: pg[r[0]].add(r[1])
print('页数',sum(len(s) for s in pg.values()), {k:len(s) for k,s in sorted(pg.items())})
print('有覆盖/去向页', len({(r[0],r[1]) for r in real if r[5]!='无'}))
bytype=collections.defaultdict(set)
for r in real: bytype[r[3]].add((r[0],r[1]))
print({k:len(s) for k,s in bytype.items()})
print('有覆盖明细',collections.Counter(r[5] for r in real if r[5]!='无'))

ex=collections.Counter()
for k in sorted({(r[0],r[1]) for r in real}):
    cs=' '.join(r[5] for r in real if (r[0],r[1])==k)
    if '重拆单' in cs: ex['在37开重拆单(含同有手钉的)']+=1
    elif '手钉' in cs: ex['仅手钉']+=1
    elif 'cell_shrink' in cs: ex['仅cell_shrink开关(非列修法)']+=1
    else: ex['什么都没有']+=1
print(ex, sum(ex.values()))
print([f'{v}:{p}' for (v,p) in sorted({(r[0],r[1]) for r in real},key=lambda x:(x[0],x[1])) if all(r[5]=='无' for r in real if (r[0],r[1])==(v,p))])
print([ (r[0],r[1]) for r in real if r[3]=='版心对面/页缘外带候选'])
