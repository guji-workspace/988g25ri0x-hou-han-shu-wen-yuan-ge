#!/usr/bin/env python3
"""P1 前移：period_prior 页级回拉保护。
period_prior 118＋tol_kinds[body] 会把「页级周期估值偏离先验超 10%」的 body 页周期拉回 118（cut_gate period_from_prior）。
考證页／卷末页的职名标题列（旧包 flags=roster、period 70/95/96）因此被改成 118 的 21 槽网格，列首多出 blank 槽、槽号整体后移一位
（后汉书 20 册 60/132/158/196 等，12-21 试点）。办法：把这些页写进册 yaml `page_kinds.juanshou`（cv：period_tol_applies 对 juanshou 页不回拉），
这样重放对这些页保持旧估值。
用法: p1_juanshou.py <册> [--write]   读本机已取的主包 products/<册>/cut_gate（先 products pack fetch <册>），只打印；--write 并入册 yaml（数据目录）
"""
import json, glob, os, re, sys, yaml
V = sys.argv[1]; W = "--write" in sys.argv
PRIOR = 118.0; TOL = 0.10
root = f"/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge/products/{V}/cut_gate"
pages = []
for f in sorted(glob.glob(f"{root}/p*.json")):
    s = json.dumps(json.load(open(f)))
    m = re.findall(r'"period": ([0-9.]+)', s); fp = re.findall(r'"period_from_prior": (\w+)', s)
    if not m or (fp and fp[0] == "true"): continue
    if abs(float(m[0]) / PRIOR - 1) > TOL: pages.append(int(os.path.basename(f)[1:5]))
print(V, "估值偏离先验>10%的页（写 juanshou）:", pages)
if W and pages:
    Y = f"/root/.guji-data/main/988g25ri0x/books/{V}.yaml"
    s = open(Y, encoding="utf-8").read(); a = yaml.safe_load(s)
    pk = a.setdefault("page_kinds", {}); old = pk.get("juanshou") or []
    new = sorted(set(old) | set(pages)); pk["juanshou"] = new
    # 保守写回：整文件重写会改格式，故仅在已有 page_kinds 块时插入，否则整块追加
    if "page_kinds:" in s and "juanshou:" not in s:
        s2 = s.replace("page_kinds:\n", "page_kinds:\n  juanshou:\n" + "".join(f"  - {p}\n" for p in new), 1)
    elif "page_kinds:" not in s:
        s2 = s.rstrip("\n") + "\npage_kinds:\n  juanshou:\n" + "".join(f"  - {p}\n" for p in new)
    else:
        print("已有 juanshou，请手工合并", new); sys.exit(0)
    assert yaml.safe_load(s2) == a, "写回后与预期不一致"
    open(Y, "w", encoding="utf-8").write(s2); print("已写", Y)
