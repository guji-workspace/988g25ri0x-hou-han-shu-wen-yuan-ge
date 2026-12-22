#!/usr/bin/env python3
"""book-text 两版 <册>.char.json 逐格对比（只读）：python3 p1_booktext_diff.py <旧.json> <新.json> [--ctx 5]
用 git show <commit>^:Book/i/0/x/<书id前缀…>/default/<册>.char.json 取旧新版。分类：□→字、字→□、字→字（逐条列上下文）、
删格／增格（逐条列上下文，疑「换包增删格」把未放行的单画字（一、二）替成邻格重复字）。三书通用（路径按书不同）。"""
import json, sys, collections
ctx = int(sys.argv[sys.argv.index('--ctx') + 1]) if '--ctx' in sys.argv else 5
def load(f):
    d = json.load(open(f)); out = []
    for p in d['pages']:
        for col in p['columns']:
            for c in col['cells']: out.append((c['u'], c['c'], p.get('page'), col.get('col')))
    return out
A, B = load(sys.argv[1]), load(sys.argv[2])
ia = {x[0]: i for i, x in enumerate(A)}; ib = {x[0]: i for i, x in enumerate(B)}
txt = lambda L, i: ''.join(x[1] for x in L[max(0, i - ctx):i + ctx + 1])
chg = [(u, A[ia[u]][1], B[ib[u]][1]) for u in ia if u in ib and A[ia[u]][1] != B[ib[u]][1]]
k = collections.Counter('□→字' if o == '□' else '字→□' if n == '□' else '字→字' for _, o, n in chg)
print(f'旧 {len(A)} 格、新 {len(B)} 格；改字 {len(chg)} {dict(k)}；删 {len(set(ia)-set(ib))}；增 {len(set(ib)-set(ia))}')
for u, o, n in chg:
    if o != '□' : print('字→', u, o, '→', n, B[ib[u]][2:], txt(B, ib[u]))
for u in sorted(set(ia) - set(ib)): print('删格', u, A[ia[u]][1], A[ia[u]][2:], txt(A, ia[u]))
for u in sorted(set(ib) - set(ia)): print('增格', u, B[ib[u]][1], B[ib[u]][2:], txt(B, ib[u]))
