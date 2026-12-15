import json,glob,collections,os
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
os.chdir('/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge')
D='经验/实验记录/2026-12-15-算法样例-v0.12'
P={}
for f in glob.glob('/tmp/rs/pend2/*.json'):
    v=os.path.basename(f)[:2];P[v]=json.load(open(f))['cells']
def segcols(v,p=None,detail=None,cols=None,jz=False):
    cnt=collections.Counter();why={}
    for c in P[v]:
        if c.get('pending_reason') not in('seg_defect','seg_col_unaligned','manual_cells_remapped'):continue
        pg,col,_=c['cell'].split(':');pg=int(pg);col=int(col)
        if p is not None and pg!=p:continue
        if cols and col not in cols:continue
        if detail and c.get('pending_reason_detail')!=detail:continue
        cnt[(pg,col)]+=1;why[(pg,col)]=(c['pending_reason'],c.get('pending_reason_detail'))
    return cnt,why
rows=[]
def add(cat,problem,v,cnt,why,limit=None):
    for (pg,col),n in (cnt.most_common(limit) if limit else cnt.items()):
        rows.append((cat,v,pg,col,n,why[(pg,col)][0],why[(pg,col)][1],problem))
# ① 卷首稀疏列
for v,p in (('25',64),('26',141),('20',63),('03',7),('03',127),('08',3),('13',173)):
    c,w=segcols(v,p=p);add('1稀疏大字列/卷首题名页','稀疏大字列按20槽网格硬切，应按固定槽位布局',v,c,w)
# ② bleed
b=collections.Counter();bw={}
for v in P:
    for c in P[v]:
        if c.get('pending_reason')=='seg_defect' and c.get('pending_reason_detail')=='bleed':
            pg,col,_=c['cell'].split(':');b[(v,int(pg),int(col))]+=1
for (v,pg,col),n in b.most_common(40):
    rows.append(('2切缝避笔(bleed)',v,pg,col,n,'seg_defect','bleed','格线穿笔/墨溢相邻格，应按墨投影重选缝位'))
# ③ 册08夹注
c8=collections.Counter();w8={}
for c in P['08']:
    if c.get('pending_reason') in('seg_defect','seg_col_unaligned'):
        pg,col,slot=c['cell'].split(':');c8[(int(pg),int(col))]+=1;w8[(int(pg),int(col))]=(c['pending_reason'],c.get('pending_reason_detail'))
add('3夹注缝折线(册08)','夹注中缝逐行跳动，需折线/平滑','08',c8,w8,limit=20)
# ④ 边缘列
for v,p in (('30',106),('29',140),('20',132)):
    c,w=segcols(v,p=p,cols=(1,8,2));add('4边缘列真缺陷','col1/col8 端部/题名后空白被当夹注/窄列 bleed、clipped',v,c,w)
os.makedirs(D+'/图',exist_ok=True)
def tile(v,p,c):
    try:
        col=[x for x in json.load(open(f'products/{v}/row_segment/p{p:04d}.json'))['cells']['columns'] if x['col']==c][0]['cells']
        im=Image.open(f'data_full/{v}/{p}.png').convert('RGB')
    except Exception: return None
    dr=ImageDraw.Draw(im);W=im.width;xs=[];ys=[]
    for ce in col:
        q=[(W-t[0],t[1]) for t in ce['quad_page']];dr.polygon(q,outline=(255,0,0) if ce['kind']=='char' else (0,0,255) if ce['kind'].startswith('jiazhu') else (0,170,0),width=2);xs+=[t[0] for t in q];ys+=[t[1] for t in q]
    t=im.crop((int(min(xs))-15,max(0,int(min(ys))-20),int(max(xs))+15,int(max(ys))+20));return t.resize((max(1,int(t.width*800/t.height)),800))
out=[]
seen=set()
for r in rows:
    cat,v,pg,col,n,rs,dt,pb=r
    path=f'{D}/图/{v}_{pg}_{col}.png'
    if (v,pg,col) not in seen:
        t=tile(v,pg,col)
        if t: t.save(path);seen.add((v,pg,col))
    out.append('\t'.join(map(str,(cat,v,pg,col,n,rs,dt,pb,path if (v,pg,col) in seen else ''))))
open(D+'/样例.tsv','w').write('类别\t册\t页\t列\t待审格数\t原因\t细节\t问题\t叠框图（W−x，红=大字格 蓝=夹注格 绿=空白格）\n'+'\n'.join(out)+'\n')
print(len(rows),len(seen),collections.Counter(r[0] for r in rows))
