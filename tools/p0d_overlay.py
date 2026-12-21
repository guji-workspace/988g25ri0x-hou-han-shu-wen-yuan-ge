import json,sys
from PIL import Image,ImageDraw
def draw(v,pg,col,src,out):
    im0=Image.open(f'data_full/{v}/{pg}.png').convert('RGB'); W,H=im0.size
    res=[]
    for mode in (0,1):
        d=json.load(open(f'{src}/{v}_{mode}/p{pg:04d}.json'))['cells']['columns']
        c=next(x for x in d if x['col']==col)
        res.append([[(W-p[0],p[1]) for p in x['quad_page']] for x in c['cells']])   # quad_page 是翻转坐标，图像 x=W−x
    xs=[p[0] for r in res for qq in r for p in qq]; ys=[p[1] for r in res for qq in r for p in qq]
    x0,x1=int(min(xs))-40,int(max(xs))+40; y0,y1=int(min(ys))-30,int(max(ys))+30
    ims=[]
    for r,color in zip(res,((255,0,0),(0,160,0))):
        im=im0.copy(); dr=ImageDraw.Draw(im)
        for qq in r: dr.polygon(qq,outline=color,width=3)
        ims.append(im.crop((max(0,x0),max(0,y0),min(W,x1),min(H,y1))))
    o=Image.new('RGB',(sum(i.width for i in ims)+20,ims[0].height),'white'); o.paste(ims[0],(0,0)); o.paste(ims[1],(ims[0].width+20,0)); o.save(out); print(out,o.size,[len(r) for r in res])
if __name__=='__main__':
    draw(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5])
