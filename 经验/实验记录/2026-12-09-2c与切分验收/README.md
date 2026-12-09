# 12-09 切分验收抽查页 + 2c 少见字待审页（待出）
- 切分验收：col_check 页，从四册 5811 列（正文 2981、小注 2830）按层随机抽 150 列（正文 100／小注 50，种子 1209），脚本 tools/mk_colcheck.py，样本单 colcheck_sample.json。Artifact「后汉书 切分验收抽查（150列）」。用户点完后按 Wilson 下界写 `guji pipeline seg hardgate <册> --record`（口径见 guji-agent 新书切分验收口径-无金标册.md；注意本页是人点，不是 AI 盲标）。
- 2c：库内待审 L 类 404 格（cells01/02/10/25.txt，rows_all.jsonl 带分层：快审105、高把握50、低把握110、难认字96、对位可疑24；另 llm 19 格不上页）。出页被切分硬闸挡住（缺证据），验收点完记证据后即可 `guji review-pages build char_grid/char_card`（items 由 rows_all.jsonl 转，见 经验/开书经验.md 说明）。
