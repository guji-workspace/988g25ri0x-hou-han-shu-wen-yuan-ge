import re,ast
rows=[l.strip() for l in open('cmp_all.txt') if re.match(r'\d\d:\d+:\d+ ',l)]
rows+=["02:84:4 first n 钉/算 22 21 首 钉 (94, 192) 算 (40, 157) 尾 钉 (2542, 2636) 算 (2400, 2506) []",
"03:127:7 first n 钉/算 22 21 首 钉 (28, 177) 算 (222, 297) 尾 钉 (2417, 2540) 算 (2417, 2540) ['end_overrun:head:1:42']",
"03:177:7 first n 钉/算 32 32 首 钉 (0, 168) 算 (50, 168) 尾 钉 (2401, 2519) 算 (2401, 2519) ['end_overrun:head:1:48']",
"03:67:1 last n 钉/算 21 21 首 钉 (4, 124) 算 (4, 124) 尾 钉 (2382, 2555) 算 (2382, 2498) ['end_overrun:tail:21:54']"]
import collections
C=collections.Counter(); bad=[]
for r in rows:
    t=r.split()[0]; which=r.split()[1]
    if '无钉' in r:
        C['nopin']+=1; continue
    m=re.search(r"n 钉/算 (\d+) (\d+) 首 钉 \((-?\d+), (-?\d+)\) 算 \((-?\d+), (-?\d+)\) 尾 钉 \((-?\d+), (-?\d+)\) 算 \((-?\d+), (-?\d+)\) (\[.*\])",r)
    n1,n2,a,b,c,d,e,f,g,h,fl=m.groups(); n1,n2,a,b,c,d,e,f,g,h=map(int,(n1,n2,a,b,c,d,e,f,g,h)); fl=ast.literal_eval(fl)
    if which=='first': pe,ae=(a,b),(c,d)
    else: pe,ae=(e,f),(g,h)
    ok=n1==n2 and abs(pe[0]-ae[0])<=8 and abs(pe[1]-ae[1])<=8
    # head -50 pins: cell with negative y0 clipped
    clipped = n1==n2 and pe[0]<0 and ae[0]>=0 and abs(pe[1]-ae[1])<=8
    k=('ok' if ok else 'clip-neg' if clipped else 'bad')
    C[k]+=1
    flg=[x.split(':')[0]+':'+x.split(':')[1] for x in fl]
    if k!='ok': bad.append((t,which,k,pe,ae,flg))
print(C)
for b in bad: print(b)
