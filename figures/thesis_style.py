# -*- coding: utf-8 -*-
"""学位论文统一绘图风格（与论文正文图表规范一致）。

约定：
1. 所有结果图只使用论文正文表格中的单次点估计数据，不添加无重复实验
   支持的误差条、置信区间或显著性标记；
2. 每张图左下角标注数据源（对应正文表号）；
3. 中文使用文泉驿正黑（WenQuanYi Zen Hei），西文/数字使用 DejaVu Sans；
4. 纵轴坐标范围在图注中说明，避免通过局部坐标放大差异。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体
for _f in ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",):
    try:
        font_manager.fontManager.addfont(_f)
    except Exception:
        pass

plt.rcParams.update({
    "font.sans-serif": ["WenQuanYi Zen Hei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 12,
    "axes.labelsize": 13,
    "axes.titlesize": 13,
    "legend.fontsize": 11,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#D9D9D9",
    "grid.linewidth": 0.8,
    "grid.alpha": 0.7,
    "axes.axisbelow": True,
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

# 调色板（四指标分组柱状图沿用论文现有配色习惯）
METRIC_COLORS = {
    "Accuracy": "#4C72B0",
    "Precision": "#DD8452",
    "Recall": "#55A868",
    "F1": "#C44E52",
}
# 本文模型高亮色与基线色
OURS = "#D95F02"          # 本文模型（橙）
BASE = ["#8C8C8C", "#74A9CF", "#67A9A1", "#9E86C8", "#C8B273", "#5B8DB8"]
GRAY = "#8C8C8C"

def source_note(fig, text, y=-0.02):
    """在图底部添加数据源脚注（左对齐、灰色小字）。"""
    fig.text(0.01, y, text, ha="left", va="top",
             fontsize=9.5, color="#777777")

def annotate_bars(ax, bars, fmt="{:.1f}", dy=0.15, fontsize=9):
    for b in bars:
        ax.annotate(fmt.format(b.get_height()),
                    (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, dy * 10), textcoords="offset points",
                    ha="center", va="bottom", fontsize=fontsize, color="#444444")
