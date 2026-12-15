# 框型四项并入整册重放（12-15）

配置：`frame_declared{top:2,bottom:2}`（原有）、分册 `outer_gap`（册 yaml，取各册 border_detect 外框偏移绝对值的中位数，同 cv `measure_book_outer_gap` 口径，32 册与自测差 ≤3px）、`column_warp.top_layers:1`、`column_end.strip_layers{top:1,bottom:1}`（书层）。cv v0.11.7，从 border_detect 起整册重放，change 名 `allbook-frame4-g19d`。

## A/B（册 24/21/18 对 main 包逐页比）
列数变化页 0；格数变化页 4/5/0；框线数值变化主要是外框缺失页由 outer_gap 补出。叠框图见 `叠框对照图/A-B抽查-*.png`（上：旧，下：新；红=字格，绿=空白格；坐标按 W−x 画）。

## 轮检 gate「回退」列的处置
gate 在 02/03/05/08/09/11/13/14/16/18/19/21 等册挡了 1–5 列。逐列对比新旧包：格数相同、整列上下位移 20–50px、格线仍贴字的，判为框型补偿后的正常位移（抽看图见 `叠框对照图/gate回退列-*.png`，每对左旧右新）；真问题（16:132:7、21:57:7 格线偏短，11:203:2、08:3:6 格数±1）留在切分未定清单由人审。记因标 main，各册落册时 `--why` 已写。
## 坑
- roundcheck 报「N 列没有列图」：触发项是 `outer_gap`（对照包 manifest 记 outer_gap={} → 冷缓存重渲列图抛 StaleRenderError，被吞成无列图）。CV2 在 cv dev 4436953e 修了（剥层<2 时 outer_gap 不拦），roundcheck 的 `--cv` 用该 40 位；正式版本号出后换。
- 同一册的包可能有 `-a2` 后缀标签（重排后），roundcheck/promote 要用实际存在的（取 `结果 pack` 最后一行）。
- 本机磁盘配额用满会让 `guji db sync` 报 database or disk is full，先清 /tmp 里自己的临时包。
