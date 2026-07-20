# 三项 P0 实验工具包

对应《博士论文评审意见书》P0 修改要求。**脚本不生成任何伪造数据**——每个脚本都以你的真实训练/预测输出为输入，产出可直接回填论文的统计表。

| 脚本 | 解决的评审问题 | 输入 | 输出 → 回填位置 |
|---|---|---|---|
| `exp1_significance.py` | P0-1 单次点估计→多种子均值±方差+显著性 | `runs/<模型>/seed<k>.csv`（sample_id,label,pred,prob） | `summary.csv`/`pairwise.csv` → 表4-5、5-4、6-2、7-6 加 mean±std 与 p 值；图4-5/7-3 加误差条 |
| `exp2_tibetan_diagnostics.py tokens` | P0-2 藏语机制指标缺实测 | 语料 CSV + HF tokenizer 名 | 词元繁殖率/锚点碎片率/跨度保留率/截断率/切换边界保持率 → 表2-4、3.2.4 |
| `exp2_tibetan_diagnostics.py buckets` | P0-2 藏语特色分桶实验 | 预测 CSV + 元数据 CSV | `bucket_results.csv`（四桶 n/Acc/F1）→ 论文4.5节 + PPT第23页模板图 |
| `exp3_case_card.py` | P0-2 案例证据卡 | `case_input.json`（真实日志） | `case_card.md` → 论文案例分析 + PPT第24页模板；内置匿名化检查 |

## 建议执行顺序

1. **5 种子重跑**：对 CTMC-Net、TUI-CL、TMUFD、融合框架及 2–3 个最强基线，各跑 seed=0..4，
   导出逐样本预测到 `runs/`。
2. `python exp1_significance.py runs/ --pairs CTMC-Net:MFIR TUI-CL:BiGCN TMUFD:dEFEND 融合:CTMC-Net`
3. `python exp2_tibetan_diagnostics.py tokens corpus.csv --tokenizer hfl/cino-large-v2 --max-len 128`
   （对比跑一次通用多语 tokenizer，如 `bert-base-multilingual-cased`，两行数据即可写入 3.2 节对比表）
4. `python exp2_tibetan_diagnostics.py buckets preds_ctmcnet.csv meta.csv`（每个模型一次）
5. 选 1–2 个"图文错配"桶中模型判对且人工已复核的样本，整理 `case_input.json`，
   `python exp3_case_card.py case_input.json`。

## 依赖

Python 3.8+；`exp1` 建议装 scipy（无则输出 t 值自行查表）；`exp2 tokens` 需要 `transformers`。

## 注意

- 藏文否定/格助词表（`NEG`/`CASE`）按你的语料实际情况扩充；
- 分桶规则（`bucket_of`）中"图文错配"依赖元数据列 `has_image_conflict`（来自标注，不来自模型输出，避免循环论证）；
- 全部结果入稿时须在图注写明：种子数、样本数、检验方法。
