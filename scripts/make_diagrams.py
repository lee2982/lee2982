# -*- coding: utf-8 -*-
"""
生成博士论文示意图 PPT（可编辑矢量形状）：
  幻灯片1：论文章节内容及组织结构图（仿参考图1-2风格）
  幻灯片2：虚假信息检测的特征空间表达示意图
论文题目：面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究
"""
from pptx import Presentation
from pptx.util import Cm, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
import copy

FONT = "微软雅黑"

# 配色（参照参考图1-2：紫-蓝-绿-橙学术配色）
PURPLE = RGBColor(0x80, 0x64, 0xA2)   # 左侧理论基础
BLUE   = RGBColor(0x00, 0x70, 0xC0)   # 顶部统领研究
GREEN  = RGBColor(0x00, 0xB0, 0x50)   # 核心研究内容
TEAL_BG= RGBColor(0xDA, 0xF2, 0xF0)   # 内容浅色底
ORANGE = RGBColor(0xFF, 0xC0, 0x00)   # 右侧目标
DARKRED= RGBColor(0xC0, 0x00, 0x00)
GRAY   = RGBColor(0x59, 0x59, 0x59)
BLACK  = RGBColor(0x00, 0x00, 0x00)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width  = Cm(33.87)   # 16:9
prs.slide_height = Cm(19.05)
BLANK = prs.slide_layouts[6]


def set_text(shape, text, size=12, bold=True, color=BLACK, align=PP_ALIGN.CENTER):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(1)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
        rPr = r._r.get_or_add_rPr()
        ea = rPr.find(qn('a:ea'))
        if ea is None:
            ea = rPr.makeelement(qn('a:ea'), {})
            rPr.append(ea)
        ea.set('typeface', FONT)


def box(slide, x, y, w, h, text="", fill=None, font_color=BLACK, size=12,
        bold=True, line_color=None, dash=None, line_w=1.0, rounded=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Cm(x), Cm(y), Cm(w), Cm(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_w)
        if dash:
            ln = shp.line._get_or_add_ln()
            d = ln.makeelement(qn('a:prstDash'), {'val': dash})
            ln.append(d)
    shp.shadow.inherit = False
    if text:
        set_text(shp, text, size=size, bold=bold, color=font_color)
    return shp


def arrow(slide, x1, y1, x2, y2, color=GREEN, w=2.2, dash=None):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                      Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(w)
    ln = conn.line._get_or_add_ln()
    if dash:
        ln.append(ln.makeelement(qn('a:prstDash'), {'val': dash}))
    head = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
    ln.append(head)
    conn.shadow.inherit = False
    return conn


def label(slide, x, y, w, h, text, size=10, color=DARKRED, bold=True):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    set_text(tb, text, size=size, bold=bold, color=color)
    return tb


# ============================================================
# 幻灯片 1：论文章节内容及组织结构图
# ============================================================
s = prs.slides.add_slide(BLANK)

# ---- 左列：第二章 相关理论与技术基础 ----
box(s, 0.8, 1.2, 5.2, 14.6, line_color=GRAY, dash="dash", line_w=1.2)
label(s, 0.9, 1.5, 5.0, 1.6, "第二章\n相关理论与技术基础", size=14, color=BLACK)
theory_items = ["藏语自然语言处理", "预训练语言模型", "图神经网络", "信息传播动力学"]
ty = 3.6
theory_boxes = []
for t in theory_items:
    theory_boxes.append(box(s, 1.3, ty, 4.2, 1.6, t, fill=PURPLE, font_color=WHITE, size=12))
    ty += 2.6

# ---- 中列：第三至六章 研究内容 ----
box(s, 7.0, 1.2, 19.4, 14.6, line_color=GRAY, dash="dash", line_w=1.2)
label(s, 7.2, 1.4, 19.0, 1.0, "第三至六章  研究内容", size=15, color=BLACK)

# 顶部统领：藏语语料与资源建设
box(s, 9.6, 2.7, 14.2, 1.5, "面向西藏区域舆情的藏语虚假信息语料库与检测基准构建",
    fill=BLUE, font_color=WHITE, size=12.5)

# 浅色内容底板
box(s, 8.0, 5.4, 17.6, 9.6, fill=TEAL_BG)

# 左：第三章 单语检测
box(s, 8.5, 6.2, 4.3, 8.0, "面向藏语文本\n语义特征的\n虚假信息\n检测方法研究",
    fill=GREEN, font_color=WHITE, size=12.5)
# 右上：第四章 多模态/传播结构检测
box(s, 14.4, 6.2, 10.4, 2.6, "融合多模态内容与传播结构特征的\n虚假信息检测方法研究",
    fill=GREEN, font_color=WHITE, size=12.5)
# 右下：第五、六章 溯源
box(s, 14.4, 11.2, 10.4, 2.6, "基于传播图推断的社交网络\n虚假信息传播溯源方法研究",
    fill=GREEN, font_color=WHITE, size=12.5)

# 支撑箭头：第二章 -> 研究内容
arrow(s, 5.5, 4.4, 7.0, 4.4, color=GREEN)
label(s, 5.45, 3.7, 1.6, 0.6, "支撑", size=10)
arrow(s, 5.5, 9.6, 7.0, 9.6, color=GREEN)
label(s, 5.45, 8.9, 1.6, 0.6, "支撑", size=10)
arrow(s, 5.5, 13.0, 7.0, 13.0, color=GREEN)
label(s, 5.45, 12.3, 1.6, 0.6, "支撑", size=10)

# 语料库 -> 内容底板（支撑）
arrow(s, 16.7, 4.2, 16.7, 5.4, color=GREEN, w=2.6)
label(s, 17.0, 4.4, 1.8, 0.6, "支撑", size=10)

# 第三章 <-> 第四章（特征互补）
arrow(s, 12.8, 7.5, 14.4, 7.5, color=GREEN, w=2.2)
label(s, 12.55, 6.7, 2.2, 0.6, "特征互补", size=9.5)
# 第四章 -> 第五六章（检测支撑溯源）
arrow(s, 19.6, 8.8, 19.6, 11.2, color=GREEN, w=2.6)
label(s, 19.9, 9.6, 1.8, 0.6, "支撑", size=10)

# ---- 右列：研究目标 ----
box(s, 28.4, 4.6, 4.4, 7.8, "西藏区域舆情\n场景下虚假\n信息的精准\n检测与溯源",
    fill=ORANGE, font_color=BLACK, size=13)
arrow(s, 26.4, 8.5, 28.4, 8.5, color=DARKRED, w=2.6)
label(s, 26.3, 7.8, 2.0, 0.6, "解决", size=10, color=DARKRED)

# 图题
label(s, 7.0, 16.4, 19.8, 1.0,
      "图 1-2  论文章节内容及组织结构图", size=14, color=BLACK)

# ============================================================
# 幻灯片 2：特征空间表达示意图
# ============================================================
s2 = prs.slides.add_slide(BLANK)

label(s2, 4.0, 0.6, 25.8, 1.0, "多源特征映射与特征空间中的虚假信息判别", size=16, color=BLACK)

# ---- 左：三类特征来源 ----
feat_items = [("藏语文本语义特征", "词向量 / 预训练编码"),
              ("用户行为特征", "账号画像 / 交互模式"),
              ("传播结构特征", "传播图拓扑 / 级联模式")]
fy = 3.2
targets = [7.4, 8.8, 10.2]   # 汇聚到融合模块左边缘的三个接入点
for (name, sub), ty_in in zip(feat_items, targets):
    box(s2, 1.2, fy, 6.6, 2.6, f"{name}\n（{sub}）", fill=PURPLE, font_color=WHITE, size=12)
    arrow(s2, 7.8, fy + 1.3, 9.6, ty_in, color=GREEN)
    fy += 4.4

# ---- 中：特征融合与映射 ----
box(s2, 9.6, 6.6, 5.6, 4.4, "多源特征融合\n与空间映射\nφ(·)", fill=BLUE, font_color=WHITE, size=13, rounded=True)
arrow(s2, 15.2, 8.8, 17.0, 8.8, color=GREEN, w=2.6)
label(s2, 15.0, 8.0, 2.2, 0.6, "映射", size=10)

# ---- 右：二维特征空间 ----
ox, oy = 18.0, 15.0        # 坐标原点(cm)
ax_w, ax_h = 13.0, 11.5    # 轴长
# 坐标轴
arrow(s2, ox, oy, ox + ax_w, oy, color=BLACK, w=1.5)
arrow(s2, ox, oy, ox, oy - ax_h, color=BLACK, w=1.5)
label(s2, ox + ax_w - 3.4, oy + 0.15, 4.0, 0.7, "特征维度 1", size=11, color=BLACK)
label(s2, ox - 1.0, oy - ax_h - 0.75, 4.0, 0.7, "特征维度 2", size=11, color=BLACK)

# 真实信息簇（绿色圆点，左下偏中）
true_pts = [(2.0, -2.2), (2.9, -3.0), (3.7, -2.0), (2.5, -4.0), (4.2, -3.3),
            (3.3, -4.6), (1.6, -3.4), (4.6, -2.4), (2.2, -5.0), (3.9, -4.2)]
for dx, dy in true_pts:
    c = s2.shapes.add_shape(MSO_SHAPE.OVAL, Cm(ox + dx), Cm(oy + dy), Cm(0.42), Cm(0.42))
    c.fill.solid(); c.fill.fore_color.rgb = GREEN
    c.line.color.rgb = WHITE; c.line.width = Pt(0.75)
    c.shadow.inherit = False

# 虚假信息簇（红色三角，右上）
fake_pts = [(7.6, -7.2), (8.5, -8.2), (9.4, -7.0), (8.0, -9.2), (9.8, -8.6),
            (10.6, -7.6), (8.9, -6.4), (10.2, -9.4), (7.2, -8.4), (9.1, -9.9)]
for dx, dy in fake_pts:
    t = s2.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Cm(ox + dx), Cm(oy + dy), Cm(0.46), Cm(0.46))
    t.fill.solid(); t.fill.fore_color.rgb = DARKRED
    t.line.color.rgb = WHITE; t.line.width = Pt(0.75)
    t.shadow.inherit = False

# 决策边界（虚线）
bnd = s2.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                              Cm(ox + 4.6), Cm(oy - 10.8), Cm(ox + 8.2), Cm(oy - 0.6))
bnd.line.color.rgb = BLUE
bnd.line.width = Pt(2.2)
ln = bnd.line._get_or_add_ln()
ln.append(ln.makeelement(qn('a:prstDash'), {'val': 'dash'}))
bnd.shadow.inherit = False
label(s2, ox + 4.2, oy - 11.6, 4.0, 0.6, "决策边界 f(x)=0", size=10.5, color=BLUE)

# 图例
lg = s2.shapes.add_shape(MSO_SHAPE.OVAL, Cm(ox + 9.4), Cm(oy - 11.3), Cm(0.42), Cm(0.42))
lg.fill.solid(); lg.fill.fore_color.rgb = GREEN
lg.line.color.rgb = WHITE; lg.line.width = Pt(0.75); lg.shadow.inherit = False
label(s2, ox + 9.8, oy - 11.45, 2.6, 0.6, "真实信息", size=10, color=BLACK)
lg2 = s2.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Cm(ox + 9.4), Cm(oy - 10.5), Cm(0.44), Cm(0.44))
lg2.fill.solid(); lg2.fill.fore_color.rgb = DARKRED
lg2.line.color.rgb = WHITE; lg2.line.width = Pt(0.75); lg2.shadow.inherit = False
label(s2, ox + 9.8, oy - 10.65, 2.6, 0.6, "虚假信息", size=10, color=BLACK)

# 图题
label(s2, 7.0, 17.3, 19.8, 1.0,
      "图 x-x  多源特征的特征空间表达与虚假信息判别示意图", size=14, color=BLACK)

prs.save("/tmp/claude-0/-home-user-lee2982/220fe41b-e429-5853-8938-8af1e127bf72/scratchpad/论文示意图_特征空间与章节结构.pptx")
print("saved OK")
