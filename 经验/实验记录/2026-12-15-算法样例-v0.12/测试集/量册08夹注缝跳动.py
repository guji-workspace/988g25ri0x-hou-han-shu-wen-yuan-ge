import json,glob,numpy as np,statistics as st,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
res=[]
for f in sorted(glob.glob('products/08/row_segment/p*.json')):
    pg=int(f[-9:-5])
    cols=json.load(open(f))['cells']['columns']
    if not any(sum(1 for x in c['cells'] if x['kind']=='jiazhu_a')>=8 for c in cols):continue
    im=np.array(Image.open(f'data_full/08/{pg}.png').convert('L'));W=im.shape[1]
    for c in cols:
        a=[x for x in c['cells'] if x['kind']=='jiazhu_a'];b=[x for x in c['cells'] if x['kind']=='jiazhu_b']
        if len(a)<8:continue
        offs=[]
        for x,y in zip(a,b):
            xa=[W-t[0] for t in x['quad_page']];xb=[W-t[0] for t in y['quad_page']]
            if np.mean(xa)<np.mean(xb):seam=max(xa)
            else:seam=max(xb)
            y0=int(min(t[1] for t in x['quad_page']))+8;y1=int(max(t[1] for t in x['quad_page']))-8
            if y1-y0<20:continue
            band=im[y0:y1,int(seam)-30:int(seam)+30]
            ink=(band<128).sum(axis=0).astype(float)
            ink=np.convolve(ink,np.ones(5)/5,mode='same')
            offs.append(int(np.argmin(ink[5:-5]))+5-30)
        if len(offs)>=8:res.append((st.pstdev(offs),max(offs)-min(offs),len(offs),pg,c['col'],offs))
res.sort(reverse=True)
D='经验/实验记录/2026-12-15-算法样例-v0.12/测试集/'
open(D+'册08夹注缝跳动.tsv','w').write('册\t页\t列\t夹注行数\t真缝相对直线切缝偏移标准差px\t极差px\t逐行偏移px(墨最少处−切缝x，列内自上而下)\t量法\n'+'\n'.join(f'08\t{pg}\t{col}\t{n}\t{s:.1f}\t{r}\t{",".join(map(str,o))}\t页图墨列投影：每夹注行取缝±30px内墨最少的x，减当前切缝x' for s,r,n,pg,col,o in res)+'\n')
print(len(res),[(pg,col,round(s,1),r) for s,r,n,pg,col,o in res[:8]],'中位',round(st.median(s for s,*_ in res),1))
