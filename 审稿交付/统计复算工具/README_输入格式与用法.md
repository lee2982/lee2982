# 05 甲类 统计复算工具 — 输入格式与用法

本工具把你的**真实预测/种子日志**转成送审所需的统计量。它只做计算、不产生数据；
显著性标记 `*/**/***` 只在算出真实 p 值时出现，否则显示 `n.s.`。

## 一、快速验证（合成数据，勿写入论文）
```bash
pip install numpy scipy matplotlib        # sklearn 可选（无则内置 AUC 兜底）
python compute_stats.py --demo            # 跑通全流程 → output_stats/结果.md
python plot_with_stats.py --demo          # 带误差条/显著性的图 → output_stats/
```
demo 用合成数据，仅证明流水线可运行；其 p 值不显著、混淆矩阵故意"不一致"，用来演示诚信护栏。

## 二、真实数据目录结构
```
mydata/
├── preds/                          # 分类任务：每模型一个子目录，内含 5 个种子预测
│   ├── CTMC-Net/ seed0.csv ... seed4.csv
│   ├── MFIR/     seed0.csv ... seed4.csv
│   └── ...（其它基线、TUI-CL、TMUFD 同理）
├── fusion/                         # 三维融合与去维度消融（同一测试集）
│   ├── full.csv                    # 三维融合
│   ├── wo_content.csv              # 去内容
│   ├── wo_struct.csv               # 去结构
│   └── wo_user.csv                 # 去用户
└── ranking_TMUFD.csv               # 源头候选排序日志（可多个 ranking_*.csv）
```

### 分类预测 CSV（preds/*/seedK.csv、fusion/*.csv）
| 列名 | 含义 |
|---|---|
| `event_id` | 样本/事件唯一标识（同一测试集各文件须对齐，用于配对检验） |
| `y_true` | 真实标签，1=虚假(正类)，0=真实 |
| `y_pred` | 模型预测标签，0/1 |
| `y_score` | 预测为正类的概率（用于 PR-AUC/ROC-AUC；无则留空） |

### 排序日志 CSV（ranking_*.csv）
| 列名 | 含义 |
|---|---|
| `event_id` | 事件标识 |
| `source_visible` | 标注源头是否可见，1/0（仅可见事件计入 Acc@K/MRR） |
| `candidate_set_size` | 该事件候选集规模 |
| `true_source_rank` | 标注源头在候选列表中的名次(1起)；不在候选集内则留空 |

## 三、运行真实数据
```bash
python compute_stats.py --data ./mydata     # 五种子mean±std/配对检验/混淆矩阵/去维度/排序
python plot_with_stats.py --data ./mydata   # F1 mean±std 柱状 + 显著性标记
```

## 四、输出与对应论文位置
| 输出 | 回填到论文 | 对应问题 |
|---|---|---|
| 五种子 mean±std 表 | 表4-5/5-4/6-2 等主表（替换单次点估计） | P0-1 |
| McNemar/bootstrap/Wilcoxon + Holm 校正 p | 主表脚注与图注（*/**/*** 图注说明） | P0-1 |
| 混淆矩阵 + 反算校验 | 图4-7；若"不一致"须先核对预测文件 | P0-2 |
| 去维度消融：融合独有纠正比例、错误交叉率 | 7.3/表7-8；据此判断"互补纠错"是否成立 | P0-3 |
| Acc@K/Recall@K/MRR + 源头可见率/候选规模 | 表6-4/图6-6（补 MRR 与覆盖率） | P1-3 |

## 五、方法说明（可写入"实验设置"）
- **五种子 mean±std**：固定数据划分，仅变随机种子；std 用样本标准差(ddof=1)。
- **McNemar**：同一测试集上两模型的不一致对，精确二项检验（无正态/方差齐性假设）。
- **paired bootstrap**：对测试样本有放回重采样 B 次，给出 ΔF1 的 95%CI 与双侧 p。
- **Wilcoxon 符号秩**：跨 5 个种子的配对 F1（种子数<3 时不适用）。
- **Holm-Bonferroni**：对同一比较族的 p 值做多重比较校正。
- **图注模板**：`* p<0.05；** p<0.01；*** p<0.001（Holm-Bonferroni 校正后）；误差条为 5 种子标准差。`

## 六、诚信约束（务必遵守）
1. 只有把**真实预测文件**放入目录并运行，输出才可写入论文；demo 数据严禁使用。
2. 若混淆矩阵反算与主表不一致 → 先核对是同一测试集、同一 checkpoint 的预测，**不得手改数字**。
3. Wilcoxon 需≥3 个种子（建议≥5）；配对 bootstrap 建议 B≥10000。
4. 结论表述遵循：显著→"在 p<.0X 显著"；不显著→保留"点估计更高/方向一致"，不得夸大。
