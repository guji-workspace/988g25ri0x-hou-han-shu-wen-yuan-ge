# 后汉书 GM3a 输入清单（12-12 PST）

## 现状
- 32 册均已出粗校 v0.1，book-text dev 已推（35a701bd85，章号按册号、juan 已校），u 账 32 册已建并推中心库，未上站。
- 待审合计 **7450 格 / 1,172,721 格 = 0.64%**（分布见 经验/实验记录/2026-12-12-@17重放收轮数字表.md，各册 91–529，册30 最多 529）。
- 主要类别：seg_defect 1655、ref_ocr_diff 886、group_demoted 742、lib_unrecognized 580、hard_pair 486、variant_pair 438、ref_lacuna 396、seg_page_unaligned 339、ref_gap 298、lib_missing 273、group_abstain 263、ref_final_diff 194。
- 其中「算法再处理」（切分类）1577 格 / 129 页，已按用户口径归留人审（--force），明细见 经验/实验记录/2026-12-12-v01判停摸底.md。

## GM3a 需要的输入
1. 各册 main 包标签（`guji products pack list <册>`，现行 cv0.10.62-c4-g-e3b0c4-job…；见 /home/user/work 不进仓，标签可由 `guji products pack list` 查）。
2. book-text 里后汉书章（dev，988g25ri0x/default/NN.char.json，含 u）；u 账在中心库 feedback/uid/NN.jsonl。
3. 各册待审清单：`reports/<册>/_v01/cells.tsv`（本书仓工作区 launch prepare 生成，未入库；GM 可按册重跑 `guji launch prepare <册> --label <包> --gate-only` 得到）。
4. 配置/权限：中心库读写（db pull/push）、book-text dev 推送权限、`wenyuange@17` 组配置、glyphlib-wyg-v1 组库；参校本（殆知阁 hhs_wyg_daizhige.txt）已在册配置 references。
5. 已知口径：切分类格不在 GM3a 范围（留 CV2 PATCH 后重放）；AI 看图判字路不用；两路文意盲读只作线索不放行。

## 未做（出口检查 close-check）
册27 粗校档试跑：本机缺全量产物与第五步产物，4 项未过（1a 产物新鲜—沙箱无本地产物；8b 字形库 edition 已 `set-edition` 修；12 缺 Step9 的 27.md；15 缺 pagemeta）。32 册全量 close-check 需在有完整产物的机器上跑，建议由任务库/执行机批量做。
