# -*- coding: utf-8 -*-
"""
博士论文《面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究》实验结果图统一重绘脚本
=====================================================================================
数据来源：论文初稿（2026-07-12版）正文表格实测数值，逐表核对，未添加任何推测数据。
  - fig_7_3  : 表4-4 / 表7-3   内容检测模型总体性能对比
  - fig_7_2  : 表4-5 / 表7-4   CTMC-Net 消融实验
  - fig_7_4  : 表7-5           不同边丢弃率下结构模型鲁棒性（F1）
  - fig_7_5  : 表7-6           不同标注比例下训练策略对比（F1）
  - fig_7_7  : 表6-4 / 表7-9   溯源候选排序 Acc@K（TSMMD）
  - fig_7_9  : 表7-10          单维模型与三维门控融合 F1 对比
  - fig_6_3a : 表6-3 / 表7-8   TMUFD 多维特征消融（两数据集）
  - fig_4_7  : 图4-7 原始计数   CTMC-Net 混淆矩阵（验证口径待复核，见图注）
  - fig_3_5  : 表3-4 / 表7-1b  TSMMD 类别分布与数据划分

统一绘图规范：
  1) 色盲友好配色（经六项校验通过）；同一模型在所有图中保持同一颜色；
  2) 本文模型统一使用强调橙 #C7530A；
  3) 柱状图纵轴一律从 0 开始；折线图坐标范围在图注中说明；
  4) 无显著性检验结果，故一律不添加 * / ** / *** 标记；
  5) 五次随机种子日志未随稿提供，因此不绘制误差线（mean±std 待复算后由本脚本
     的 yerr 参数补入，接口已预留）；
  6) 输出 300dpi PNG 与矢量 PDF；图号与图题由 Word 题注管理，图内不写大标题。

运行： python3 plot_thesis_figures.py   （输出至 ./png 与 ./pdf）
依赖： matplotlib >= 3.5；中文字体自动探测（思源黑体/微软雅黑/文泉驿正黑）。
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.ticker import MultipleLocator

# ---------------------------------------------------------------- 全局样式
def _pick_cjk_font():
    prefer = ["Source Han Sans SC", "Noto Sans CJK SC", "Microsoft YaHei",
              "SimHei", "WenQuanYi Zen Hei"]
    installed = {f.name for f in fm.fontManager.ttflist}
    for name in prefer:
        if name in installed:
            return name
    return "sans-serif"

CJK = _pick_cjk_font()
plt.rcParams.update({
    "font.family": [CJK, "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#666666",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#DDDDDD",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "font.size": 10.5,
    "axes.labelsize": 11,
    "legend.frameon": False,
    "savefig.dpi": 300,
})

# 经色盲安全校验（lightness/chroma/CVD/contrast 全部通过）的类别色序
C_GOLD   = "#9A6A00"   # 最弱基线（Text-CNN / DTC / Random / Bot-SVM）
C_BLUE   = "#4292C6"   # 次级基线（Text-BERT / GAT / dEFEND）
C_MAGEN  = "#B4588E"   # 中级基线（EANN / BiGCN / CSI）
C_GREEN  = "#00805D"   # 较强基线（MCAN / PGNN / 无预训练变体）
C_NAVY   = "#1F4E96"   # 最强基线（MFIR / BiMGCL / User-GCN）
C_OURS   = "#C7530A"   # 本文模型（CTMC-Net / TUI-CL / TMUFD / 三维融合）
C_GRAY   = "#666666"

PNG, PDF = "png", "pdf"
os.makedirs(PNG, exist_ok=True); os.makedirs(PDF, exist_ok=True)

def save(fig, name):
    fig.savefig(os.path.join(PNG, name + ".png"), bbox_inches="tight", dpi=300)
    fig.savefig(os.path.join(PDF, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)
    print("saved:", name)

# ============================================================ 图7-3（表4-4/7-3）
# 内容检测模型总体性能对比；单位：%；数据划分：TSMMD 事件级 70/15/15 测试集
def fig_7_3():
    models  = ["Text-CNN", "Text-BERT", "EANN", "MCAN", "MFIR", "CTMC-Net\n(本文)"]
    colors  = [C_GOLD, C_BLUE, C_MAGEN, C_GREEN, C_NAVY, C_OURS]
    metrics = ["Accuracy", "Precision", "Recall", "F1值"]
    data = np.array([   # 行=模型, 列=指标（%）
        [78.3, 75.1, 76.8, 75.9],
        [84.5, 82.3, 83.5, 82.9],
        [82.1, 80.5, 81.1, 80.8],
        [86.2, 84.9, 85.3, 85.1],
        [87.5, 86.1, 86.9, 86.5],
        [89.8, 88.2, 89.1, 88.6]])
    x = np.arange(len(metrics)); w = 0.13
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    for i, (m, c) in enumerate(zip(models, colors)):
        ax.bar(x + (i - 2.5) * w, data[i], width=w * 0.94, color=c,
               label=m.replace("\n", ""), zorder=3)
    for j, v in enumerate(data[-1]):   # 仅对本文模型做选择性直接标注
        ax.annotate(f"{v:.1f}", (x[j] + 2.5 * w, v), textcoords="offset points",
                    xytext=(0, 2), ha="center", fontsize=8.5, color=C_OURS)
    ax.set_ylim(0, 100); ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.set_ylabel("指标值（%）"); ax.set_xticks(x); ax.set_xticklabels(metrics)
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.01), fontsize=9)
    ax.set_xlabel("评价指标（TSMMD 测试集，虚假类 F1 口径）")
    save(fig, "fig_7_3_content_overall")

# ============================================================ 图7-2（表4-5/7-4）
def fig_7_2():
    variants = ["w/o PLM", "w/o Routing", "w/o Reconstruction", "完整模型"]
    f1  = [83.8, 86.1, 87.3, 88.6]
    drop = ["-4.8", "-2.5", "-1.3", "—"]
    colors = ["#B0B0B0", "#8F8F8F", "#6E6E6E", C_OURS]
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    bars = ax.bar(variants, f1, width=0.55, color=colors, zorder=3)
    for b, v, d in zip(bars, f1, drop):
        ax.annotate(f"{v:.1f}", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 2), textcoords="offset points",
                    ha="center", fontsize=9)
        if d != "—":
            ax.annotate(f"({d} pp)", (b.get_x() + b.get_width() / 2, v - 6),
                        ha="center", fontsize=8.5, color="white")
    ax.set_ylim(0, 100); ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.set_ylabel("F1值（%）")
    ax.set_xlabel("CTMC-Net 消融变体（括号内为相对完整模型的绝对下降，单位：个百分点）")
    save(fig, "fig_7_2_ctmc_ablation")

# ============================================================ 图7-4（表7-5）
def fig_7_4():
    drop_rate = [0, 10, 30, 50, 70]
    series = [  # (名称, F1序列, 颜色, 线型, 标记)
        ("DTC",    [0.682, 0.645, 0.581, 0.513, 0.488], C_GOLD,  "--", "s"),
        ("BiGCN",  [0.795, 0.761, 0.693, 0.612, 0.545], C_MAGEN, "--", "^"),
        ("PGNN",   [0.801, 0.772, 0.705, 0.628, 0.561], C_GREEN, "--", "D"),
        ("GAT",    [0.813, 0.780, 0.712, 0.635, 0.570], C_BLUE,  "--", "v"),
        ("TUI-CL (本文)", [0.835, 0.821, 0.795, 0.761, 0.702], C_OURS, "-", "o"),
    ]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for name, ys, c, ls, mk in series:
        ax.plot(drop_rate, ys, ls, marker=mk, ms=6, lw=2, color=c, label=name,
                zorder=3, markeredgecolor="white", markeredgewidth=0.8)
    ax.annotate("70%缺边仍保持0.702", (70, 0.702), xytext=(-118, -14),
                textcoords="offset points", fontsize=8.5, color=C_OURS)
    # 局部坐标范围（0.45–0.90），已在轴标签与论文图注中明确标注
    ax.set_ylim(0.45, 0.90); ax.set_xlim(-2, 74)
    ax.set_xticks(drop_rate); ax.set_xticklabels([f"{d}%" for d in drop_rate])
    ax.set_xlabel("传播边随机丢弃比例（模型均在完整图上训练）")
    ax.set_ylabel("F1值（局部坐标范围 0.45–0.90）")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.01), fontsize=9)
    save(fig, "fig_7_4_robustness")

# ============================================================ 图7-5（表7-6）
def fig_7_5():
    ratio = [10, 30, 50, 70, 100]
    series = [
        ("GAT（监督学习）",        [0.652, 0.721, 0.768, 0.795, 0.813], C_BLUE,  "--", "v"),
        ("TUI-CL w/o Pre-training", [0.681, 0.745, 0.783, 0.808, 0.820], C_GREEN, "--", "D"),
        ("TUI-CL 预训练—微调 (本文)", [0.785, 0.812, 0.825, 0.831, 0.835], C_OURS, "-", "o"),
    ]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for name, ys, c, ls, mk in series:
        ax.plot(ratio, ys, ls, marker=mk, ms=6, lw=2, color=c, label=name,
                zorder=3, markeredgecolor="white", markeredgewidth=0.8)
    ax.annotate("10%标注：+0.133（vs 监督GAT）", (10, 0.785), xytext=(6, 8),
                textcoords="offset points", fontsize=8.5, color=C_OURS)
    ax.set_ylim(0.60, 0.88); ax.set_xticks(ratio)
    ax.set_xticklabels([f"{r}%" for r in ratio])
    ax.set_xlabel("用于微调/监督训练的标注数据比例")
    ax.set_ylabel("F1值（局部坐标范围 0.60–0.88）")
    ax.legend(loc="lower right", fontsize=9)
    save(fig, "fig_7_5_low_label")

# ============================================================ 图7-7（表6-4/7-9）
def fig_7_7():
    K = [1, 3, 5]
    series = [
        ("Random", [0.031, 0.092, 0.154], C_GOLD,  "--", "s"),
        ("CSI",    [0.352, 0.513, 0.621], C_MAGEN, "--", "^"),
        ("TMUFD (本文)", [0.528, 0.715, 0.803], C_OURS, "-", "o"),
    ]
    fig, ax = plt.subplots(figsize=(6.0, 3.9))
    for name, ys, c, ls, mk in series:
        ax.plot(K, ys, ls, marker=mk, ms=7, lw=2, color=c, label=name, zorder=3,
                markeredgecolor="white", markeredgewidth=0.8)
        ax.annotate(f"{ys[-1]:.3f}", (K[-1], ys[-1]), xytext=(6, -3),
                    textcoords="offset points", fontsize=8.5, color=c)
    ax.set_ylim(0, 1.0); ax.set_xticks(K)
    ax.set_xticklabels(["Top-1", "Top-3", "Top-5"])
    ax.set_xlabel("候选列表深度 K（TSMMD，仅源头可见的单一真实源头事件；\n"
                  "该协议下 Acc@K 与 Recall@K 等价；输出仅表示人工复核优先级）")
    ax.set_ylabel("Acc@K（取值范围 0–1）")
    ax.legend(loc="upper left", fontsize=9)
    save(fig, "fig_7_7_topk")

# ============================================================ 图7-9（表7-10）
def fig_7_9():
    names  = ["MFIR\n(最强内容基线)", "TUI-CL\n(结构)", "TMUFD\n(用户)",
              "CTMC-Net\n(内容)", "三维门控融合\n(本文)"]
    f1     = [0.865, 0.835, 0.845, 0.886, 0.921]
    colors = [C_NAVY, "#D08A54", "#D08A54", "#D08A54", C_OURS]
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    bars = ax.bar(names, f1, width=0.56, color=colors, zorder=3)
    for b, v in zip(bars, f1):
        ax.annotate(f"{v:.3f}", (b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 2), textcoords="offset points", ha="center",
                    fontsize=9)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("F1值（TSMMD 测试集）")
    ax.set_xlabel("单维模型与三维校准后门控融合（同一事件级划分、同一评价脚本；\n"
                  "融合增益的互补纠错解释仍待错误集合交叉统计确认）")
    save(fig, "fig_7_9_fusion")

# ============================================================ 图6-3a（表6-3/7-8）
# 采用各变体 F1 绝对值（0–1），下降幅度以“个百分点”统一口径标注
def fig_6_3a():
    variants = ["完整模型", "w/o 静态画像", "w/o 动态行为", "w/o 社交结构", "w/o 层次注意力"]
    tw15  = [0.923, 0.901, 0.885, 0.892, 0.898]
    tsmmd = [0.845, 0.762, 0.798, 0.781, 0.819]
    x = np.arange(len(variants)); w = 0.36
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    b1 = ax.bar(x - w / 2, tw15,  width=w * 0.94, color=C_NAVY, label="Twitter15", zorder=3)
    b2 = ax.bar(x + w / 2, tsmmd, width=w * 0.94, color=C_OURS, label="TSMMD", zorder=3)
    for bars, vals, base in ((b1, tw15, 0.923), (b2, tsmmd, 0.845)):
        for b, v in zip(bars, vals):
            lab = f"{v:.3f}" if v == base else f"-{(base - v) * 100:.1f}pp"
            ax.annotate(lab, (b.get_x() + b.get_width() / 2, v), xytext=(0, 2),
                        textcoords="offset points", ha="center", fontsize=8)
    ax.set_ylim(0, 1.0); ax.set_ylabel("F1值")
    ax.set_xticks(x); ax.set_xticklabels(variants, fontsize=9.5)
    ax.set_xlabel("TMUFD 特征维度消融（柱上标注为相对完整模型的绝对下降，单位：个百分点）")
    ax.legend(loc="lower center", ncol=2, bbox_to_anchor=(0.5, 1.01), fontsize=9)
    save(fig, "fig_6_3a_tmufd_ablation")

# ============================================================ 图4-7（混淆矩阵）
# 原始计数取自初稿图4-7：TN=519, FP=38, FN=34, TP=284（N=875）。
# 注意：该计数与表7-1b测试集正类数（317）相差1例，且复算 Accuracy=0.918/F1=0.888
# 与主表（0.898/0.886）不一致——图注中已标记“待复核”，复核前不得与主表并引。
def fig_4_7():
    cm = np.array([[519, 38], [34, 284]])   # 行=真实（真/假），列=预测（真/假）
    row_sum = cm.sum(axis=1, keepdims=True)
    norm = cm / row_sum
    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    ax.grid(False)
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    for i in range(2):
        for j in range(2):
            color = "white" if norm[i, j] > 0.6 else "#1A1A1A"
            ax.text(j, i, f"{cm[i, j]}\n({norm[i, j] * 100:.1f}%)",
                    ha="center", va="center", fontsize=11, color=color)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["预测：真实", "预测：虚假"])
    ax.set_yticklabels(["真实标签：\n真实", "真实标签：\n虚假"])
    ax.set_xlabel("N=875；括号内为按行归一化比例\n（计数口径与主表不一致，待原始预测日志复核）")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("按真实类别归一化比例", fontsize=9)
    save(fig, "fig_4_7_confusion")

# ============================================================ 图3-5（表3-4/7-1b）
def fig_3_5():
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.4))
    # (a) 类别分布
    ax = axes[0]
    cats = ["虚假信息", "真实信息"]
    nums = [2117, 3715]
    bars = ax.bar(cats, nums, width=0.5, color=[C_OURS, C_NAVY], zorder=3)
    for b, v in zip(bars, nums):
        ax.annotate(f"{v:,}（{v / 5832 * 100:.1f}%）",
                    (b.get_x() + b.get_width() / 2, v), xytext=(0, 3),
                    textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylim(0, 4400); ax.set_ylabel("样本数（条）")
    ax.set_xlabel("(a) 类别分布（共5,832条高置信样本）")
    # (b) 数据划分
    ax = axes[1]
    splits = ["训练集", "验证集", "测试集"]
    nums2 = [4082, 875, 875]
    colors2 = ["#5E80B8", "#8FA8CC", "#C3D0E3"]
    bars = ax.bar(splits, nums2, width=0.5, color=colors2, zorder=3)
    for b, v in zip(bars, nums2):
        ax.annotate(f"{v:,}（{v / 5832 * 100:.0f}%）",
                    (b.get_x() + b.get_width() / 2, v), xytext=(0, 3),
                    textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylim(0, 4400); ax.set_ylabel("样本数（条）")
    ax.set_xlabel("(b) 事件级 70%/15%/15% 划分")
    save(fig, "fig_3_5_dataset")

if __name__ == "__main__":
    fig_7_3(); fig_7_2(); fig_7_4(); fig_7_5(); fig_7_7()
    fig_7_9(); fig_6_3a(); fig_4_7(); fig_3_5()
    print("全部图件已输出至 ./png（300dpi）与 ./pdf（矢量）")
