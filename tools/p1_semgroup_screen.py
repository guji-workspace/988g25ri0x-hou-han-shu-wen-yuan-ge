#!/usr/bin/env python3
"""P1 三书共用：文意组字「靠库首位／整理本让位放行」的格筛查（match_ref_tie_gap、align_ref.lib_gate_near 错放，CV3 12-22 文意判 三国志 16:107:2:9 千→干）。

背景：组层 wenyuange@25 的 match_ref_tie_gap=0.003、align_ref.lib_gate_near=true 在库 cov 饱和、两个形近字抢首位时让整理本字／库首位放行。
对文意组（groups.wenyi：己已巳、日曰、未末、千干、戍戌、汨汩、冑胄）这是错的——要按上下文判（cv ae2ee44 已堵，但 P1 钉的 cv 0.12.3 不含它）。

判法（只读产物 char_decide＋glyph_match，不连库，不看图）：
  放行格（admit）、provenance=match、channel∈{match_ref, match_replace, ref_lib, split_ref}、放行字∈文意组，
  且 glyph_match 候选里该组的两个字并列（|cov 差|≤0.003＝match_ref_tie_gap）——库首位只是噪声，靠整理本让位放行；
  组裁决（evidence.group）的 pick＝放行字的不列（文意已替它做主）。
  分档：A＝放行字≠库首位（整理本把首位翻了，最可疑）；B＝放行字＝库首位但并列（整理本只是附和）。
  已有 human／iron／witness3／context／group_flow 放行的不列。
输出 TSV：册 格id 放行字 库首位 候选(前3) channel cov ctx_margin 组裁决 左文 右文 分档。
用法：p1_semgroup_screen.py <产物根/册> [<产物根/册> …] [--out x.tsv] [--cards pending命令文件]
  --cards：同时写出 `guji pending add <册> <格…> --recheck …` 的命令行（只列 A 档；B 档人看再决定）。
只出清单，不改库；退回待审要另外执行（需先 guji pending cands 补候选，再 db sync）。
"""
import glob, json, os, re, sys, collections
GROUPS = {"jys": "己已巳", "ry": "日曰", "wm": "未末", "qg": "千干", "wushu": "戍戌", "p:汨汩": "汨汩", "zhou": "冑胄"}
CH = {"match_ref", "match_replace", "ref_lib", "split_ref"}
def which(ch):
    for k, v in GROUPS.items():
        if ch in v: return k, v
    return None, None
def main(argv):
    out = None; cards = None; roots = []
    it = iter(argv)
    for a in it:
        if a == "--out": out = next(it)
        elif a == "--cards": cards = next(it)
        else: roots.append(a)
    rows = []; tot = collections.Counter()
    def gm_cands(path):
        m = {}
        try: d = json.load(open(path))["glyph_match"]
        except Exception: return m
        for col in d.get("columns", []):
            for c in col.get("cells", col.get("chars", [])):
                if c.get("id") and c.get("candidates"): m[c["id"]] = c["candidates"]
        return m
    for root in roots:
        vol = os.path.basename(root.rstrip("/"))
        for f in sorted(glob.glob(root + "/char_decide/p*.json")):
            cm = gm_cands(f.replace("/char_decide/", "/glyph_match/"))
            for col in json.load(open(f))["char_decide"]["columns"]:
                for c in col["chars"]:
                    if not c.get("admit") or c.get("provenance") != "match" or c.get("channel") not in CH: continue
                    g, mem = which(c["char"])
                    if not g: continue
                    tot[vol] += 1
                    ev = c.get("evidence") or {}; grp = ev.get("group") or {}
                    if grp.get("pick") == c["char"]: continue          # 文意（上下文）选的就是放行字：不列
                    L = R = ""
                    for t in grp.get("solvers") or []:
                        a = t.get("ask") or {}
                        if a.get("l"): L, R = a["l"][-8:], a.get("r", "")[:8]; break
                    cov = ev.get("cov"); m = ev.get("ctx_margin")
                    cands = cm.get(c["id"]) or []
                    inm = [x for x in cands if x[0] in mem]
                    if len(inm) < 2 or abs(inm[0][1] - inm[1][1]) > 0.003: continue      # 没并列：不是 tie_gap／lib_gate_near 场景
                    top = cands[0][0]
                    tier = "A" if c["char"] != top else "B"
                    rows.append([vol, c["id"], c["char"], top, "".join(x[0] for x in cands[:3]), c["channel"], cov, m, f"{grp.get('decision')}/{grp.get('pick')}", L, R, tier])
    hdr = ["册", "格id", "放行字", "库首位", "候选前3", "channel", "cov", "ctx_margin", "组裁决", "左文", "右文", "分档"]
    lines = ["\t".join(hdr)] + ["\t".join("" if x is None else str(x) for x in r) for r in rows]
    (open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n") if out else print("\n".join(lines)))
    sa = collections.Counter(r[0] for r in rows if r[11] == "A"); sb = collections.Counter(r[0] for r in rows if r[11] == "B")
    print(f"# 文意组放行格（match 通道）{sum(tot.values())}，疑似 {len(rows)}（A 档 {sum(sa.values())}、B 档 {sum(sb.values())}）；按册 A：{dict(sa)} B：{dict(sb)}", file=sys.stderr)
    if cards:
        with open(cards, "w", encoding="utf-8") as fh:
            byv = collections.defaultdict(list)
            for r in rows:
                if r[11] == "A": byv[r[0]].append(r[1])
            for v, ids in byv.items():
                fh.write(f"guji pending add {v} {' '.join(ids)} --recheck --note \"P1 文意组靠库首位/整理本放行（match_ref_tie_gap/lib_gate_near），单格退回\" --apply -w .\n")
if __name__ == "__main__":
    main(sys.argv[1:])
