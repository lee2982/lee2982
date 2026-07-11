# -*- coding: utf-8 -*-
"""
博士论文《面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究》结果图重绘脚本。
数据来源：论文表 3-4 / 4-4 / 4-5 / 5-3 / 7-5 / 7-6 / 6-2(7-7) / 6-3(7-8) / 6-4(7-9) / 7-10 及图 4-7 计数。
风格：学术出版风格（matplotlib），300 dpi，PNG+PDF 双输出；
      分类色序固定（蓝/黄/青/红/紫），本文模型统一使用蓝色并加数值直接标注。
运行：python3 plot_results.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- 全局样式 ----------
for f in ["/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"]:
    if os.path.exists(f):
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.sans-serif": ["WenQuanYi Zen Hei", "DejaVu Sans"],
    "font.family": "sans-serif",
    "axes.unicode_minus": False,
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "axes.edgecolor": "#52514e",
    "axes.labelcolor": "#0b0b0b",
    "xtick.color": "#52514e",
    "ytick.color": "#52514e",
    "axes.grid": True,
    "grid.color": "#e4e3df",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "legend.frameon": False,
    "font.size": 10.5,
})
# 固定分类色序（已通过 CVD/对比度校验；低对比槽位配直接数值标签）
C = ["#2a78d6", "#eda100", "#1baf7a", "#e34948", "#4a3aa7"]
GRAY = "#9a988f"

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)

def bar_label(ax, rects, fmt="{:.1f}", dy=0.6, fs=8.5):
    for r in rects:
        ax.annotate(fmt.format(r.get_height()),
                    (r.get_x() + r.get_width() / 2, r.get_height()),
                    xytext=(0, dy), textcoords="offset points",
                    ha="center", va="bottom", fontsize=fs, color="#0b0b0b")

# ================= 图 A：TSMMD 数据集分布（对应图 3-5 / 图 7-1） =================
fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
ax = axes[0]
cats = ["虚假信息", "真实信息"]
vals = [2117, 3715]
rects = ax.bar(cats, vals, width=0.52, color=[C[3], C[0]], edgecolor="none")
bar_label(ax, rects, fmt="{:.0f}")
ax.set_ylabel("样本数（条）")
ax.set_ylim(0, 4300)
ax.set_title("(a) 类别数量分布（N=5,832）", fontsize=10.5)
ax.grid(axis="x", visible=False)
ax = axes[1]
splits = ["训练集", "验证集", "测试集"]
sv = [4082, 875, 875]
rects = ax.bar(splits, sv, width=0.52, color=C[0], edgecolor="none")
bar_label(ax, rects, fmt="{:.0f}")
ax.set_ylim(0, 4600)
ax.set_title("(b) 事件级 70%/15%/15% 划分", fontsize=10.5)
ax.grid(axis="x", visible=False)
fig.suptitle("TSMMD 数据集类别分布与划分（数据：表 3-4、表 7-1b）", y=1.04, fontsize=11.5)
save(fig, "figA_TSMMD数据分布")

# ================= 图 B：内容检测总体性能对比（表 4-4 / 表 7-3） =================
models = ["Text-CNN", "Text-BERT", "EANN", "MCAN", "MFIR", "CTMC-Net\n(本文)"]
acc = [78.3, 84.5, 82.1, 86.2, 87.5, 89.8]
pre = [75.1, 82.3, 80.5, 84.9, 86.1, 88.2]
rec = [76.8, 83.5, 81.1, 85.3, 86.9, 89.1]
f1  = [75.9, 82.9, 80.8, 85.1, 86.5, 88.6]
x = np.arange(len(models)); w = 0.19
fig, ax = plt.subplots(figsize=(8.4, 4.0))
series = [("准确率", acc, C[0]), ("精确率", pre, C[1]), ("召回率", rec, C[2]), ("F1 值", f1, C[3])]
for i, (lab, v, col) in enumerate(series):
    r = ax.bar(x + (i - 1.5) * (w + 0.012), v, w, label=lab, color=col, edgecolor="none")
    if lab == "F1 值":
        bar_label(ax, r)
ax.set_xticks(x, models)
ax.set_ylabel("指标值（%）")
ax.set_ylim(60, 95)
ax.grid(axis="x", visible=False)
ax.legend(ncol=4, loc="upper left", fontsize=9.5)
ax.set_title("CTMC-Net 与内容检测基线在 TSMMD 测试集上的性能对比（数据：表 4-4；仅 F1 直接标注）")
save(fig, "figB_内容检测总体对比")

# ================= 图 C：CTMC-Net 消融（表 4-5 / 表 7-4） =================
variants = ["w/o PLM", "w/o Routing", "w/o Reconstruction", "完整模型"]
vf1 = [83.8, 86.1, 87.3, 88.6]
delta = ["-4.8", "-2.5", "-1.3", "—"]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
colors = [GRAY, GRAY, GRAY, C[0]]
rects = ax.barh(variants, vf1, height=0.52, color=colors, edgecolor="none")
for r, d, v in zip(rects, delta, vf1):
    ax.annotate(f"{v:.1f}（{d}）" if d != "—" else f"{v:.1f}",
                (r.get_width(), r.get_y() + r.get_height() / 2),
                xytext=(4, 0), textcoords="offset points", va="center", fontsize=9)
ax.set_xlim(80, 90.5)
ax.set_xlabel("F1 值（%）")
ax.grid(axis="y", visible=False)
ax.set_title("CTMC-Net 消融实验：各组件移除后的 F1 变化（数据：表 4-5，括号内为百分点降幅）")
save(fig, "figC_CTMCNet消融")

# ================= 图 D：CTMC-Net 混淆矩阵（图 4-7 计数） =================
cm = np.array([[519, 38], [34, 284]])
fig, ax = plt.subplots(figsize=(4.6, 3.9))
ax.grid(visible=False)
im = ax.imshow(cm, cmap="Blues", vmin=0)
ax.set_xticks([0, 1], ["预测：真实", "预测：虚假"])
ax.set_yticks([0, 1], ["实际：真实", "实际：虚假"])
for i in range(2):
    for j in range(2):
        share = cm[i, j] / cm.sum()
        ax.text(j, i, f"{cm[i, j]}\n({share:.1%})", ha="center", va="center",
                fontsize=11, color="white" if cm[i, j] > 260 else "#0b0b0b")
ax.set_title("CTMC-Net 在 TSMMD 测试集上的混淆矩阵\n（N=875；Accuracy=0.918，F1=0.888）", fontsize=10.5)
for s in ax.spines.values():
    s.set_visible(False)
save(fig, "figD_混淆矩阵")

# ================= 图 E：TUI-CL 跨数据集 F1（表 5-3） =================
ds = ["Twitter15", "Twitter16", "Weibo", "TSMMD"]
rows = [("DTC", [41.5, 43.2, 59.8, 66.5], GRAY, "o"),
        ("PPC-RNN", [82.1, 84.2, 86.2, 77.8], C[1], "s"),
        ("Bi-GCN", [87.2, 88.3, 90.1, 79.5], C[2], "^"),
        ("BiMGCL", [90.3, 91.2, 92.4, 81.7], C[4], "D"),
        ("TUI-CL (本文)", [92.1, 92.9, 93.8, 83.5], C[0], "o")]
x = np.arange(len(ds))
fig, ax = plt.subplots(figsize=(7.6, 4.0))
for lab, v, col, mk in rows:
    lw = 2.2 if "本文" in lab else 1.6
    ax.plot(x, v, marker=mk, ms=6, lw=lw, color=col, label=lab,
            markerfacecolor=col, markeredgecolor="white", markeredgewidth=1.2)
for xi, vi in zip(x, rows[-1][1]):
    ax.annotate(f"{vi:.1f}", (xi, vi), xytext=(0, 7), textcoords="offset points",
                ha="center", fontsize=9, color="#0b0b0b")
ax.set_xticks(x, ds)
ax.set_ylabel("F1 值（%）")
ax.set_ylim(35, 100)
ax.grid(axis="x", visible=False)
ax.legend(ncol=3, loc="lower left", fontsize=9.5)
ax.set_title("结构分析模型在四个数据集上的 F1 对比（数据：表 5-3；TSMMD 绝对值较低反映结构证据可观测性上限）")
save(fig, "figE_TUICL跨数据集")

# ================= 图 F：缺边鲁棒性（表 7-5） =================
drop = [0, 10, 30, 50, 70]
rob = [("DTC", [0.682, 0.645, 0.581, 0.513, 0.488], GRAY, "o"),
       ("BiGCN", [0.795, 0.761, 0.693, 0.612, 0.545], C[2], "^"),
       ("PGNN", [0.801, 0.772, 0.705, 0.628, 0.561], C[1], "s"),
       ("GAT", [0.813, 0.780, 0.712, 0.635, 0.570], C[4], "D"),
       ("TUI-CL (本文)", [0.835, 0.821, 0.795, 0.761, 0.702], C[0], "o")]
fig, ax = plt.subplots(figsize=(7.2, 4.1))
for lab, v, col, mk in rob:
    lw = 2.2 if "本文" in lab else 1.6
    ax.plot(drop, v, marker=mk, ms=6, lw=lw, color=col, label=lab,
            markerfacecolor=col, markeredgecolor="white", markeredgewidth=1.2)
ax.annotate("50% 缺边：TUI-CL 降 0.074\nGAT 降 0.178", xy=(50, 0.761), xytext=(29, 0.60),
            fontsize=9, color="#0b0b0b",
            arrowprops=dict(arrowstyle="-", color="#52514e", lw=0.8))
ax.set_xticks(drop, [f"{d}%" for d in drop])
ax.set_xlabel("传播边随机缺失比例")
ax.set_ylabel("F1 值")
ax.set_ylim(0.40, 0.90)
ax.grid(axis="x", visible=False)
ax.legend(ncol=3, loc="lower left", fontsize=9.5)
ax.set_title("传播结构缺失条件下的鲁棒性对比（数据：表 7-5；纵轴自 0.40 起，图注已说明）")
save(fig, "figF_缺边鲁棒性")

# ================= 图 G：低标注比例（表 7-6） =================
ratio = [10, 30, 50, 70, 100]
low = [("GAT（监督学习）", [0.652, 0.721, 0.768, 0.795, 0.813], GRAY, "D"),
       ("TUI-CL w/o Pre-training", [0.681, 0.745, 0.783, 0.808, 0.820], C[1], "s"),
       ("TUI-CL（预训练—微调）", [0.785, 0.812, 0.825, 0.831, 0.835], C[0], "o")]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for lab, v, col, mk in low:
    lw = 2.2 if "预训练—微调" in lab else 1.6
    ax.plot(ratio, v, marker=mk, ms=6, lw=lw, color=col, label=lab,
            markerfacecolor=col, markeredgecolor="white", markeredgewidth=1.2)
ax.annotate("10% 标注下领先 0.133", xy=(10, 0.785), xytext=(21, 0.70),
            fontsize=9, arrowprops=dict(arrowstyle="-", color="#52514e", lw=0.8))
ax.set_xticks(ratio, [f"{r}%" for r in ratio])
ax.set_xlabel("标注数据比例")
ax.set_ylabel("F1 值")
ax.set_ylim(0.60, 0.87)
ax.grid(axis="x", visible=False)
ax.legend(loc="lower right", fontsize=9.5)
ax.set_title("不同标注比例下各训练策略的 F1 变化（数据：表 7-6）")
save(fig, "figG_低标注比例")

# ================= 图 H：TMUFD 传播者识别（表 6-2 / 表 7-7，TSMMD） =================
um = ["Bot-SVM", "CSI", "dEFEND", "TMUFD\n(本文)"]
uacc = [0.751, 0.802, 0.815, 0.853]
upre = [0.728, 0.785, 0.798, 0.841]
urec = [0.741, 0.793, 0.807, 0.849]
uf1  = [0.734, 0.789, 0.802, 0.845]
x = np.arange(len(um)); w = 0.19
fig, ax = plt.subplots(figsize=(7.4, 3.9))
for i, (lab, v, col) in enumerate([("Accuracy", uacc, C[0]), ("Precision", upre, C[1]),
                                    ("Recall", urec, C[2]), ("F1", uf1, C[3])]):
    r = ax.bar(x + (i - 1.5) * (w + 0.012), v, w, label=lab, color=col, edgecolor="none")
    if lab == "F1":
        bar_label(ax, r, fmt="{:.3f}")
ax.set_xticks(x, um)
ax.set_ylabel("指标值")
ax.set_ylim(0.60, 0.92)
ax.grid(axis="x", visible=False)
ax.legend(ncol=4, loc="upper left", fontsize=9.5)
ax.set_title("恶意可疑传播者识别性能对比（TSMMD；数据：表 6-2 / 表 7-7，仅 F1 直接标注）")
save(fig, "figH_传播者识别")

# ================= 图 I：TMUFD 多维特征消融（表 6-3 / 表 7-8） =================
vlabels = ["完整模型", "w/o 层次化注意力", "w/o 动态特征", "w/o 社交结构", "w/o 静态特征"]
tw15 = [0.923, 0.898, 0.885, 0.892, 0.901]
tsm  = [0.845, 0.819, 0.798, 0.781, 0.762]
y = np.arange(len(vlabels)); h = 0.34
fig, ax = plt.subplots(figsize=(7.2, 3.9))
r1 = ax.barh(y + h / 2 + 0.012, tw15, h, label="Twitter15", color=C[1], edgecolor="none")
r2 = ax.barh(y - h / 2 - 0.012, tsm, h, label="TSMMD", color=C[0], edgecolor="none")
for r in list(r1) + list(r2):
    ax.annotate(f"{r.get_width():.3f}", (r.get_width(), r.get_y() + r.get_height() / 2),
                xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5)
ax.set_yticks(y, vlabels)
ax.invert_yaxis()
ax.set_xlim(0.70, 0.98)
ax.set_xlabel("F1 值")
ax.grid(axis="y", visible=False)
ax.legend(loc="lower right", fontsize=9.5)
ax.set_title("TMUFD 多维特征消融（数据：表 6-3；两数据集消融排序差异反映行为可观测粒度约束）")
save(fig, "figI_TMUFD消融")

# ================= 图 J：候选排序 Top-K（表 6-4 / 表 7-9，TSMMD） =================
ks = ["Top-1", "Top-3", "Top-5"]
rand = [0.031, 0.092, 0.154]
csi  = [0.352, 0.513, 0.621]
tmu  = [0.528, 0.715, 0.803]
x = np.arange(3); w = 0.24
fig, ax = plt.subplots(figsize=(6.8, 3.9))
for i, (lab, v, col) in enumerate([("Random", rand, GRAY), ("CSI", csi, C[1]), ("TMUFD (本文)", tmu, C[0])]):
    r = ax.bar(x + (i - 1) * (w + 0.015), v, w, label=lab, color=col, edgecolor="none")
    bar_label(ax, r, fmt="{:.3f}")
ax.set_xticks(x, ks)
ax.set_ylabel("Acc@K（源头可见事件）")
ax.set_ylim(0, 0.95)
ax.grid(axis="x", visible=False)
ax.legend(loc="upper left", fontsize=9.5)
ax.set_title("可疑源头候选排序性能（TSMMD；数据：表 6-4 / 表 7-9）\n结果仅表示人工复核候选优先级，不构成现实责任认定依据", fontsize=10)
save(fig, "figJ_候选排序TopK")

# ================= 图 K：综合框架 F1 对比（表 7-10 / 图 7-9） =================
fm_ = ["MFIR\n(最强基线)", "TUI-CL\n(结构)", "TMUFD\n(用户)", "CTMC-Net\n(内容)", "三维门控融合\n(本文框架)"]
ff = [0.865, 0.835, 0.845, 0.886, 0.921]
fig, ax = plt.subplots(figsize=(7.0, 3.9))
cols = [GRAY, C[2], C[1], C[4], C[0]]
rects = ax.bar(fm_, ff, width=0.52, color=cols, edgecolor="none")
bar_label(ax, rects, fmt="{:.3f}")
ax.axhline(0.886, color="#52514e", lw=0.8, ls=(0, (4, 3)))
ax.annotate("最强单维模型 0.886", xy=(0.02, 0.888), xycoords=("axes fraction", "data"),
            fontsize=8.5, color="#52514e")
ax.set_ylabel("F1 值")
ax.set_ylim(0.75, 0.96)
ax.grid(axis="x", visible=False)
ax.set_title("单维模型与三维门控融合框架的 F1 对比（TSMMD 测试集；数据：表 7-10）")
save(fig, "figK_综合框架对比")

print("全部图形已输出至", OUT)
