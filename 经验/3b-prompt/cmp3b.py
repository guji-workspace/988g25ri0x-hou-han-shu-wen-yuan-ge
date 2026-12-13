import json,re,sys,glob,collections
HAN=re.compile(r'[㐀-鿿\U00020000-\U0003ffff□○〇豈-﫿]')
def parse(t):
    t=re.sub(r'^【[^】]*】','',t,flags=re.M)
    ents=[];out=[];punct=set();n=0
    i=0
    while i<len(t):
        if t[i]=='⟦':
            j=t.index('⟧',i);ty,nm=t[i+1:j].split(':',1);s=n
            n+=len(HAN.findall(nm));ents.append((ty,s,n));i=j+1;continue
        ch=t[i]
        if HAN.match(ch): n+=1
        elif ch not in '\n⟦⟧': punct.add((n,ch))
        i+=1
    return {p for p,_ in [((a,b),0) for a,b in punct]},set(ents)
def f1(a,b):
    if not a and not b: return 1,0,0,0
    tp=len(a&b);p=tp/len(a) if a else 0;r=tp/len(b) if b else 0
    return (2*p*r/(p+r) if p+r else 0),tp,len(a),len(b)
P=[0,0,0];E=[0,0,0];rows=[]
for c in sorted(glob.glob('3b*/S*.C.json')):
    a=c.replace('.C.json','.A.json')
    ta=json.load(open(a))['text'];tc=json.load(open(c))['text']
    pa,ea=parse(ta);pc,ec=parse(tc)
    fp=f1(pa,pc);fe=f1(ea,ec)
    for k,x in zip((0,1,2),fp[1:]):P[k]+=x
    for k,x in zip((0,1,2),fe[1:]):E[k]+=x
    rows.append((c,round(fp[0],2),round(fe[0],2)))
    print(c,round(fp[0],3),round(fe[0],3),flush=True)
def tf(x): p=x[0]/x[1];r=x[0]/x[2];return round(2*p*r/(p+r),3)
print('合计 标点 F1',tf(P),P,'专名 F1',tf(E),E)
