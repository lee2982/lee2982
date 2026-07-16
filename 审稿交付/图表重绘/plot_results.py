# -*- coding: utf-8 -*-
"""
博士论文《面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究》
实验结果图 Python 重绘脚本
================================================================
数据来源：论文初稿 20260715 各主结果表（表号见每图 SOURCE 注释）。
本脚本严格遵循以下规范：
  * 仅使用论文表格中的真实数值，未复算的 std/CI/p 值一律不绘制误差条或显著性标记；
  * 柱状图纵轴一律从 0 开始，不截断放大差异；
  * 同一模型（CTMC-Net / TUI-CL / TMUFD）在各图中使用固定颜色；
  * 采用色盲友好配色（基于 Okabe–Ito 调色板）；
  * 图内不设大标题，图题由 Word 题注承担（符合论文排版要求）；
  * 缺失数据点（如 TUI-CL 10%/30% 缺边、Top-K 的 MRR）以文字标注"待补"，不插值、不外推。
运行：python plot_results.py   （输出 PNG@300dpi 与矢量 PDF 至 ./output/）
依赖：matplotlib（若无中文字体请安装 fonts-wqy-zenhei 或改 FONT 变量）
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------- 全局样式
OUT = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUT, exist_ok=True)

# 中文字体（优先文泉驿正黑；如系统装有思源黑体/微软雅黑可替换 FONT）
FONT = "WenQuanYi Zen Hei"
try:
    font_manager.findfont(FONT, fallback_to_default=False)
    plt.rcParams["font.sans-serif"] = [FONT, "DejaVu Sans"]
except Exception:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    print("[warn] 未找到中文字体，中文标签可能显示为方块，请安装 fonts-wqy-zenhei")
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 11
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["figure.dpi"] = 300

# 色盲友好调色板（Okabe-Ito）+ 论文视觉规范强调橙
C = {
    "gray":   "#6B7C93",   # 蓝灰（普通基线）
    "blue":   "#2F5597",   # 深蓝（较强基线）
    "sky":    "#56B4E9",
    "green":  "#009E73",
    "orange": "#E67E22",   # 强调橙（本文模型）
    "vermil": "#D55E00",
    "purple": "#8E6FAF",
    "yellow": "#F0E442",
}
# 本文三模型 + 融合的固定配色（跨图一致）
MODEL_COLOR = {
    "CTMC-Net": C["orange"], "TUI-CL": C["green"], "TMUFD": C["blue"],
    "门控融合": C["vermil"], "本文模型": C["orange"],
}
BASE_GRAY = C["gray"]
METRIC_COLORS = [C["gray"], C["blue"], C["sky"], C["orange"]]  # Acc/P/R/F1

NOTE = "单次点估计；mean±std、95%CI 与配对显著性检验待复算（不绘误差条/显著性标记）"

def finalize(fig, ax, name, note, legend_top=False, nlines=2):
    """在坐标区下方预留空白放置数据来源脚注，避免与坐标轴标签重叠。"""
    bottom = 0.18 + 0.05 * nlines
    fig.subplots_adjust(left=0.12, right=0.97,
                        top=0.86 if legend_top else 0.94,
                        bottom=bottom)
    fig.text(0.02, 0.03, note, fontsize=7.5, color="#555", ha="left", va="bottom")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"))
    plt.close(fig)
    print("saved:", name)

def barlabels(ax, bars, fmt="{:.1f}", dy=0.4, fs=8):
    for b in bars:
        h = b.get_height()
        ax.annotate(fmt.format(h), (b.get_x()+b.get_width()/2, h),
                    ha="center", va="bottom", fontsize=fs, xytext=(0, 1),
                    textcoords="offset points")

# ================================================================ 图4-5
# SOURCE: 表4-5 不同模型在 TSMMD 上的性能对比（单位 %）
def fig_4_5():
    models = ["Text-CNN", "Text-BERT", "EANN", "MCAN", "MFIR", "CTMC-Net"]
    acc = [78.3, 84.5, 82.1, 86.2, 87.5, 89.8]
    pre = [75.1, 82.3, 80.5, 84.9, 86.1, 88.2]
    rec = [76.8, 83.5, 81.1, 85.3, 86.9, 89.1]
    f1  = [75.9, 82.9, 80.8, 85.1, 86.5, 88.6]
    import numpy as np
    x = np.arange(len(models)); w = 0.2
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    for i, (vals, lab) in enumerate(zip([acc, pre, rec, f1],
                                        ["准确率", "精确率", "召回率", "F1值"])):
        ax.bar(x + (i-1.5)*w, vals, w, label=lab, color=METRIC_COLORS[i],
               edgecolor="white", linewidth=0.4)
    ax.set_ylim(0, 100)
    ax.set_ylabel("性能指标（%）")
    ax.set_xlabel("模型")
    ax.set_xticks(x); ax.set_xticklabels(models, rotation=12)
    ax.axvspan(4.5, 5.5, color=C["orange"], alpha=0.06)  # 高亮本文模型
    ax.legend(ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01))
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig4-5_content_overall", "数据来源：表4-5。单次点估计；mean±std、95%CI 与配对显著性检验待复算\n（未绘误差条/显著性标记）。", legend_top=True, nlines=2)

# ================================================================ 图4-6
# SOURCE: 表4-7 CTMC-Net 消融（F1%），标注相对完整模型下降的个百分点
def fig_4_6():
    variants = ["w/o PLM", "w/o Routing", "w/o Reconstruction", "完整模型"]
    f1 = [83.8, 86.1, 87.3, 88.6]
    drop = [-4.8, -2.5, -1.3, 0.0]
    colors = [BASE_GRAY, BASE_GRAY, BASE_GRAY, C["orange"]]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    bars = ax.bar(variants, f1, color=colors, edgecolor="white", width=0.6)
    ax.set_ylim(0, 100); ax.set_ylabel("虚假类 F1值（%）"); ax.set_xlabel("模型变体")
    ax.axhline(88.6, ls="--", lw=0.8, color=C["orange"], alpha=0.7)
    for b, d in zip(bars, drop):
        ax.annotate(f"{b.get_height():.1f}" + (f"\n({d:+.1f} 个百分点)" if d else ""),
                    (b.get_x()+b.get_width()/2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 1),
                    textcoords="offset points")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig4-6_content_ablation", "数据来源：表4-7。单次点估计；组件贡献需等容量对照与重复实验核验，\n未绘误差条/显著性标记。", legend_top=False, nlines=2)

# ================================================================ 图5-3
# SOURCE: 表5-4 各模型在四数据集上的 F1（%），仅取代表性模型保证可读性
def fig_5_4():
    import numpy as np
    datasets = ["Twitter15", "Twitter16", "Weibo", "TSMMD"]
    series = {
        "Bi-GCN": [87.2, 88.3, 90.1, 79.5],
        "PGNN":   [88.1, 89.1, 90.8, 80.1],
        "BiMGCL": [90.3, 91.2, 92.4, 81.7],
        "TUI-CL": [92.1, 92.9, 93.8, 83.5],
    }
    colors = {"Bi-GCN": C["gray"], "PGNN": C["blue"], "BiMGCL": C["purple"],
              "TUI-CL": MODEL_COLOR["TUI-CL"]}
    x = np.arange(len(datasets)); w = 0.2
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    for i, (m, vals) in enumerate(series.items()):
        ax.bar(x + (i-1.5)*w, vals, w, label=m, color=colors[m],
               edgecolor="white", linewidth=0.4)
    ax.set_ylim(0, 100); ax.set_ylabel("F1值（%）"); ax.set_xlabel("数据集")
    ax.set_xticks(x); ax.set_xticklabels(datasets)
    ax.legend(ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01))
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig5-3_structure_overall", "数据来源：表5-4（F1列）。公开英文数据集仅作外部对照，主线结论以 TSMMD 为准；\n单次点估计，未绘误差条/显著性标记。", legend_top=False, nlines=2)

# ================================================================ 图5-4
# SOURCE: 第七章小结/正文 TUI-CL 随机缺边 F1：完整图0.835 / 50%0.761 / 70%0.702
# 注意：10%/30% 缺边点论文未提供实测值 -> 不插值、不绘制，仅文字标注"待补"
def fig_5_4_robust():
    x = [0, 50, 70]
    f1 = [0.835, 0.761, 0.702]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(x, f1, "-o", color=MODEL_COLOR["TUI-CL"], lw=1.8, ms=7, label="TUI-CL")
    for xi, yi in zip(x, f1):
        ax.annotate(f"{yi:.3f}", (xi, yi), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    ax.set_xlim(-3, 75); ax.set_ylim(0.0, 1.0)
    ax.set_xlabel("随机缺边比例（%）"); ax.set_ylabel("虚假类 F1值")
    ax.set_xticks([0, 10, 30, 50, 70])
    # 标注未提供的实测点（10%/30% 缺边论文未给出实测值 -> 不插值）
    for xm in (10, 30):
        ax.axvline(xm, ls=":", lw=0.8, color="#bbb")
    ax.annotate("10%/30% 缺边实测未提供（待补，不插值）", (20, 0.20),
                ha="center", fontsize=8, color="#999")
    ax.legend(frameon=False, loc="upper right")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig5-4_edge_robustness", "数据来源：第7章小结与5.6.3.3（仅 0/50/70% 为实测点估计）。曲线只表示对受控随机缺边的相对退化，\n不覆盖噪边/时间截断/关键节点缺失/跨平台断裂；各点重复实验方差待复算。", legend_top=False, nlines=2)

# ================================================================ 图6-4
# SOURCE: 表6-2 可疑传播者辨识（TSMMD），小数口径
def fig_6_2():
    import numpy as np
    models = ["Bot-SVM", "CSI", "dEFEND", "TMUFD"]
    acc = [0.751, 0.802, 0.815, 0.853]
    pre = [0.728, 0.785, 0.798, 0.841]
    rec = [0.741, 0.793, 0.807, 0.849]
    f1  = [0.734, 0.789, 0.802, 0.845]
    x = np.arange(len(models)); w = 0.2
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    for i, (vals, lab) in enumerate(zip([acc, pre, rec, f1],
                                        ["准确率", "精确率", "召回率", "F1值"])):
        ax.bar(x + (i-1.5)*w, vals, w, label=lab, color=METRIC_COLORS[i],
               edgecolor="white", linewidth=0.4)
    ax.set_ylim(0, 1.0); ax.set_ylabel("性能指标"); ax.set_xlabel("模型（TSMMD）")
    ax.set_xticks(x); ax.set_xticklabels(models)
    ax.axvspan(2.5, 3.5, color=C["blue"], alpha=0.06)
    ax.legend(ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01))
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig6-4_user_detection", "数据来源：表6-2（TSMMD）。分类结果不构成对用户现实身份/责任的判断；\n单次点估计，未绘误差条/显著性标记。", legend_top=True, nlines=2)

# ================================================================ 图6-5
# SOURCE: 表6-3 TMUFD 消融（F1，TSMMD），括号为相对完整模型下降的个百分点
def fig_6_5():
    variants = ["w/o 静态", "w/o 社交结构", "w/o 动态", "w/o 层次注意力", "完整模型"]
    f1 = [0.762, 0.781, 0.798, 0.819, 0.845]
    drop = [-8.3, -6.4, -4.7, -2.6, 0.0]
    colors = [BASE_GRAY]*4 + [MODEL_COLOR["TMUFD"]]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    bars = ax.bar(variants, f1, color=colors, edgecolor="white", width=0.6)
    ax.set_ylim(0, 1.0); ax.set_ylabel("F1值"); ax.set_xlabel("模型变体（TSMMD）")
    ax.axhline(0.845, ls="--", lw=0.8, color=MODEL_COLOR["TMUFD"], alpha=0.7)
    for b, d in zip(bars, drop):
        ax.annotate(f"{b.get_height():.3f}" + (f"\n({d:+.1f} 个百分点)" if d else ""),
                    (b.get_x()+b.get_width()/2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 1),
                    textcoords="offset points")
    ax.set_xticklabels(variants, rotation=10)
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig6-5_user_ablation", "数据来源：表6-3（TSMMD）。Twitter15 与 TSMMD 下降序不一致，成因待样本级错误集合分析；\n单次点估计，未绘误差条。", legend_top=False, nlines=2)

# ================================================================ 图6-6
# SOURCE: 表6-4 源头候选排序 Acc@K（TSMMD）。Recall@5=Top-5（此表口径）。MRR 未提供 -> 标注待补
def fig_6_6():
    K = [1, 3, 5]
    data = {"Random": [0.031, 0.092, 0.154],
            "CSI":    [0.352, 0.513, 0.621],
            "TMUFD":  [0.528, 0.715, 0.803]}
    colors = {"Random": "#cccccc", "CSI": C["gray"], "TMUFD": MODEL_COLOR["TMUFD"]}
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    for m, vals in data.items():
        ax.plot(K, vals, "-o", color=colors[m], lw=1.8, ms=7, label=m)
        for k, v in zip(K, vals):
            ax.annotate(f"{v:.3f}", (k, v), textcoords="offset points",
                        xytext=(0, 7), ha="center", fontsize=8)
    ax.set_xticks(K); ax.set_xlim(0.6, 5.4); ax.set_ylim(0, 1.0)
    ax.set_xlabel("K"); ax.set_ylabel("Acc@K（=源头进入前K候选的比例）")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig6-6_topk_ranking", "数据来源：表6-4（TSMMD）。Acc@K 随 K 自然非递减；MRR、Recall@K 曲线、候选集规模与源头可见率待补。\n仅表示 source-visible 事件中的人工复核优先级，不构成现实责任认定。", legend_top=False, nlines=2)

# ================================================================ 图7-3
# SOURCE: 表7-6 三单维模型 vs 校准后门控融合（F1，虚假类）
def fig_7_3():
    models = ["TUI-CL\n(结构)", "TMUFD\n(用户)", "CTMC-Net\n(内容)", "门控融合\n(三维)"]
    f1 = [0.835, 0.845, 0.886, 0.921]
    colors = [MODEL_COLOR["TUI-CL"], MODEL_COLOR["TMUFD"],
              MODEL_COLOR["CTMC-Net"], MODEL_COLOR["门控融合"]]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    bars = ax.bar(models, f1, color=colors, edgecolor="white", width=0.6)
    ax.set_ylim(0, 1.0); ax.set_ylabel("虚假类 F1值"); ax.set_xlabel("模型 / 融合策略")
    barlabels(ax, bars, fmt="{:.3f}", fs=9)
    # 标注融合 vs 内容 的差值（不写显著性）
    ax.annotate("", xy=(3, 0.921), xytext=(2, 0.886),
                arrowprops=dict(arrowstyle="->", color="#888", lw=0.8))
    ax.text(2.5, 0.945, "+3.5 个百分点\n(显著性待配对检验)", ha="center",
            fontsize=8, color="#666")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig7-3_fusion", "数据来源：表7-6。三路输出来自不同任务单位，共同事件映射/去维度消融/错误集合交叉待复算；\n融合值高于单维仅提示潜在联合收益，不能作为三维互补纠错的充分证据。", legend_top=False, nlines=2)

# ================================================================ 图5-6
# SOURCE: 表5-5 TUI-CL 消融（TSMMD 列 F1，%），标注相对完整模型下降的个百分点
def fig_5_5():
    variants = ["Random Aug.", "w/o Pre-training", "w/o Edge Inference",
                "w/o Edge Dropping", "w/o Projection Head", "TUI-CL (Full)"]
    f1 = [80.1, 80.8, 81.2, 81.9, 82.6, 83.5]
    drop = [-3.4, -2.7, -2.3, -1.6, -0.9, 0.0]
    colors = [BASE_GRAY]*5 + [MODEL_COLOR["TUI-CL"]]
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    bars = ax.bar(variants, f1, color=colors, edgecolor="white", width=0.62)
    ax.set_ylim(0, 100); ax.set_ylabel("虚假类 F1值（%）"); ax.set_xlabel("模型变体（TSMMD）")
    ax.axhline(83.5, ls="--", lw=0.8, color=MODEL_COLOR["TUI-CL"], alpha=0.7)
    for b, d in zip(bars, drop):
        ax.annotate(f"{b.get_height():.1f}" + (f"\n({d:+.1f})" if d else ""),
                    (b.get_x()+b.get_width()/2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 1),
                    textcoords="offset points")
    ax.set_xticklabels(variants, rotation=12, ha="right")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    finalize(fig, ax, "fig5-6_structure_ablation",
             "数据来源：表5-5（TSMMD 列 F1）。括号为相对完整模型下降的个百分点；\n"
             "去预训练与随机增强下降最大，组件贡献仍需等容量对照与重复实验核验。",
             legend_top=False, nlines=2)

if __name__ == "__main__":
    fig_4_5(); fig_4_6(); fig_5_4(); fig_5_4_robust(); fig_5_5()
    fig_6_2(); fig_6_5(); fig_6_6(); fig_7_3()
    print("\n全部图已输出至：", OUT)
