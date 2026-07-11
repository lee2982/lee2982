# -*- coding: utf-8 -*-
"""生成"特征空间表达"博士论文示意图 PPT（仿上传优化稿风格：标题+副题+模块框+连线+图注）。"""
import math, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

W, H = Inches(13.333), Inches(7.5)
INK = RGBColor(0x1a, 0x2b, 0x4a)      # 深墨蓝（标题/文字）
SUB = RGBColor(0x52, 0x51, 0x4e)      # 次级文字
BLUE = RGBColor(0x2a, 0x78, 0xd6)     # 内容/本文主色
AQUA = RGBColor(0x1b, 0xaf, 0x7a)     # 结构
YELL = RGBColor(0xed, 0xa1, 0x00)     # 用户
RED  = RGBColor(0xe3, 0x49, 0x48)     # 冲突/负样本
VIOL = RGBColor(0x4a, 0x3a, 0xa7)     # 融合
PALE = RGBColor(0xf4, 0xf6, 0xfa)     # 面板底
LINE = RGBColor(0x8a, 0x93, 0xa6)
FONT = "Microsoft YaHei"

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]

def slide():
    return prs.slides.add_slide(BLANK)

def txt(s, x, y, w, h, text, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, line_spacing=1.0):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = FONT
        set_ea(r, FONT)
    return tb

def set_ea(run, name):
    rPr = run.font._rPr
    ea = rPr.makeelement(qn('a:ea'), {'typeface': name})
    latin = rPr.find(qn('a:latin'))
    if latin is not None:
        latin.addnext(ea)
    else:
        rPr.append(ea)

def box(s, x, y, w, h, title, sub=None, fill=PALE, edge=BLUE, tcolor=INK,
        tsize=13, ssize=10.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = s.shapes.add_shape(shape, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    sp.line.color.rgb = edge; sp.line.width = Pt(1.4)
    sp.shadow.inherit = False
    tf = sp.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = title
    r.font.size = Pt(tsize); r.font.bold = True; r.font.color.rgb = tcolor; r.font.name = FONT
    set_ea(r, FONT)
    if sub:
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = sub
        r2.font.size = Pt(ssize); r2.font.color.rgb = SUB; r2.font.name = FONT
        set_ea(r2, FONT)
    return sp

def arrow(s, x1, y1, x2, y2, color=LINE, w=1.6, dash=None):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = color; c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
    ln.append(tail)
    if dash:
        d = ln.makeelement(qn('a:prstDash'), {'val': dash})
        ln.insert(list(ln).index(tail), d)
    return c

def dot(s, cx, cy, r, color, label=None, lsize=10, lcolor=None, edge=True):
    sp = s.shapes.add_shape(MSO_SHAPE.OVAL, cx - r, cy - r, r * 2, r * 2)
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    if edge:
        sp.line.color.rgb = RGBColor(0xff, 0xff, 0xff); sp.line.width = Pt(1.2)
    else:
        sp.line.fill.background()
    sp.shadow.inherit = False
    if label:
        txt(s, cx - Inches(0.5), cy + r + Emu(10000), Inches(1.0), Inches(0.3),
            label, size=lsize, color=lcolor or INK, align=PP_ALIGN.CENTER)
    return sp

def header(s, title, subtitle):
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.16))
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
    bar.shadow.inherit = False
    txt(s, Inches(0.55), Inches(0.32), Inches(12.2), Inches(0.55), title, size=22, bold=True)
    txt(s, Inches(0.55), Inches(0.88), Inches(12.2), Inches(0.4), subtitle, size=12.5, color=SUB)

def caption(s, text):
    txt(s, Inches(0.55), Inches(6.95), Inches(12.2), Inches(0.4), text,
        size=11, color=SUB, align=PP_ALIGN.CENTER)

def panel(s, x, y, w, h, label=None):
    sp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = RGBColor(0xfb, 0xfc, 0xfe)
    sp.line.color.rgb = LINE; sp.line.width = Pt(1.0)
    ln = sp.line._get_or_add_ln()
    ln.append(ln.makeelement(qn('a:prstDash'), {'val': 'dash'}))
    sp.shadow.inherit = False
    if label:
        txt(s, x + Inches(0.12), y + Inches(0.06), w - Inches(0.3), Inches(0.32),
            label, size=12, bold=True, color=SUB)
    return sp

# ================= 幻灯片 1：封面 =================
s = slide()
bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(2.6))
bar.fill.solid(); bar.fill.fore_color.rgb = INK; bar.line.fill.background(); bar.shadow.inherit = False
txt(s, Inches(0.8), Inches(0.75), Inches(11.7), Inches(1.0),
    "面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究",
    size=27, bold=True, color=RGBColor(0xff, 0xff, 0xff))
txt(s, Inches(0.8), Inches(1.7), Inches(11.7), Inches(0.5),
    "博士论文示意图 · 特征空间表达版（配合 2026-07-11 修订稿）",
    size=15, color=RGBColor(0xcf, 0xd9, 0xe8))
items = [("统一特征空间", "内容 zᶜ · 结构 zˢ · 用户 zᵘ", BLUE),
         ("跨模态概念空间", "CTMC-Net 胶囊路由", VIOL),
         ("对比表示空间", "TUI-CL 传播不确定性", AQUA),
         ("用户表示空间", "TMUFD 三视图对齐", YELL),
         ("决策空间", "门控融合 · 人工复核边界", RED)]
x0 = Inches(0.8)
for i, (t, sub, c) in enumerate(items):
    b = box(s, x0 + i * Inches(2.42), Inches(3.4), Inches(2.2), Inches(1.15), t, sub, edge=c, tsize=13)
txt(s, Inches(0.8), Inches(5.1), Inches(11.7), Inches(1.2),
    "设计原则：每一幅方法示意图均以“输入 → 编码 → 特征空间几何关系 → 任务输出”组织，\n"
    "特征空间中的拉近/推远、聚合/冲突关系与论文公式一一对应；图注采用“是什么—看什么—不外推什么”三句式。",
    size=13, color=SUB, line_spacing=1.15)
caption(s, "图 0  示意图目录与设计原则")

# ================= 幻灯片 2：统一特征空间总体框架 =================
s = slide()
header(s, "三维证据的统一特征空间：从异构观测到可融合表示",
       "内容、结构、用户三类证据分别编码后映射入同一 d 维表示空间，融合前先经温度校准与可观测掩码约束。")
ys = [Inches(1.55), Inches(3.05), Inches(4.55)]
srcs = [("藏语/藏汉图文帖子", "文本+图像", BLUE, "CTMC-Net 编码器", "zᶜ ∈ ℝᵈ"),
        ("观测传播图 G_obs", "缺边·噪边·截断", AQUA, "TUI-CL 图编码器", "zˢ ∈ ℝᵈ"),
        ("匿名化用户三视图", "画像·时序·关系", YELL, "TMUFD 层次融合", "zᵘ ∈ ℝᵈ")]
for y, (t, sub, c, enc, z) in zip(ys, srcs):
    box(s, Inches(0.55), y, Inches(2.5), Inches(1.1), t, sub, edge=c)
    box(s, Inches(3.75), y, Inches(2.3), Inches(1.1), enc, "共享维度投影头", edge=c)
    arrow(s, Inches(3.05), y + Inches(0.55), Inches(3.75), y + Inches(0.55), color=c)
    arrow(s, Inches(6.05), y + Inches(0.55), Inches(6.85), Inches(3.6), color=c)
pn = panel(s, Inches(6.85), Inches(1.55), Inches(3.2), Inches(4.1), "统一特征空间 ℝᵈ")
import random
random.seed(7)
centers = [(Inches(7.7), Inches(2.6), BLUE, "zᶜ"), (Inches(9.1), Inches(3.1), AQUA, "zˢ"),
           (Inches(8.2), Inches(4.6), YELL, "zᵘ")]
for cx, cy, c, lab in centers:
    for k in range(5):
        dx = Emu(int((random.random() - 0.5) * 500000)); dy = Emu(int((random.random() - 0.5) * 420000))
        dot(s, cx + dx, cy + dy, Emu(52000), c)
    txt(s, cx - Inches(0.2), cy - Inches(0.42), Inches(0.6), Inches(0.3), lab, size=13, bold=True, color=c)
box(s, Inches(10.55), Inches(2.2), Inches(2.35), Inches(1.25), "门控融合",
    "g=softmax(W[z,q,m])\nz_fuse=gᶜzᶜ+gˢzˢ+gᵘzᵘ", edge=VIOL)
box(s, Inches(10.55), Inches(4.0), Inches(2.35), Inches(1.25), "治理输出边界",
    "风险预警 F1=0.921\nTop-K 人工复核", edge=RED)
arrow(s, Inches(10.05), Inches(2.85), Inches(10.55), Inches(2.85), color=VIOL)
arrow(s, Inches(11.7), Inches(3.45), Inches(11.7), Inches(4.0), color=RED)
txt(s, Inches(0.55), Inches(5.95), Inches(12.3), Inches(0.75),
    "读法：三条编码路径把异构观测压入同一表示空间，簇间距离对应证据分歧；证据缺失时掩码 m 使对应簇退出融合。"
    "不外推：空间示意不代表真实降维结果，融合收益需由去维度消融与错误集合交叉统计确认。", size=11.5, color=SUB, line_spacing=1.12)
caption(s, "图 1-2（优化稿）  内容—结构—用户三维证据的统一特征空间与门控融合框架")

# ================= 幻灯片 3：CTMC-Net 跨模态概念空间 =================
s = slide()
header(s, "CTMC-Net：跨模态胶囊路由在概念特征空间中的投票几何",
       "图文一致性不再是全局相似度，而是文本/视觉初级胶囊向概念胶囊的路由聚合；冲突保留为错配证据方向。")
box(s, Inches(0.55), Inches(1.7), Inches(2.4), Inches(1.05), "藏语/藏汉文本", "音节切分 · 形态锚点", edge=BLUE)
box(s, Inches(0.55), Inches(4.35), Inches(2.4), Inches(1.05), "视觉区域", "人物 · 场景 · 物体", edge=VIOL)
box(s, Inches(3.45), Inches(1.7), Inches(2.15), Inches(1.05), "文本初级胶囊 Uᵗ", "模长=存在概率", edge=BLUE)
box(s, Inches(3.45), Inches(4.35), Inches(2.15), Inches(1.05), "视觉初级胶囊 Uᵛ", "方向=实例参数", edge=VIOL)
arrow(s, Inches(2.95), Inches(2.22), Inches(3.45), Inches(2.22), color=BLUE)
arrow(s, Inches(2.95), Inches(4.87), Inches(3.45), Inches(4.87), color=VIOL)
pn = panel(s, Inches(6.15), Inches(1.55), Inches(4.0), Inches(4.2), "跨模态概念空间（第一级路由）")
concepts = [(Inches(7.15), Inches(2.5), "人物/场景"), (Inches(9.15), Inches(2.5), "时间/地点"),
            (Inches(8.15), Inches(4.4), "事件/情绪")]
for cx, cy, lab in concepts:
    c = box(s, cx - Inches(0.75), cy - Inches(0.33), Inches(1.5), Inches(0.66), lab,
            edge=AQUA, fill=RGBColor(0xea, 0xf7, 0xf1), tsize=11.5)
for y0, col in [(Inches(2.22), BLUE), (Inches(4.87), VIOL)]:
    for cx, cy, _ in concepts:
        arrow(s, Inches(5.6), y0, cx - Inches(0.35), cy, color=col, w=1.1,
              dash='dash' if (col is VIOL and cy < Inches(3)) else None)
box(s, Inches(10.7), Inches(2.0), Inches(2.2), Inches(1.15), "判别胶囊", "‖v‖=真实性置信度", edge=RED)
box(s, Inches(10.7), Inches(3.9), Inches(2.2), Inches(1.15), "输出", "真伪判别 + 错配证据 D(x)", edge=INK)
arrow(s, Inches(10.15), Inches(3.3), Inches(10.7), Inches(2.7), color=AQUA)
arrow(s, Inches(11.8), Inches(3.15), Inches(11.8), Inches(3.9), color=INK)
txt(s, Inches(0.55), Inches(5.95), Inches(12.3), Inches(0.75),
    "读法：实线表示方向一致的路由投票（图文互证被增强），虚线表示低一致性路由（冲突证据被保留为错配信号并进入 D(x) 统计）。"
    "不外推：路由权重是信息分配倾向，需与消融、错配子集实验联合解释。", size=11.5, color=SUB, line_spacing=1.12)
caption(s, "图 4-1（优化稿）  CTMC-Net 藏语形态保真与跨模态胶囊路由的概念空间表达")

# ================= 幻灯片 4：TUI-CL 对比表示空间 =================
s = slide()
header(s, "TUI-CL：传播不确定性对比学习的表示空间几何",
       "缺边、噪边与时间截断被建模为可控增强分布；同图双视图在 ℝᵈ 中拉近，异图视图推远。")
box(s, Inches(0.55), Inches(2.9), Inches(2.35), Inches(1.1), "观测传播图 G", "缺边 · 噪边 · 截断", edge=AQUA)
box(s, Inches(3.4), Inches(1.8), Inches(2.25), Inches(1.0), "视图 1", "不确定性边丢弃", edge=AQUA)
box(s, Inches(3.4), Inches(4.1), Inches(2.25), Inches(1.0), "视图 2", "缺失边推断补全", edge=AQUA)
arrow(s, Inches(2.9), Inches(3.2), Inches(3.4), Inches(2.35), color=AQUA)
arrow(s, Inches(2.9), Inches(3.7), Inches(3.4), Inches(4.55), color=AQUA)
box(s, Inches(6.0), Inches(2.9), Inches(2.0), Inches(1.1), "共享 GNN 编码器", "f_θ + 投影头 g_φ", edge=INK)
arrow(s, Inches(5.65), Inches(2.3), Inches(6.0), Inches(3.15), color=AQUA)
arrow(s, Inches(5.65), Inches(4.6), Inches(6.0), Inches(3.75), color=AQUA)
pn = panel(s, Inches(8.45), Inches(1.55), Inches(4.45), Inches(4.35), "表示空间 ℝᵈ（NT-Xent 约束）")
zi  = (Inches(9.6), Inches(3.1)); zip_ = (Inches(10.35), Inches(2.65))
dot(s, zi[0], zi[1], Emu(70000), AQUA, "zᵢ")
dot(s, zip_[0], zip_[1], Emu(70000), AQUA, "zᵢ⁺")
c2 = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, zi[0], zi[1], zip_[0], zip_[1])
c2.line.color.rgb = AQUA; c2.line.width = Pt(1.4)
negs = [(Inches(11.9), Inches(2.2), "zⱼ⁻"), (Inches(12.15), Inches(3.9), "zₖ⁻"), (Inches(11.3), Inches(4.9), "zₘ⁻")]
for cx, cy, lab in negs:
    dot(s, cx, cy, Emu(70000), RED, lab)
    arrow(s, Inches(10.6), Inches(3.2), cx - Emu(120000), cy - Emu(60000), color=RED, w=1.1, dash='dash')
txt(s, Inches(9.0), Inches(2.1), Inches(1.3), Inches(0.3), "拉近", size=11, bold=True, color=AQUA)
txt(s, Inches(11.35), Inches(3.25), Inches(1.2), Inches(0.3), "推远", size=11, bold=True, color=RED)
arrow(s, Inches(8.0), Inches(3.45), Inches(8.45), Inches(3.45), color=INK)
txt(s, Inches(0.55), Inches(5.95), Inches(12.3), Inches(0.75),
    "读法：增强分布按时间位置、节点中心性与观测可信度差异化设置（非均匀随机），因此鲁棒性收益可归因于缺失机制建模。"
    "不外推：模型只降低表示退化速度，不恢复不可见节点与非公开传播路径。", size=11.5, color=SUB, line_spacing=1.12)
caption(s, "图 5-1（优化稿）  TUI-CL 传播不确定性对比学习的特征空间表达")

# ================= 幻灯片 5：TMUFD 用户表示空间 =================
s = slide()
header(s, "TMUFD：用户三视图证据对齐与可审计候选排序",
       "把“溯源”限定为可复核的 Top-K 源头候选排序；用户表示空间同时保留画像、行为与结构证据方向。")
views = [("属性视图", "注册/认证/画像", YELL, Inches(1.75)),
         ("时序行为视图", "发帖节律/突变", YELL, Inches(3.2)),
         ("社交关系视图", "关注/互动子图", YELL, Inches(4.65))]
box(s, Inches(0.55), Inches(3.0), Inches(1.35), Inches(0.9), "用户 u", edge=INK)
for t, sub, c, y in views:
    box(s, Inches(2.5), y, Inches(2.3), Inches(1.0), t, sub, edge=c)
    arrow(s, Inches(1.9), Inches(3.45), Inches(2.5), y + Inches(0.5), color=c)
box(s, Inches(5.5), Inches(2.95), Inches(2.1), Inches(1.1), "共享编码 + 投影头", "两级注意力融合", edge=INK)
for _, _, c, y in views:
    arrow(s, Inches(4.8), y + Inches(0.5), Inches(5.5), Inches(3.5), color=c)
pn = panel(s, Inches(8.0), Inches(1.55), Inches(3.1), Inches(4.35), "用户表示空间")
dot(s, Inches(8.8), Inches(3.0), Emu(70000), YELL, "u₁")
dot(s, Inches(9.5), Inches(2.6), Emu(70000), YELL, "u₁⁺")
cc = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(8.8), Inches(3.0), Inches(9.5), Inches(2.6))
cc.line.color.rgb = YELL; cc.line.width = Pt(1.4)
dot(s, Inches(10.3), Inches(4.2), Emu(70000), RED, "v⁻")
dot(s, Inches(8.9), Inches(4.9), Emu(70000), RED, "w⁻")
arrow(s, Inches(9.3), Inches(3.1), Inches(10.1), Inches(4.0), color=RED, w=1.1, dash='dash')
arrow(s, Inches(9.0), Inches(3.3), Inches(8.95), Inches(4.65), color=RED, w=1.1, dash='dash')
box(s, Inches(11.35), Inches(2.35), Inches(1.65), Inches(1.3), "Top-K 候选列表",
    "S(u)=αp+γ₁R_time\n+γ₂R_path+γ₃R_cent", edge=RED, tsize=12, ssize=9.5)
box(s, Inches(11.35), Inches(4.15), Inches(1.65), Inches(1.05), "人工复核", "得分分解日志", edge=INK, tsize=12)
arrow(s, Inches(11.1), Inches(3.3), Inches(11.35), Inches(3.0), color=RED)
arrow(s, Inches(12.18), Inches(3.65), Inches(12.18), Inches(4.15), color=INK)
txt(s, Inches(0.55), Inches(5.95), Inches(12.3), Inches(0.75),
    "读法：三视图对齐后，可疑用户与其增强视图相互靠近，正常用户被推远；候选得分逐项可分解、可回溯、可被复核推翻。"
    "不外推：源头不可见事件进入 source-invisible 分析，不产生排序结论；输出不构成现实责任认定。", size=11.5, color=SUB, line_spacing=1.12)
caption(s, "图 6-1（优化稿）  TMUFD 用户三视图行为证据的特征空间对齐与候选排序")

# ================= 幻灯片 6：决策空间 =================
s = slide()
header(s, "三维协同框架：校准置信度约束下的决策空间",
       "融合不是简单投票：可观测掩码决定哪些证据进入决策空间，校准项抑制过度自信，复核边界约束输出。")
pn = panel(s, Inches(0.55), Inches(1.6), Inches(6.4), Inches(4.3), "决策空间（示意）：z_fuse = gᶜzᶜ + gˢzˢ + gᵘzᵘ")
random.seed(11)
for k in range(9):
    dx = Emu(int(random.random() * 1900000)); dy = Emu(int(random.random() * 1500000))
    dot(s, Inches(1.5) + dx, Inches(2.5) + dy, Emu(52000), BLUE)
for k in range(9):
    dx = Emu(int(random.random() * 1900000)); dy = Emu(int(random.random() * 1500000))
    dot(s, Inches(4.0) + dx, Inches(2.9) + dy, Emu(52000), RED)
bd = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(3.9), Inches(1.9), Inches(3.3), Inches(5.6))
bd.line.color.rgb = VIOL; bd.line.width = Pt(2.0)
ln = bd.line._get_or_add_ln(); ln.append(ln.makeelement(qn('a:prstDash'), {'val': 'dash'}))
txt(s, Inches(1.35), Inches(2.0), Inches(1.6), Inches(0.3), "真实信息", size=11.5, bold=True, color=BLUE)
txt(s, Inches(5.2), Inches(2.1), Inches(1.6), Inches(0.3), "虚假信息", size=11.5, bold=True, color=RED)
txt(s, Inches(3.35), Inches(1.62), Inches(2.6), Inches(0.3), "校准后决策边界", size=10.5, color=VIOL)
rights = [("证据可观测掩码", "Mᶜ, Mˢ, Mᵘ ∈ {0,1}", INK, Inches(1.75)),
          ("温度校准置信度", "qᶜ, qˢ, qᵘ（ECE/Brier 约束）", VIOL, Inches(3.05)),
          ("输出边界", "风险预警 · 证据链聚合 · Top-K 复核", RED, Inches(4.35))]
for t, sub, c, y in rights:
    box(s, Inches(7.55), y, Inches(3.0), Inches(1.05), t, sub, edge=c)
    arrow(s, Inches(6.95), Inches(3.7), Inches(7.55), y + Inches(0.5), color=c, w=1.2)
box(s, Inches(11.0), Inches(2.9), Inches(2.0), Inches(1.35), "人工复核闭环",
    "自动输出不触发处置\n复核结果回流校准", edge=INK)
for _, _, c, y in rights:
    pass
arrow(s, Inches(10.55), Inches(3.55), Inches(11.0), Inches(3.55), color=INK)
txt(s, Inches(0.55), Inches(6.0), Inches(12.3), Inches(0.7),
    "读法：某一维证据缺失（掩码为 0）时其簇退出决策空间，边界由剩余证据重新校准。"
    "不外推：F1=0.921 是当前划分下的点估计；互补纠错结论需错误集合交叉统计与去维度消融支撑。", size=11.5, color=SUB, line_spacing=1.12)
caption(s, "图 7-1（优化稿）  三维证据协同的校准决策空间：检测—解释—候选排序—人工复核")

# ================= 幻灯片 7：Python 重绘结果图 =================
s = slide()
header(s, "Python 重绘结果图（matplotlib，300 dpi，可由脚本一键复现）",
       "保留论文已报告指标；坐标范围遵循“不夸大差异”约束；完整 11 幅图与绘图脚本见交付目录 04。")
FIG = "/home/user/lee2982/论文修改交付/04_python重绘结果图"
imgs = ["figB_内容检测总体对比.png", "figF_缺边鲁棒性.png", "figJ_候选排序TopK.png", "figK_综合框架对比.png"]
pos = [(Inches(0.55), Inches(1.5)), (Inches(6.85), Inches(1.5)),
       (Inches(0.55), Inches(4.25)), (Inches(6.85), Inches(4.25))]
for img, (x, y) in zip(imgs, pos):
    p = os.path.join(FIG, img)
    if os.path.exists(p):
        s.shapes.add_picture(p, x, y, width=Inches(6.0))
caption(s, "图 7-2（优化稿）  关键结果图：内容检测对比 · 缺边鲁棒性 · 候选排序 Top-K · 综合框架 F1")

OUT = "/home/user/lee2982/论文修改交付/05_特征空间示意图_2026-07-11.pptx"
prs.save(OUT)
print("saved", OUT)
