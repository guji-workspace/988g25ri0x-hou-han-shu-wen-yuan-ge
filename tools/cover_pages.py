import sys,re,json,glob
sys.path.insert(0,'/home/user/open-guji-cv')
import importlib
mod=importlib.import_module('open_guji_cv.impl.wenben.roster_segment')
cp='/tmp/gd/main/988g25ri0x/corpus/daizhige'; pp='/tmp/gd/main/988g25ri0x/corpus/page_pins.jsonl'
pins=[json.loads(l) for l in open(pp)]
out={}
for r in pins:
    refs=mod.page_ref_lines(cp,pp,r['book'],r['page'])
    if refs and any(re.sub(r'\s','',v or '').startswith('欽定四庫全書') for v in refs.values()):
        out.setdefault(r['book'],set()).add(r['page'])
print(json.dumps({k:sorted(v) for k,v in sorted(out.items())},ensure_ascii=False))
