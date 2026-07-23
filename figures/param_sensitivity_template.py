# -*- coding: utf-8 -*-
"""参数敏感性分析绘图模板（第4/5/6章补充实验用）。

用途：论文送审版建议补充参数敏感性分析（路由迭代次数r、重构损失权重β、
温度系数τ、边丢弃率p_drop、候选排序权重等）。本模板定义统一绘图格式；
在获得真实验证集运行日志（CSV：参数值,F1）后填入 DATA 并将
IS_REAL_DATA 置为 True，方可用于论文正文。

在 IS_REAL_DATA=False 时，输出图带有大幅"示例格式图（非实测数据）"
水印，禁止插入论文正文或用于任何结果汇报。
"""
import numpy as np
import matplotlib.pyplot as plt
from thesis_style import OURS, GRAY, source_note
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output_templates")
os.makedirs(OUT, exist_ok=True)

IS_REAL_DATA = False   # 填入真实日志后改为 True

# 示例格式数据（仅用于展示图面格式，非实测）
DATA = {
    "路由迭代次数 r": {"x": [1, 2, 3, 4, 5], "f1": [0.86, 0.88, 0.886, 0.884, 0.879],
                       "xlabel": "路由迭代次数 r", "best": 3, "table": "验证集日志待补"},
    "重构损失权重 β": {"x": [0, 1e-4, 5e-4, 1e-3, 5e-3], "f1": [0.873, 0.881, 0.886, 0.882, 0.870],
                       "xlabel": "重构损失权重 β（对数轴）", "best": 5e-4, "table": "验证集日志待补", "log": True},
    "温度系数 τ": {"x": [0.1, 0.3, 0.5, 0.7, 1.0], "f1": [0.815, 0.828, 0.835, 0.830, 0.821],
                   "xlabel": "NT-Xent 温度系数 τ", "best": 0.5, "table": "验证集日志待补"},
    "边丢弃率 p_drop": {"x": [0.05, 0.1, 0.2, 0.3, 0.4], "f1": [0.825, 0.831, 0.835, 0.829, 0.818],
                        "xlabel": "预训练边丢弃率 p_drop", "best": 0.2, "table": "验证集日志待补"},
}


def plot_sensitivity():
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 7.6))
    for ax, (name, d) in zip(axes.ravel(), DATA.items()):
        ax.plot(d["x"], d["f1"], "-o", color=OURS, lw=2.2, ms=8,
                markerfacecolor="white", markeredgewidth=1.8)
        if d.get("log"):
            ax.set_xscale("symlog", linthresh=1e-4)
        bi = d["x"].index(d["best"])
        ax.scatter([d["x"][bi]], [d["f1"][bi]], s=160, facecolor="none",
                   edgecolor="#C44E52", linewidth=2.2, zorder=6)
        ax.annotate("验证集选定值", (d["x"][bi], d["f1"][bi]),
                    xytext=(0, 12), textcoords="offset points",
                    ha="center", fontsize=9, color="#C44E52")
        ax.set_xlabel(d["xlabel"])
        ax.set_ylabel("验证集F1值")
        if not IS_REAL_DATA:
            ax.text(0.5, 0.45, "示例格式图\n（非实测数据）", transform=ax.transAxes,
                    ha="center", va="center", fontsize=22, color="#D0D0D0",
                    fontweight="bold", alpha=0.85, zorder=0, rotation=18)
    fig.tight_layout()
    if IS_REAL_DATA:
        source_note(fig, "数据源：验证集参数搜索日志；测试集不参与参数选择。")
        fig.savefig(f"{OUT}/param_sensitivity.png")
    else:
        source_note(fig, "模板示例：数值为格式占位，禁止用于论文正文；请以真实验证集日志替换 DATA 并置 IS_REAL_DATA=True。")
        fig.savefig(f"{OUT}/param_sensitivity_TEMPLATE_ONLY.png")
    plt.close(fig)


if __name__ == "__main__":
    plot_sensitivity()
    print("template written to", OUT)
