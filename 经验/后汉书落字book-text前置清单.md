# 后汉书落字进 book-text 前置清单（12-12 PST，供协调者判断是否走 G2）

定型 = 出 v0.1 + 上站 + 落 book-text。G2（首次对外上站）须用户点头；以下是书线侧实测到的前置条件。

## 现状
- 32 册均已在 main（cv0.10.62 + b40 + wenyuange@17），均未上站、未出 v0.1。
- open-guji/book-text 目前没有后汉书（只有 995ejelvk0），需先建书目录／拿 push 权限；u 账（`guji uid show 03` 显示「没有账」）未建，confirm 事件依赖 u，所以文意 L3 放行格暂不能写事件。
- `/api/pending?book=988g25ri0x&vol=03` 返回「无」。

## 步骤与需要的东西
1. book-text 检出（可写）：add_repo open-guji/book-text（push）；确认后汉书书 ID（text-id，如 003… 形）与 char.json 来源。
2. `guji uid init <册> --from-book-text <repo> --text-id <书ID>`（或 `--char <文件>`）：需要 book-text 里该书的 char.json；没有则需先由整理本建立。
3. 套书册→卷映射：workspace.yaml 的 text_layout（vol-collection-juan）要有 juan 对应，`guji launch prepare` 用 `--title --juan --chapter` 传入。
4. `guji launch -w <ws> prepare <册> --book <书ID> --label <main 包> --book-text <检出> --title … [--chapter --juan]`：依次判停→收口单→导出→book-text 加章→校验，不推任何东西，只打印中心库／R2／book-text／网站的推送命令。
5. 判停硬条件：没有「算法再处理」格（切分对位、切分缺陷、列宽出带）。
   - 实测册03（gate-only，label cv0.10.62-c4-g-e3b0c4-job24937）：待审 191 格；算法再处理 43 格 / 2 页（p7、p127，均 seg_defect）→ 现在不能出 v0.1。其他册大概率同类，需等 CV2 题名列/封面 PATCH 后的下一档重放，再逐册 gate-only 摸底。
6. 收口单分三类：放行／留人审／算法再处理；待审总体 0.64%（7450/1,172,721），需降到 0.3% 目标后再出 v0.1（用户 12-10 定）。
7. 推送与上站：中心库、R2（书影按文渊阁 1600 宽 1-bit WebP 压缩）、book-text、网站——命令由 prepare 打印；首次上站属 G2，需用户决定。

## 建议
- 先不走 G2；等 CV2 PATCH → 下一档重放 → 全 32 册 gate-only 摸底（预计只有少量册能过判停）。
- 同时请协调者安排 book-text 里建后汉书条目与 char.json，使 u 账可建、文意 L3 放行格能落事件。
