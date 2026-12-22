#!/usr/bin/env python3
"""比对两路盲判与放行字：python3 p1_wenyi_cmp.py <工作目录> → <工作目录>/bad.tsv（两路一致且≠放行字的格；人审时再看上下文，
专名（如「文王至于日中」「段干木」）与固定读法的误判要剔）。另打印统计：已筛 N、两路一致同字、分歧、疑似错放。"""
import json, sys
wd = sys.argv[1]
ctx = json.load(open(wd + '/ctx.json')); ctx = ctx if isinstance(ctx, list) else ctx.get('cells', ctx)
A = {x['idx']: x for x in json.load(open(wd + '/outA.json'))}; B = {x['idx']: x for x in json.load(open(wd + '/outB.json'))}
n = agree = split = 0; bad = []
for k, c in enumerate(ctx):
    a, b = A[k], B[k]; n += 1
    if a['char'] == b['char']:
        if a['char'] == c['machine']: agree += 1
        else: bad.append((c['cell'], c['machine'], a['char'], a['conf'], b['conf'], c['L'][-8:] + '【' + c['machine'] + '】' + c['R'][:8]))
    else: split += 1
with open(wd + '/bad.tsv', 'w', encoding='utf-8') as f:
    for r in bad: f.write('\t'.join(r) + '\n')
print(f'已筛 {n}，两路一致同字 {agree}，分歧 {split}，疑似错放 {len(bad)}')
for r in bad: print(r)
