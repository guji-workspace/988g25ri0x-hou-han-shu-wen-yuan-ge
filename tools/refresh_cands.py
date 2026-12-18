# -*- coding: utf-8 -*-
"""全唐文待审格 cands 刷新（font_rerank=max, k=30）：补丁 3c.rank_cell 后调 guji CLI。用法：python fr_run.py <cli 参数…>"""
import sys, numpy as np
import os as _os
BOOK=_os.environ.get('FR_BOOK','995ejelvk0')  # 书 id（缺省全唐文；换书设 FR_BOOK）
from open_guji_cv.steps import glyph_candidate as GC
import os
K, FONTS = int(os.environ.get('FR_K','60')), ""
MODE=os.environ.get('FR_MODE','fontscore')
_orig_rank = GC.rank_cell
_orig_mv = GC.model_version
_state = {"q": None, "files": None}
_orig_load = GC._load
def _wrap_load():
    L = _orig_load()
    if not getattr(L["cnn"], "_fr", False):
        eb = L["cnn"].embed
        def embed(imgs):
            q = eb(imgs); _state["q"] = q; return q
        L["cnn"].embed = embed; L["cnn"]._fr = True
    return L
def _load():
    return _wrap_load()
def rank_cell(sims, chars, index, family, *a, **kw):
    L = GC._PACK
    s = np.asarray(sims)
    if _state["files"] is None: _state["files"] = GC.font_files(FONTS)
    q = _state["q"][0]
    s2 = GC.font_rerank_sims(L, q, s, K, _state["files"])    # v0.11.9：前 K 名分取 max(自己余弦, 逐字体最大)
    return _orig_rank(s2, chars, index, family, *a, **kw)
GC._load = _load
GC.rank_cell = rank_cell
GC.model_version = lambda: _orig_mv() + f" font=max(k{K})"
import pickle, subprocess
CACHE=os.environ.get('FR_CACHE','/home/user/work/fe_cache.pkl')
if os.path.exists(CACHE):
    try: GC._FONT_EMB.update(pickle.load(open(CACHE,'rb')))
    except Exception: pass
_n=[0]
_o=GC._char_font_embs
def _cf(L,ch,files):
    r=_o(L,ch,files); _n[0]+=1
    if _n[0]%3000==0: _save()
    return r
def _save():
    tmp=CACHE+'.tmp'; pickle.dump(dict(GC._FONT_EMB),open(tmp,'wb')); os.replace(tmp,CACHE)
GC._char_font_embs=_cf
from open_guji_cv.cli_v2 import main
if sys.argv[1]=='batch':
    done=open('/home/user/work/fr2_done.txt').read().split() if os.path.exists('/home/user/work/fr2_done.txt') else []
    for v in sys.argv[2:]:
        if v in done: continue
        W=_os.environ.get('GUJI_WORKSPACE','/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge'); env=dict(os.environ)
        sh=lambda *a: subprocess.run(list(a),env=env,capture_output=True,text=True)
        sh('rm','-rf',f'{W}/products/{v}',f'{W}/data_full/{v}')
        ok=sh('guji','products','pack','fetch',v,'-w',W).returncode==0 and sh('guji','source','pull',v,'-w',W).returncode==0
        if not ok: print(v,'FAIL fetch',flush=True); continue
        cj=f'/home/user/work/c2_{v}.json'
        if main(['audit','cands',v,'-w',W,'--chapter',v,'--cards-out',cj]): print(v,'FAIL audit',flush=True); continue
        _save()
        if sh('guji','pending','cands',v,'--cards',cj,'--text-id',BOOK,'--chapter',v,'-w',W).returncode: print(v,'FAIL pending',flush=True); continue
        if sh('guji','db','sync','-w',W,'--only',f'feedback/lists/pending/{BOOK}/{v}.items.jsonl').returncode: print(v,'FAIL sync',flush=True); continue
        open('/home/user/work/fr2_done.txt','a').write(v+'\n'); print(v,'done',flush=True)
        sh('rm','-rf',f'{W}/products/{v}',f'{W}/data_full/{v}',cj)
    _save(); sys.exit(0)
sys.exit(main(sys.argv[1:]))
