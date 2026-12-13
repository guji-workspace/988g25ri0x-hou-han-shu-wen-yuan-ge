# uid/27、uid/30 重复主键删行留痕（12-13 WYG）
db sync 拒推：feedback/uid/27.jsonl 第360/361行、30.jsonl 第372/373行主键 uid-NN-sync-cd8b90805f81 重复且内容不同（uidsync 任务 #25278–#25285 12-12 20:12–20:29 PST 写出，其中 #25278–25282 prep 失败缺 --ws-repo，后 #25283–25285 成功）。
处理：按「后者覆盖」语义删前一行（27 第361行、30 第373行，sed 行号为 1 起）；删前全文见 uid27/30.before.jsonl，差异见 .diff。
待办：①报 EXE2/CV0 查 uidsync 为何写出内容不同的重复主键（疑重试叠写）；②b1 批（HHS-ai-confirm-20261213-b1）gold_add/crop_exclude/product_invalidate 等下游事件未 route（缺包，需 `guji products pack fetch <册>` 后 `guji events route HHS-ai-confirm-20261213-b1`）；③db sync 的 decisions 推拉报 manager/cv 版本不配（manager 缺 _cv.decision_submit_input，cv 缺 core.decision_rows），待对齐版本。
