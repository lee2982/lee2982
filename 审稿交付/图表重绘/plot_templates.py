# -*- coding: utf-8 -*-
"""
结果图【模板】脚本——用于论文中以图片形式出现、但正文/表格无数值可复算的图：
  混淆矩阵、训练收敛曲线、参数敏感性、低标注比例曲线。
================================================================
⚠ 重要：本脚本中的数据全部为占位符（PLACEHOLDER），不是论文真实数据。
   请作者用真实训练/预测日志替换标有 <<<REPLACE>>> 的数组后再出图，
   否则不得写入论文（遵守"不得编造数据"约束）。
本脚本已内置符合规范的绘图骨架：混淆矩阵标真实/预测标签与样本数、
坐标从0起、无未经检验的显著性标记、色盲友好、中文字体统一。
运行：python plot_templates.py -> 输出至 ./output_templates/（水印标注 PLACEHOLDER）
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

OUT = os.path.join(os.path.dirname(__file__), "output_templates")
os.makedirs(OUT, exist_ok=True)
FONT = "WenQuanYi Zen Hei"
try:
    font_manager.findfont(FONT, fallback_to_default=False)
    plt.rcParams["font.sans-serif"] = [FONT, "DejaVu Sans"]
except Exception:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300
ORANGE, DEEP, GREEN = "#E67E22", "#2F5597", "#009E73"

def watermark(fig):
    fig.text(0.5, 0.5, "PLACEHOLDER 占位数据", fontsize=34, color="#E0393911",
             ha="center", va="center", rotation=30, alpha=0.12, weight="bold")

def save(fig, name, note):
    fig.text(0.02, 0.015, note, fontsize=7.5, color="#a33", ha="left")
    watermark(fig)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig); print("template saved:", name)

# ---------------------------------------------------------------- 混淆矩阵模板
# 论文 P0-2：CTMC-Net 混淆矩阵与表4-5 口径冲突，须用同一预测文件重导。
# <<<REPLACE>>> 用真实预测统计的 TP/FP/TN/FN 替换（须能反算出表4-5 的 Acc/P/R/F1）
def confusion_matrix_template():
    # 行=真实标签，列=预测标签；顺序[真实信息(Neg), 虚假信息(Pos)]
    cm = np.array([[0, 0],   # <<<REPLACE>>> [TN, FP]
                   [0, 0]])  # <<<REPLACE>>> [FN, TP]
    if cm.sum() == 0:  # 占位演示（非真实）
        cm = np.array([[300, 25], [30, 220]])
    labels = ["真实信息(Neg)", "虚假信息(Pos)"]
    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(labels); ax.set_yticklabels(labels)
    ax.set_xlabel("预测标签"); ax.set_ylabel("真实标签")
    total = cm.sum()
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i,j]}\n({cm[i,j]/total*100:.1f}%)",
                    ha="center", va="center",
                    color="white" if cm[i, j] > cm.max()/2 else "#333", fontsize=11)
    fig.colorbar(im, fraction=0.046, pad=0.04)
    save(fig, "tmpl_confusion_matrix",
         "模板：<<<REPLACE>>> 用真实预测文件的 TP/FP/TN/FN 替换，须能反算表4-5；当前为占位数字。")

# ---------------------------------------------------------------- 训练收敛曲线模板
# <<<REPLACE>>> 用真实训练日志的 loss/val-F1 序列替换
def training_curve_template():
    epochs = np.arange(1, 51)
    train_loss = np.zeros_like(epochs, float)   # <<<REPLACE>>>
    val_f1 = np.zeros_like(epochs, float)        # <<<REPLACE>>>
    if not train_loss.any():                     # 占位演示
        train_loss = 1.2*np.exp(-epochs/12)+0.15
        val_f1 = 0.6+0.28*(1-np.exp(-epochs/10))
    fig, ax1 = plt.subplots(figsize=(6.6, 4.0))
    ax1.plot(epochs, train_loss, color=DEEP, label="训练损失")
    ax1.set_xlabel("训练轮数 Epoch"); ax1.set_ylabel("损失", color=DEEP)
    ax1.set_ylim(0, None)
    ax2 = ax1.twinx()
    ax2.plot(epochs, val_f1, color=ORANGE, label="验证集 F1值")
    ax2.set_ylabel("验证集 F1值", color=ORANGE); ax2.set_ylim(0, 1.0)
    save(fig, "tmpl_training_curve",
         "模板：<<<REPLACE>>> 用真实训练日志替换；多次运行建议画 mean±std 带。")

# ---------------------------------------------------------------- 参数敏感性模板
# <<<REPLACE>>> 用真实实验的参数-性能对替换；须展示合理参数范围而非仅最优点
def param_sensitivity_template():
    tau = [0.1, 0.3, 0.5, 0.7, 0.9]      # 如温度系数 τ（合理范围）
    f1 = [0.0]*len(tau)                  # <<<REPLACE>>>
    if not any(f1):                      # 占位演示
        f1 = [0.80, 0.825, 0.835, 0.828, 0.81]
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(tau, f1, "-o", color=GREEN, ms=7)
    ax.set_xlabel("温度系数 τ（示例参数，须展示完整范围）")
    ax.set_ylabel("虚假类 F1值"); ax.set_ylim(0, 1.0)
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    save(fig, "tmpl_param_sensitivity",
         "模板：<<<REPLACE>>> 展示合理参数范围与波动，勿只画最优点；多次运行加误差带。")

# ---------------------------------------------------------------- 低标注比例曲线模板
# SOURCE 参考：正文 5.6.3.4 图5-5（无表格数值）。<<<REPLACE>>> 用真实分层抽样结果替换
def low_label_template():
    ratio = [10, 30, 50, 70, 100]
    strategies = {"预训练-微调": [0]*5, "直接监督": [0]*5, "未预训练": [0]*5}  # <<<REPLACE>>>
    if not any(strategies["预训练-微调"]):  # 占位演示
        strategies = {"预训练-微调": [0.74, 0.79, 0.815, 0.828, 0.835],
                      "直接监督": [0.66, 0.74, 0.79, 0.812, 0.83],
                      "未预训练": [0.62, 0.71, 0.77, 0.80, 0.822]}
    colors = {"预训练-微调": ORANGE, "直接监督": DEEP, "未预训练": "#888"}
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for m, v in strategies.items():
        ax.plot(ratio, v, "-o", color=colors[m], label=m, ms=6)
    ax.set_xlabel("标注比例（%）"); ax.set_ylabel("虚假类 F1值")
    ax.set_ylim(0, 1.0); ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="y", ls="--", lw=0.5, alpha=0.5)
    save(fig, "tmpl_low_label",
         "模板：<<<REPLACE>>> 用真实分层抽样重复结果替换；各比例建议 mean±std 带。")

if __name__ == "__main__":
    confusion_matrix_template(); training_curve_template()
    param_sensitivity_template(); low_label_template()
    print("\n模板图（占位）输出至：", OUT, "—— 出正式图前必须替换 <<<REPLACE>>> 真实数据")
