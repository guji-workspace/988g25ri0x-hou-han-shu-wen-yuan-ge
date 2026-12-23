import sys,json,os,re,collections
sys.path.insert(0,'/home/user/guji-manager')
v=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]
os.environ['GUJI_WORKSPACE']='/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge'
from guji_manager.cell_ref import _ledger
led=_ledger(v); cur=led.current()
d=json.load(open(f'/tmp/bt/{v}.json'))
tx={pg['page']:{c['col']:len(c['cells']) for c in pg['columns']} for pg in d['pages']}
lc=collections.defaultdict(lambda:collections.defaultdict(int))
for k in cur:
    m=re.match(r'^[^:]+:(-?\d+):(-?\d+):',k)
    if m: lc[int(m.group(1))][int(m.group(2))]+=1
for p in pages:
    try:
        rs=json.load(open(f'/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge/products/{v}/row_segment/p{p:04d}.json'))['cells']['columns']
        pk={c['col']:len(c['cells']) for c in rs}
    except Exception as e: pk=str(e)[:30]
    print(f'{v}:{p}\n  书文 {dict(sorted(tx.get(p,{}).items()))} 共{sum(tx.get(p,{}).values())}\n  账   {dict(sorted(lc[p].items()))} 共{sum(lc[p].values())}\n  主包 {pk} 共{sum(pk.values()) if isinstance(pk,dict) else ""}')
