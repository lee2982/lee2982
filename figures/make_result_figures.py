# -*- coding: utf-8 -*-
"""生成论文全部结果图（Python/matplotlib，统一学位论文风格）。

数据来源说明（学术诚信约束）：
  本脚本中的全部数值均逐项取自论文初稿正文表格所记录的单次点估计——
  表4-5、表4-7、表5-4、表5-5、表6-2、表6-3、表6-4、表7-6，以及初稿
  图5-4/图5-5 所绘制并在正文中核验过的鲁棒性与标注比例读数
  （TUI-CL：完整图 F1=0.835，50%缺边 0.761，70%缺边 0.702；10%标注 0.785）。
  脚本不生成任何未在初稿中出现的实测数值，不添加无重复实验支持的
  误差条、置信区间或显著性标记。
"""
import numpy as np
import matplotlib.pyplot as plt
from thesis_style import METRIC_COLORS, OURS, BASE, GRAY, source_note, annotate_bars
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT, exist_ok=True)


# =====================================================================
# 图4-5 内容检测总体性能对比（表4-5）
# =====================================================================
def fig4_5():
    models = ["Text-CNN", "Text-BERT", "EANN", "MCAN", "MFIR", "CTMC-Net\n(本文)"]
    data = {  # 表4-5
        "Accuracy":  [78.3, 84.5, 82.1, 86.2, 87.5, 89.8],
        "Precision": [75.1, 82.3, 80.5, 84.9, 86.1, 88.2],
        "Recall":    [76.8, 83.5, 81.1, 85.3, 86.9, 89.1],
        "F1":        [75.9, 82.9, 80.8, 85.1, 86.5, 88.6],
    }
    x = np.arange(len(models))
    w = 0.2
    fig, ax = plt.subplots(figsize=(9.0, 6.4))
    for i, (m, v) in enumerate(data.items()):
        bars = ax.bar(x + (i - 1.5) * w, v, w, label=m,
                      color=METRIC_COLORS[m], edgecolor="white", linewidth=0.5)
        if m == "F1":
            annotate_bars(ax, bars, fontsize=8.5)
    ax.set_xticks(x, models)
    ax.set_ylabel("指标值（%）")
    ax.set_ylim(70, 93)
    ax.legend(ncol=4, loc="upper left", frameon=False)
    ax.set_axisbelow(True)
    source_note(fig, "数据源：表4-5；同一事件级划分下的单次点估计；纵轴自70%起，比较请以数值标注为准。")
    fig.savefig(f"{OUT}/fig4-5_内容检测总体性能对比.png")
    plt.close(fig)


# =====================================================================
# 图4-6 CTMC-Net 消融实验（表4-7）
# =====================================================================
def fig4_6():
    variants = ["w/o PLM", "w/o Routing", "w/o Reconstruction", "CTMC-Net\n(完整模型)"]
    f1 = [83.8, 86.1, 87.3, 88.6]          # 表4-7
    delta = ["-4.8", "-2.5", "-1.3", "—"]
    colors = [BASE[0], BASE[1], BASE[2], OURS]
    fig, ax = plt.subplots(figsize=(8.8, 4.9))
    bars = ax.bar(variants, f1, 0.52, color=colors, edgecolor="white")
    for b, v, d in zip(bars, f1, delta):
        ax.annotate(f"{v:.1f}", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=10.5, color="#333333")
        if d != "—":
            ax.annotate(f"({d})", (b.get_x() + b.get_width() / 2, v - 2.2),
                        ha="center", fontsize=9.5, color="white")
    ax.set_ylabel("虚假类F1值（%）")
    ax.set_ylim(78, 91)
    source_note(fig, "数据源：表4-7；同一划分下的单次F1点估计，括号内为相对完整模型的下降（个百分点）；纵轴自78%起。")
    fig.savefig(f"{OUT}/fig4-6_CTMC-Net消融实验.png")
    plt.close(fig)


# =====================================================================
# 图5-4 传播边随机缺失下的鲁棒性（初稿图5-4读数；TUI-CL三点经正文核验）
# =====================================================================
def fig5_4():
    ratios = [0, 10, 30, 50, 70]
    series = {  # 与初稿图5-4一致；TUI-CL 的 0/50/70 三点与正文数值一致
        "TUI-CL (本文)": [0.835, 0.820, 0.795, 0.761, 0.702],
        "GAT":           [0.800, 0.780, 0.712, 0.635, 0.570],
        "PGNN":          [0.801, 0.772, 0.703, 0.622, 0.556],
        "BiGCN":         [0.795, 0.760, 0.692, 0.610, 0.545],
        "DTC":           [0.685, 0.645, 0.581, 0.515, 0.490],
    }
    styles = {
        "TUI-CL (本文)": dict(color=OURS, marker="P", lw=2.6, ms=9, zorder=5),
        "GAT":           dict(color="#2E8B72", marker="D", lw=1.8, ms=7, ls=":"),
        "PGNN":          dict(color="#D278A8", marker="^", lw=1.8, ms=7, ls="-."),
        "BiGCN":         dict(color="#74B4DC", marker="s", lw=1.8, ms=7, ls="--"),
        "DTC":           dict(color=GRAY, marker="o", lw=1.8, ms=7),
    }
    fig, ax = plt.subplots(figsize=(9.6, 4.95))
    for name, v in series.items():
        ax.plot(ratios, v, label=name,
                markerfacecolor="white", markeredgewidth=1.8, **styles[name])
    ax.set_xticks(ratios, [f"{r}%" for r in ratios])
    ax.set_xlabel("传播边随机丢弃率")
    ax.set_ylabel("F1值")
    ax.set_ylim(0.0, 1.0)
    ax.legend(ncol=3, loc="lower left", frameon=False)
    source_note(fig, "数据源：初稿图5-4与第5.6.3节正文数值；受控随机缺边的单次点估计；不代表时间截断或跨平台断裂条件。")
    fig.savefig(f"{OUT}/fig5-4_结构不完整性鲁棒性.png")
    plt.close(fig)


# =====================================================================
# 图5-5 不同标注比例下的训练策略对比（初稿图5-5读数；10%点与正文核验）
# =====================================================================
def fig5_5():
    ratios = [10, 30, 50, 70, 100]
    series = {
        "TUI-CL（预训练—微调）":    [0.785, 0.810, 0.820, 0.825, 0.835],
        "TUI-CL w/o Pre-training": [0.680, 0.750, 0.790, 0.805, 0.820],
        "GAT（监督学习）":          [0.650, 0.720, 0.770, 0.795, 0.810],
    }
    styles = {
        "TUI-CL（预训练—微调）":    dict(color=OURS, marker="^", lw=2.6, ms=9, ls="-.", zorder=5),
        "TUI-CL w/o Pre-training": dict(color="#9E86C8", marker="s", lw=1.9, ms=8, ls="--"),
        "GAT（监督学习）":          dict(color="#159A80", marker="o", lw=2.0, ms=8),
    }
    fig, ax = plt.subplots(figsize=(9.6, 4.95))
    for name, v in series.items():
        ax.plot(ratios, v, label=name,
                markerfacecolor="white", markeredgewidth=1.8, **styles[name])
    ax.set_xticks(ratios, [f"{r}%" for r in ratios])
    ax.set_xlabel("标注数据比例")
    ax.set_ylabel("F1值")
    ax.set_ylim(0.0, 1.0)
    ax.legend(ncol=3, loc="lower right", frameon=False)
    source_note(fig, "数据源：初稿图5-5与第5.6.3节正文数值；单次点估计；各比例的重复抽样方差和置信区间未提供，纵轴固定0—1。")
    fig.savefig(f"{OUT}/fig5-5_标注比例训练策略对比.png")
    plt.close(fig)


# =====================================================================
# 图5-6（新增）跨数据集总体性能对比（表5-4，F1）
# =====================================================================
def fig5_6():
    datasets = ["Twitter15", "Twitter16", "Weibo", "TSMMD"]
    series = {  # 表5-4 中的 F1（%）
        "DTC":      [41.5, 43.2, 59.8, 66.5],
        "RvNN":     [69.8, 71.2, 79.8, 74.9],
        "PPC-RNN":  [82.1, 84.2, 86.2, 77.8],
        "Bi-GCN":   [87.2, 88.3, 90.1, 79.5],
        "PGNN":     [88.1, 89.1, 90.8, 80.1],
        "BiMGCL":   [90.3, 91.2, 92.4, 81.7],
        "TUI-CL (本文)": [92.1, 92.9, 93.8, 83.5],
    }
    colors = [GRAY, "#C8B273", "#9E86C8", "#74B4DC", "#D278A8", "#67A9A1", OURS]
    x = np.arange(len(datasets))
    n = len(series)
    w = 0.8 / n
    fig, ax = plt.subplots(figsize=(9.6, 5.3))
    for i, ((name, v), c) in enumerate(zip(series.items(), colors)):
        ax.bar(x + (i - (n - 1) / 2) * w, v, w, label=name,
               color=c, edgecolor="white", linewidth=0.4)
    ax.set_xticks(x, datasets)
    ax.set_ylabel("F1值（%）")
    ax.set_ylim(35, 100)
    ax.legend(ncol=4, loc="upper center", frameon=False, bbox_to_anchor=(0.5, 1.14))
    source_note(fig, "数据源：表5-4；各数据集统一划分下的单次F1点估计；公开数据集仅作外部参照，主线结论以TSMMD为准；纵轴自35%起。")
    fig.savefig(f"{OUT}/fig5-6_跨数据集性能对比.png")
    plt.close(fig)


# =====================================================================
# 图6-4 可疑传播者辨识性能对比（表6-2，TSMMD 与 Twitter15）
# =====================================================================
def fig6_4():
    groups = {
        "Twitter15": [("SVM-TS", 0.813), ("dEFEND", 0.856), ("User-GCN", 0.871), ("TMUFD (本文)", 0.923)],
        "TSMMD":     [("Bot-SVM", 0.734), ("CSI", 0.789), ("dEFEND", 0.802), ("TMUFD (本文)", 0.845)],
    }
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.9), sharey=True)
    for ax, (ds, items) in zip(axes, groups.items()):
        names = [n for n, _ in items]
        vals = [v for _, v in items]
        colors = [BASE[i] for i in range(len(items) - 1)] + [OURS]
        bars = ax.bar(names, vals, 0.55, color=colors, edgecolor="white")
        for b, v in zip(bars, vals):
            ax.annotate(f"{v:.3f}", (b.get_x() + b.get_width() / 2, v),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=9.5, color="#333333")
        ax.set_title(ds)
        ax.set_ylim(0.6, 1.0)
        ax.tick_params(axis="x", rotation=18)
    axes[0].set_ylabel("F1值")
    source_note(fig, "数据源：表6-2；可疑传播者辨识任务的单次F1点估计；纵轴自0.6起；不构成对用户现实身份或责任的判断。")
    fig.savefig(f"{OUT}/fig6-4_可疑传播者辨识性能对比.png")
    plt.close(fig)


# =====================================================================
# 图6-5 TMUFD 多维特征消融（表6-3）
# =====================================================================
def fig6_5():
    variants = ["w/o 静态特征", "w/o 动态特征", "w/o 社交结构", "w/o 层次化注意力", "TMUFD\n(完整模型)"]
    t15   = [0.901, 0.885, 0.892, 0.898, 0.923]
    tsmmd = [0.762, 0.798, 0.781, 0.819, 0.845]
    x = np.arange(len(variants))
    w = 0.36
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    b1 = ax.bar(x - w / 2, t15, w, label="Twitter15", color="#74B4DC", edgecolor="white")
    b2 = ax.bar(x + w / 2, tsmmd, w, label="TSMMD", color=OURS, edgecolor="white")
    for bars in (b1, b2):
        for b in bars:
            ax.annotate(f"{b.get_height():.3f}",
                        (b.get_x() + b.get_width() / 2, b.get_height()),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=8.8, color="#333333")
    ax.set_xticks(x, variants)
    ax.set_ylabel("F1值")
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=False, loc="lower right")
    source_note(fig, "数据源：表6-3；单次F1点估计，纵轴0—1；两数据集下降模式不同，原因归因需特征可用率与重复实验支持。")
    fig.savefig(f"{OUT}/fig6-5_TMUFD多维特征消融.png")
    plt.close(fig)


# =====================================================================
# 图6-6 源头候选排序 Acc@K（表6-4）
# =====================================================================
def fig6_6():
    ks = [1, 3, 5]
    t15 = {
        "Random": [0.052, 0.151, 0.248],
        "CAMI":   [0.356, 0.589, 0.712],
        "TUI-CL": [0.412, 0.653, 0.785],
        "TMUFD (本文)": [0.521, 0.782, 0.891],
    }
    tsmmd = {
        "Random": [0.031, 0.092, 0.154],
        "CSI":    [0.352, 0.513, 0.621],
        "TMUFD (本文)": [0.528, 0.715, 0.803],
    }
    styles = {
        "Random": dict(color=GRAY, marker="o", ls=":"),
        "CAMI":   dict(color="#9E86C8", marker="s", ls="--"),
        "CSI":    dict(color="#9E86C8", marker="s", ls="--"),
        "TUI-CL": dict(color="#74B4DC", marker="D", ls="-."),
        "TMUFD (本文)": dict(color=OURS, marker="^", lw=2.6, ms=9, zorder=5),
    }
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.9), sharey=True)
    for ax, (ds, series) in zip(axes, [("Twitter15", t15), ("TSMMD", tsmmd)]):
        for name, v in series.items():
            st = dict(lw=2.0, ms=8); st.update(styles[name])
            ax.plot(ks, v, label=name, markerfacecolor="white",
                    markeredgewidth=1.8, **st)
        ax.set_xticks(ks, [f"Top-{k}" for k in ks])
        ax.set_title(ds)
        ax.set_xlabel("K")
        ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    axes[0].set_ylabel("Acc@K")
    axes[0].set_ylim(0.0, 1.0)
    source_note(fig, "数据源：表6-4；source-visible事件中的单次点估计；仅表示人工复核候选优先级，不构成现实责任认定。")
    fig.savefig(f"{OUT}/fig6-6_源头候选排序AccK.png")
    plt.close(fig)


# =====================================================================
# 图7-3 三维融合与单维证据 F1 对比（表7-6）
# =====================================================================
def fig7_3():
    names = ["TUI-CL\n(结构)", "TMUFD\n(用户)", "CTMC-Net\n(内容)", "校准后门控融合\n(内容+结构+用户)"]
    f1 = [0.835, 0.845, 0.886, 0.921]
    colors = ["#74B4DC", "#9E86C8", "#67A9A1", OURS]
    fig, ax = plt.subplots(figsize=(9.0, 4.95))
    bars = ax.bar(names, f1, 0.5, color=colors, edgecolor="white")
    for b, v in zip(bars, f1):
        ax.annotate(f"{v:.3f}", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=11, color="#333333")
    ax.set_ylabel("F1值")
    ax.set_ylim(0.0, 1.0)
    ax.axhline(0.886, color="#67A9A1", lw=1.0, ls="--", alpha=0.6)
    ax.annotate("单维最优 0.886", xy=(0.08, 0.893), fontsize=9.5, color="#4A8078")
    source_note(fig, "数据源：表7-6；单次点估计，纵轴0—1；融合与单维差值不构成统计显著性或三维互补贡献的量化证明。")
    fig.savefig(f"{OUT}/fig7-3_三维融合性能对比.png")
    plt.close(fig)


# =====================================================================
# 图3-X（新增备选）TSMMD 数据集统计概览（表4-3/表7-1）
# =====================================================================
def fig3_x():
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.9))
    # (a) 类别分布
    ax = axes[0]
    bars = ax.bar(["虚假信息", "真实信息"], [2117, 3715], 0.5,
                  color=[OURS, "#74B4DC"], edgecolor="white")
    for b, v, p in zip(bars, [2117, 3715], ["36.3%", "63.7%"]):
        ax.annotate(f"{v}\n({p})", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=10, color="#333333")
    ax.set_ylim(0, 4600)
    ax.set_ylabel("样本数")
    ax.set_title("(a) 类别分布")
    # (b) 数据划分
    ax = axes[1]
    bars = ax.bar(["训练集", "验证集", "测试集"], [4082, 875, 875], 0.5,
                  color=["#67A9A1", "#C8B273", "#9E86C8"], edgecolor="white")
    for b, v in zip(bars, [4082, 875, 875]):
        ax.annotate(str(v), (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=10, color="#333333")
    ax.set_ylim(0, 4600)
    ax.set_title("(b) 事件级70%/15%/15%划分")
    # (c) 传播深度/广度
    ax = axes[2]
    x = np.arange(2)
    w = 0.36
    ax.bar(x - w / 2, [5.6, 34.2], w, label="虚假信息", color=OURS, edgecolor="white")
    ax.bar(x + w / 2, [3.2, 18.5], w, label="真实信息", color="#74B4DC", edgecolor="white")
    ax.set_xticks(x, ["平均传播深度", "平均传播广度"])
    ax.set_title("(c) 传播结构差异")
    ax.legend(frameon=False, fontsize=9.5)
    source_note(fig, "数据源：表4-3与表7-1；帖子级与样本划分统计；事件数口径以划分索引复算为准（见第3.8节）。", y=-0.05)
    fig.savefig(f"{OUT}/fig3-x_TSMMD数据集统计.png")
    plt.close(fig)


if __name__ == "__main__":
    for f in [fig4_5, fig4_6, fig5_4, fig5_5, fig5_6, fig6_4, fig6_5, fig6_6, fig7_3, fig3_x]:
        f()
        print("done:", f.__name__)
