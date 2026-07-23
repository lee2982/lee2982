# -*- coding: utf-8 -*-
"""生成论文示意图（架构图与特征空间机制示意图）。

重要说明（学术诚信约束）：
  本脚本生成的特征空间散点均为随机模拟数据，仅用于机制示意，
  每张图内嵌"机制示意（模拟数据）"水印，且图注要求引用时注明
  "示意图，不代表实测特征分布"。架构图内容严格对应论文正文的
  模块描述（第4.3.1节、第5.3节、第6.2节、第7.3.1节），已按正文
  声明移除未实现的 Adapter 模块。
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Circle
from thesis_style import OURS, GRAY, source_note
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(42)

C_TEXT = "#4C72B0"   # 文本证据
C_VIS  = "#55A868"   # 视觉证据
C_CONC = "#9E86C8"   # 概念胶囊
C_FAKE = "#C44E52"   # 虚假
C_REAL = "#4C72B0"   # 真实
C_BOX  = "#F4F6F8"


def _box(ax, x, y, w, h, text, fc=C_BOX, ec="#5A6B7A", fs=11, lw=1.4, style="round,pad=0.02,rounding_size=0.02"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style,
                                fc=fc, ec=ec, lw=lw, mutation_aspect=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def _arrow(ax, p0, p1, color="#5A6B7A", lw=1.8, ls="-", shrink=2):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=16,
                                 color=color, lw=lw, linestyle=ls,
                                 shrinkA=shrink, shrinkB=shrink))


def _watermark(ax, text="机制示意（模拟数据）"):
    ax.text(0.985, 0.02, text, transform=ax.transAxes, ha="right", va="bottom",
            fontsize=10, color="#B0B0B0", style="italic")


# =====================================================================
# 图4-1（修正版）CTMC-Net 总体框架：编码—初级胶囊—两级路由—决策/重构
# 按正文第4.3.1节移除 Adapter 表述
# =====================================================================
def fig4_1_architecture():
    fig, ax = plt.subplots(figsize=(13.2, 6.6))
    ax.set_xlim(0, 13.2); ax.set_ylim(0, 6.6); ax.axis("off")

    # ---- 输入层 ----
    _box(ax, 0.25, 4.35, 2.1, 1.5,
         "藏语/藏汉混合文本 T\n（NFC规范化·保留tsheg\n与藏汉边界）", fc="#EAF1F8", fs=9.5)
    _box(ax, 0.25, 0.75, 2.1, 1.5, "配对图像 I\n（RGB, 224×224）", fc="#EAF4EC", fs=9.5)

    # ---- 单模态编码 ----
    _box(ax, 2.95, 4.5, 2.25, 1.2, "CINO-large\n文本编码器\n(式4-1)", fc="#EAF1F8", fs=9.5)
    _box(ax, 2.95, 0.9, 2.25, 1.2, "ResNet-50\n视觉编码器\n(式4-2, 7×7×2048)", fc="#EAF4EC", fs=9.5)
    _arrow(ax, (2.35, 5.1), (2.95, 5.1)); _arrow(ax, (2.35, 1.5), (2.95, 1.5))

    # ---- 初级胶囊 ----
    _box(ax, 5.75, 4.5, 2.15, 1.2, "文本初级胶囊 U_t\n一维卷积+Squash\n(式4-3, 4-5)", fc="#EAF1F8", fs=9.5)
    _box(ax, 5.75, 0.9, 2.15, 1.2, "图像初级胶囊 U_v\n二维卷积+Squash\n(式4-4, 4-5)", fc="#EAF4EC", fs=9.5)
    _arrow(ax, (5.2, 5.1), (5.75, 5.1)); _arrow(ax, (5.2, 1.5), (5.75, 1.5))

    # ---- 第一级路由 ----
    _box(ax, 8.5, 2.55, 2.0, 1.6, "第一级动态路由\n跨模态概念胶囊 U_c\n(式4-7~4-11)\nM个概念·支持/冲突", fc="#F1EDF8", fs=9.5)
    _arrow(ax, (7.9, 5.0), (8.6, 4.15)); _arrow(ax, (7.9, 1.6), (8.6, 2.6))

    # ---- 第二级路由 ----
    _box(ax, 11.0, 2.7, 1.9, 1.3, "第二级动态路由\n决策胶囊 v_c\n‖v_虚假‖ 与 ‖v_真实‖", fc="#FBEEE8", fs=9.5)
    _arrow(ax, (10.5, 3.35), (11.0, 3.35))

    # ---- 输出与损失 ----
    _box(ax, 11.0, 5.0, 1.9, 0.95, "间隔损失 L_margin\n(式4-12, 4-13)", fc="#FDF6F0", fs=9)
    _box(ax, 11.0, 0.7, 1.9, 0.95, "重构损失 L_rec\n(式4-14) 解码器", fc="#FDF6F0", fs=9)
    _arrow(ax, (11.95, 4.0), (11.95, 5.0), ls="--", color="#B0714F")
    _arrow(ax, (11.95, 2.7), (11.95, 1.65), ls="--", color="#B0714F")
    _box(ax, 8.6, 5.3, 1.8, 0.8, "总损失\nL = L_margin + βL_rec\n(式4-15)", fc="#FDF6F0", fs=8.8)
    _arrow(ax, (11.0, 5.5), (10.4, 5.6), ls="--", color="#B0714F")

    # 分区标注
    for x, label in [(1.3, "输入层"), (4.07, "单模态特征编码"), (6.8, "初级胶囊生成"),
                     (9.5, "跨模态分层路由"), (11.95, "决策与正则化")]:
        ax.text(x, 6.35, label, ha="center", fontsize=11.5, color="#38505F", fontweight="bold")
    ax.plot([0.2, 12.95], [6.2, 6.2], color="#C9D3DA", lw=1)

    fig.savefig(f"{OUT}/fig4-1_CTMC-Net总体框架_修正版.png")
    plt.close(fig)


# =====================================================================
# 图4-8 特征空间视角：跨模态胶囊路由机制示意
# (a) 初级胶囊特征空间中的路由聚合  (b) 决策空间中一致/错配样本分离
# =====================================================================
def fig4_8_capsule_feature_space():
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.0))

    # ---------- (a) 路由聚合 ----------
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_xlabel("胶囊特征空间维度 1（示意）")
    ax.set_ylabel("胶囊特征空间维度 2（示意）")
    ax.set_title("(a) 第一级路由：局部胶囊向概念胶囊聚合", fontsize=11.5)

    # 概念胶囊位置
    concepts = {"概念胶囊 c₁\n(人物-场景一致)": (3.0, 7.4),
                "概念胶囊 c₂\n(时间-地点冲突)": (7.6, 3.0)}
    # 文本胶囊(蓝三角)与视觉胶囊(绿方块)
    t1 = np.array([[1.6, 5.6], [2.2, 5.0], [1.2, 4.6]])           # → c1
    v1 = np.array([[4.4, 5.8], [4.9, 5.1]])                        # → c1
    t2 = np.array([[6.1, 1.2], [6.9, 0.9]])                        # → c2
    v2 = np.array([[9.0, 1.5], [8.6, 0.8]])                        # → c2
    for pts, c, m, lbl in [(t1, C_TEXT, "^", "文本初级胶囊"), (v1, C_VIS, "s", "视觉初级胶囊"),
                           (t2, C_TEXT, "^", None), (v2, C_VIS, "s", None)]:
        ax.scatter(pts[:, 0], pts[:, 1], c=c, marker=m, s=95, zorder=5,
                   edgecolor="white", linewidth=1.2, label=lbl)
    for (cx, cy), pts_list, lw_list in [
            (concepts["概念胶囊 c₁\n(人物-场景一致)"], [t1, v1], None),
            (concepts["概念胶囊 c₂\n(时间-地点冲突)"], [t2, v2], None)]:
        for pts in pts_list:
            for p in pts:
                # 路由耦合系数越大线越粗（示意）
                w = 0.8 + 1.6 * rng.random()
                ax.plot([p[0], cx], [p[1], cy], color="#A9B4BE", lw=w, alpha=0.75, zorder=1)
    for (lbl, (cx, cy)), col in zip(concepts.items(), [C_CONC, C_FAKE]):
        ax.add_patch(Circle((cx, cy), 0.62, fc=col, ec="white", lw=2, alpha=0.9, zorder=6))
        dy = 0.95 if cy < 5 else -1.5
        ax.annotate(lbl, (cx, cy), xytext=(cx, cy + dy), ha="center",
                    fontsize=9.5, color="#38505F")
    ax.text(5.0, 9.5, "连线粗细表示路由耦合系数 c_ij（式4-8）", ha="center",
            fontsize=9.5, color="#777777")
    ax.legend(loc="lower left", frameon=False, fontsize=9.5)
    _watermark(ax)

    # ---------- (b) 决策空间分离 ----------
    ax = axes[1]
    ax.set_xlabel("‖v_真实‖ 决策胶囊模长")
    ax.set_ylabel("‖v_虚假‖ 决策胶囊模长")
    ax.set_title("(b) 第二级路由后的决策空间", fontsize=11.5)
    real = rng.normal([0.72, 0.24], 0.07, (60, 2))
    fake = rng.normal([0.26, 0.74], 0.07, (45, 2))
    mism = rng.normal([0.42, 0.62], 0.05, (16, 2))   # 图文错配样本靠近虚假侧
    ax.scatter(real[:, 0], real[:, 1], c=C_REAL, s=26, alpha=0.7, label="真实信息（示意）")
    ax.scatter(fake[:, 0], fake[:, 1], c=C_FAKE, s=26, alpha=0.7, label="虚假信息（示意）")
    ax.scatter(mism[:, 0], mism[:, 1], marker="D", c="#E8A33D", s=34, alpha=0.9,
               edgecolor="white", linewidth=0.8, label="图文错配子集（示意）")
    xs = np.linspace(0, 1, 10)
    ax.plot(xs, xs, ls="--", color=GRAY, lw=1.4)
    ax.annotate("决策边界", (0.55, 0.50), rotation=41,
                fontsize=9.5, color="#777777")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    ax.text(0.03, 0.965, "机制示意（模拟数据）", transform=ax.transAxes, ha="left", va="top",
            fontsize=10, color="#B0B0B0", style="italic")

    source_note(fig, "机制示意图：散点与路由系数均为模拟数据，仅说明式(4-7)–(4-12)的计算路径与预期几何结构，不代表实测特征分布。")
    fig.savefig(f"{OUT}/fig4-8_胶囊路由特征空间示意.png")
    plt.close(fig)


# =====================================================================
# 图5-7 特征空间视角：传播不确定性图对比学习机制示意
# (a) 增强视图在表示空间中拉近/推远  (b) 缺边扰动下的表示稳定性
# =====================================================================
def fig5_7_contrastive_feature_space():
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.0))

    # ---------- (a) 拉近/推远 ----------
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_xlabel("图级表示空间维度 1（示意）")
    ax.set_ylabel("图级表示空间维度 2（示意）")
    ax.set_title("(a) NT-Xent目标：正样本对拉近、负样本推远", fontsize=11.5)
    events = {"事件 G₁": ((3.0, 6.9), (4.15, 6.1), "#D95F02"),
              "事件 G₂": ((7.4, 7.6), (8.3, 6.9), "#4C72B0"),
              "事件 G₃": ((5.6, 2.0), (6.6, 1.55), "#55A868")}
    for name, (p1, p2, col) in events.items():
        for p, mk in [(p1, "o"), (p2, "^")]:
            ax.scatter(*p, c=col, marker=mk, s=150, zorder=5, edgecolor="white", linewidth=1.6)
        # 拉近箭头（双向）
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="<->", color=col, lw=2.2, shrinkA=10, shrinkB=10))
        mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.42)
        ax.text(*mid, "拉近", ha="center", fontsize=9.5, color=col)
        ax.text(p1[0] - 0.15, p1[1] + 0.72, name, fontsize=10, color=col)
    # 推远箭头
    for a, b in [("事件 G₁", "事件 G₂"), ("事件 G₁", "事件 G₃"), ("事件 G₂", "事件 G₃")]:
        p = events[a][0]; q = events[b][0]
        ax.annotate("", xy=q, xytext=p,
                    arrowprops=dict(arrowstyle="-", color="#B9C2CA", lw=1.2, linestyle=":",
                                    shrinkA=14, shrinkB=14))
    ax.text(5.2, 4.6, "推远（批内负样本）", fontsize=9.5, color="#8C99A5", rotation=0)
    h1 = plt.Line2D([], [], color="#666", marker="o", ls="", ms=9, label="增强视图 G′(1)（边丢弃）")
    h2 = plt.Line2D([], [], color="#666", marker="^", ls="", ms=9, label="增强视图 G′(2)（边推断+边丢弃）")
    ax.legend(handles=[h1, h2], loc="lower left", frameon=False, fontsize=9.5)
    _watermark(ax)

    # ---------- (b) 缺边扰动下的表示轨迹 ----------
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_xlabel("图级表示空间维度 1（示意）")
    ax.set_ylabel("图级表示空间维度 2（示意）")
    ax.set_title("(b) 缺边率增大时的表示漂移（示意）", fontsize=11.5)
    drops = ["0%", "10%", "30%", "50%", "70%"]
    # 无预训练模型：漂移大；TUI-CL：漂移小
    base_sup = np.array([[2.0, 8.2], [2.9, 7.2], [4.1, 5.8], [5.6, 4.2], [7.2, 2.6]])
    base_tui = np.array([[2.0, 3.4], [2.5, 3.1], [3.1, 2.9], [3.7, 2.65], [4.3, 2.45]])
    ax.plot(base_sup[:, 0], base_sup[:, 1], "-o", color=GRAY, lw=1.8, ms=8,
            markerfacecolor="white", markeredgewidth=1.6, label="普通监督GNN表示轨迹")
    ax.plot(base_tui[:, 0], base_tui[:, 1], "-P", color=OURS, lw=2.4, ms=9,
            markerfacecolor="white", markeredgewidth=1.8, label="TUI-CL表示轨迹")
    for pts, col in [(base_sup, GRAY), (base_tui, OURS)]:
        for (x, y), d in zip(pts, drops):
            ax.annotate(d, (x, y), xytext=(6, 6), textcoords="offset points",
                        fontsize=8.5, color=col)
    ax.add_patch(Ellipse((3.15, 2.9), 3.4, 1.6, angle=-8, fill=False,
                         ec=OURS, lw=1.3, ls="--", alpha=0.8))
    ax.text(3.15, 1.6, "对比预训练约束下漂移半径较小\n（对应图5-4中较缓的F1退化）",
            ha="center", fontsize=9.5, color="#8A4A12")
    ax.legend(loc="upper right", frameon=False, fontsize=9.5)
    _watermark(ax)

    source_note(fig, "机制示意图：表示坐标为模拟数据，仅说明式(5-3)对比目标与受控缺边下表示稳定性的预期几何含义，不代表实测嵌入。")
    fig.savefig(f"{OUT}/fig5-7_图对比学习特征空间示意.png")
    plt.close(fig)


# =====================================================================
# 图6-7 特征空间视角：多维用户特征空间与候选排序机制示意
# =====================================================================
def fig6_7_user_feature_space():
    fig = plt.figure(figsize=(11.6, 5.0))

    # ---------- (a) 用户融合表示空间 ----------
    ax = fig.add_subplot(121)
    ax.set_xlabel("融合用户表示维度 1（示意）")
    ax.set_ylabel("融合用户表示维度 2（示意）")
    ax.set_title("(a) 层次化融合后的用户表示空间", fontsize=11.5)
    normal = rng.normal([3.2, 3.4], 1.05, (90, 2))
    bots   = rng.normal([7.3, 7.0], 0.75, (30, 2))
    camo   = rng.normal([5.3, 5.2], 0.55, (12, 2))   # 伪装账号位于边界
    ax.scatter(normal[:, 0], normal[:, 1], c="#74B4DC", s=24, alpha=0.65, label="普通用户（示意）")
    ax.scatter(bots[:, 0], bots[:, 1], c=C_FAKE, s=30, alpha=0.8, label="可疑传播者（示意）")
    ax.scatter(camo[:, 0], camo[:, 1], marker="D", c="#E8A33D", s=36, alpha=0.95,
               edgecolor="white", linewidth=0.8, label="伪装/冷启动账号（示意）")
    xs = np.linspace(0.2, 9.8, 20)
    ax.plot(xs, 10.4 - xs, ls="--", color=GRAY, lw=1.4)
    ax.annotate("P(可疑)=0.5 等值线（式6-8）", (6.55, 2.9), fontsize=9, color="#777777", rotation=-40)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    ax.text(0.03, 0.03, "机制示意（模拟数据）", transform=ax.transAxes, ha="left",
            fontsize=10, color="#B0B0B0", style="italic")

    # ---------- (b) 候选得分分解 ----------
    ax = fig.add_subplot(122)
    ax.set_title("(b) 源头候选得分的证据分解（式6-10）", fontsize=11.5)
    cands = ["候选u1", "候选u2", "候选u3", "候选u4", "候选u5"]
    comp = {          # 示意性得分分解（归一化后）
        "用户可疑度 R_user":   [0.34, 0.26, 0.22, 0.12, 0.10],
        "早期性 R_time":       [0.28, 0.22, 0.10, 0.16, 0.06],
        "路径接近度 R_path":   [0.18, 0.15, 0.14, 0.06, 0.08],
        "中心性 R_struct":     [0.10, 0.12, 0.11, 0.09, 0.05],
    }
    colors = ["#C44E52", "#DD8452", "#9E86C8", "#74B4DC"]
    bottom = np.zeros(len(cands))
    for (name, v), c in zip(comp.items(), colors):
        ax.barh(cands, v, left=bottom, color=c, edgecolor="white", label=name, height=0.6)
        bottom += np.array(v)
    for i, tot in enumerate(bottom):
        ax.annotate(f"S={tot:.2f}", (tot, i), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=9.5, color="#333333")
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("候选得分（加权分量，示意）")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.text(0.5, -0.28, "得分逐项可回溯 → Top-K 候选仅作为人工复核优先级",
            transform=ax.transAxes, ha="center", fontsize=10, color="#8A4A12")
    ax.text(0.98, 0.98, "机制示意（模拟数据）", transform=ax.transAxes, ha="right", va="top",
            fontsize=10, color="#B0B0B0", style="italic")

    source_note(fig, "机制示意图：散点与得分分解均为模拟数据，仅说明式(6-8)与式(6-10)的判别与排序机制，不代表实测用户分布或真实候选。")
    fig.savefig(f"{OUT}/fig6-7_用户特征空间与候选排序示意.png")
    plt.close(fig)


# =====================================================================
# 图7-5 特征空间视角：三维证据决策空间与门控融合机制示意
# =====================================================================
def fig7_5_fusion_space():
    fig = plt.figure(figsize=(12.2, 5.2))
    fig.subplots_adjust(wspace=0.38)

    # ---------- (a) 三维证据空间 ----------
    ax = fig.add_subplot(121, projection="3d")
    ax.set_title("(a) 内容—结构—用户三维证据空间", fontsize=11.5, pad=14)
    real = np.clip(rng.normal([0.25, 0.3, 0.28], 0.11, (70, 3)), 0, 1)
    fake = np.clip(rng.normal([0.74, 0.7, 0.72], 0.11, (55, 3)), 0, 1)
    conf = np.clip(rng.normal([0.72, 0.3, 0.68], 0.07, (14, 3)), 0, 1)  # 证据冲突样本
    ax.scatter(real[:, 0], real[:, 1], real[:, 2], c=C_REAL, s=18, alpha=0.55, label="真实信息（示意）")
    ax.scatter(fake[:, 0], fake[:, 1], fake[:, 2], c=C_FAKE, s=20, alpha=0.65, label="虚假信息（示意）")
    ax.scatter(conf[:, 0], conf[:, 1], conf[:, 2], marker="D", c="#E8A33D", s=36,
               edgecolor="white", linewidth=0.6, label="证据冲突样本（示意）")
    ax.set_xlabel("内容风险 p_content", fontsize=9.5, labelpad=2)
    ax.set_ylabel("结构风险 p_struct", fontsize=9.5, labelpad=2)
    ax.set_zlabel("用户风险 p_user", fontsize=9.5, labelpad=2)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_ticks([0, 0.5, 1.0])
        a.set_ticklabels(["0", "0.5", "1"], fontsize=8)
    ax.view_init(elev=18, azim=-52)
    ax.legend(loc="upper left", frameon=False, fontsize=8.8, bbox_to_anchor=(-0.02, 1.0))
    ax.text2D(0.98, 0.0, "机制示意（模拟数据）", transform=ax.transAxes,
              ha="right", fontsize=9.5, color="#B0B0B0", style="italic")

    # ---------- (b) 门控权重随证据可用性变化 ----------
    ax = fig.add_subplot(122)
    ax.set_title("(b) 门控融合：证据缺失时的权重再分配（式7-1）", fontsize=11.5)
    scenarios = ["三维证据齐全", "传播链缺失\n(结构掩码=0)", "用户画像缺失\n(用户掩码=0)", "仅内容可见"]
    w_content = [0.44, 0.62, 0.58, 1.00]
    w_struct  = [0.30, 0.00, 0.42, 0.00]
    w_user    = [0.26, 0.38, 0.00, 0.00]
    x = np.arange(len(scenarios))
    bottom = np.zeros(len(scenarios))
    for v, c, lbl in [(w_content, "#67A9A1", "内容权重 g_c"),
                      (w_struct, "#74B4DC", "结构权重 g_s"),
                      (w_user, "#9E86C8", "用户权重 g_u")]:
        ax.bar(x, v, 0.52, bottom=bottom, color=c, edgecolor="white", label=lbl)
        for xi, (vi, bi) in enumerate(zip(v, bottom)):
            if vi > 0.04:
                ax.text(xi, bi + vi / 2, f"{vi:.2f}", ha="center", va="center",
                        fontsize=9, color="white")
        bottom += np.array(v)
    ax.set_xticks(x, scenarios, fontsize=9.5)
    ax.set_ylabel("门控权重（∑=1）")
    ax.set_ylim(0, 1.18)
    ax.legend(ncol=3, loc="upper center", frameon=False, fontsize=9)
    ax.text(0.5, -0.30, "可用性掩码强制：不可观测 ≠ 低风险；证据不足样本降置信或转人工复核",
            transform=ax.transAxes, ha="center", fontsize=10, color="#8A4A12")
    _watermark(ax)

    source_note(fig, "机制示意图：散点与权重均为模拟数据，仅说明式(7-1)门控融合与可用性掩码的机制含义，不代表实测融合权重。")
    fig.savefig(f"{OUT}/fig7-5_三维证据决策空间示意.png")
    plt.close(fig)


if __name__ == "__main__":
    for f in [fig4_1_architecture, fig4_8_capsule_feature_space,
              fig5_7_contrastive_feature_space, fig6_7_user_feature_space,
              fig7_5_fusion_space]:
        f()
        print("done:", f.__name__)
