# -*- coding: utf-8 -*-
"""
生成可编辑示意图 PPTX（对象化：文本框/模块/箭头/图例均未合并为图片）。
视觉规范：白底；深蓝 #2F5597；蓝灰 #6B7C93；浅蓝 #D9E5F2；强调橙 #E67E22；文字 #333333。
含 5 张幻灯片：CTMC-Net、TUI-CL、TMUFD、三维协同框架、系统架构图（七层）。
图号图题由 Word 题注管理，不写入图内。运行：python build_pptx.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
import os

DEEP  = RGBColor(0x2F, 0x55, 0x97)
GRAY  = RGBColor(0x6B, 0x7C, 0x93)
LIGHT = RGBColor(0xD9, 0xE5, 0xF2)
ORANGE= RGBColor(0xE6, 0x7E, 0x22)
TEXT  = RGBColor(0x33, 0x33, 0x33)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CN_FONT = "Microsoft YaHei"   # 若无则自动回退思源黑体/黑体
EN_FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def _setfont(run, size, color, bold, font):
    run.font.size = Pt(size); run.font.bold = bold
    run.font.color.rgb = color; run.font.name = font
    # 中文字体
    rpr = run._r.get_or_add_rPr()
    ea = rpr.makeelement(qn('a:ea'), {'typeface': CN_FONT}); rpr.append(ea)

def box(slide, x, y, w, h, text, fill=GRAY, line=None, txt=WHITE,
        size=12, bold=True, shape=MSO_SHAPE.ROUNDED_RECTANGLE, font=CN_FONT):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line; sp.line.width = Pt(2.0)
    sp.shadow.inherit = False
    tf = sp.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Pt(4); tf.margin_right = Pt(4)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    for i, line_ in enumerate(text.split("\n")):
        para = p if i == 0 else tf.add_paragraph()
        para.alignment = PP_ALIGN.CENTER
        r = para.add_run(); r.text = line_
        _setfont(r, size if i == 0 else size-2, txt, bold if i == 0 else False, font)
    return sp

def label(slide, x, y, w, h, text, size=13, color=TEXT, bold=True, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, line_ in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line_
        _setfont(r, size, color, bold, CN_FONT)
    return tb

def arrow(slide, x1, y1, x2, y2, color=GRAY, w=1.75, dashed=False):
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                    Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = color; cn.line.width = Pt(w)
    le = cn.line._get_or_add_ln()
    tail = le.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
    le.append(tail)
    if dashed:
        d = le.makeelement(qn('a:prstDash'), {'val': 'dash'}); le.insert(0, d)
    return cn

def title(slide, text):
    label(slide, 0.4, 0.18, 12.5, 0.5, text, size=17, color=DEEP, bold=True)

def mapbar(slide, text):
    # 右上角"映射条"：对应章节/输入/输出/验证实验
    b = box(slide, 9.5, 0.75, 3.5, 1.15, text, fill=LIGHT, txt=TEXT,
            size=9.5, bold=False, shape=MSO_SHAPE.RECTANGLE)
    b.line.color.rgb = GRAY; b.line.width = Pt(0.75)
    return b

def legend(slide, y=6.95):
    items = [("普通模块", GRAY), ("较强/编码模块", DEEP), ("核心创新模块", ORANGE),
             ("辅助/边界", LIGHT), ("概念接口(虚线,待实现)", WHITE)]
    x = 0.4
    for name, col in items:
        sw = box(slide, x, y, 0.28, 0.2, "", fill=col if col != WHITE else WHITE,
                 shape=MSO_SHAPE.RECTANGLE)
        if col == WHITE:
            sw.line.color.rgb = GRAY; sw.line.width = Pt(1.0); sw.line.dash_style = None
        label(slide, x+0.33, y-0.08, 2.6, 0.35, name, size=9, color=TEXT, bold=False)
        x += 2.55

# ============================================================= Slide 1: CTMC-Net
s = prs.slides.add_slide(BLANK); title(s, "CTMC-Net：藏语形态保真与跨模态胶囊路由内容检测模型")
mapbar(s, "对应章节：第4章\n输入：藏语/藏汉文本 + 帖子图像\n输出：虚假概率 + 图文关系证据\n验证：表4-5/4-7，7.2.2 分桶")
# 输入
box(s, 0.5, 1.6, 2.1, 0.8, "藏语/藏汉混合文本\n(规范化+tokenizer)", fill=GRAY, size=10)
box(s, 0.5, 3.4, 2.1, 0.8, "帖子图像\n(区域特征)", fill=GRAY, size=10)
# 编码
box(s, 3.1, 1.6, 2.2, 0.8, "藏语适配 Transformer\n文本编码", fill=DEEP, size=10)
box(s, 3.1, 3.4, 2.2, 0.8, "视觉编码器\n(ResNet/ViT 区域)", fill=DEEP, size=10)
# 初级胶囊
box(s, 5.8, 2.5, 1.9, 1.0, "初级胶囊生成\n(文本跨度/视觉区域)", fill=ORANGE, line=ORANGE, size=10)
# 路由(创新)
box(s, 8.0, 2.5, 2.2, 1.0, "两级跨模态\n动态路由(创新)", fill=ORANGE, line=ORANGE, size=11)
# 决策胶囊 + 分类/重构
box(s, 10.5, 1.7, 2.3, 0.8, "真实性判别胶囊\n→ 分类器", fill=DEEP, size=10)
box(s, 10.5, 3.3, 2.3, 0.8, "重构约束(训练态)\nL=L_cls+βL_recon", fill=GRAY, size=9.5)
box(s, 10.5, 5.0, 2.3, 0.7, "输出：虚假概率\n+图文关系证据", fill=ORANGE, line=ORANGE, size=10)
for (x1,y1,x2,y2) in [(2.6,2.0,3.1,2.0),(2.6,3.8,3.1,3.8),
                      (5.3,2.0,5.8,2.8),(5.3,3.8,5.8,3.2),
                      (7.7,3.0,8.0,3.0),(10.2,3.0,10.5,2.1),
                      (10.2,3.0,10.5,3.7),(11.65,2.5,11.65,3.3),(11.65,4.1,11.65,5.0)]:
    arrow(s, x1,y1,x2,y2)
label(s, 3.1, 5.2, 6.5, 0.6, "训练态含重构分支；推理态仅前向（分类器输出）。张量维度(r,m,n,d)与式(4-x)一致。",
      size=10, color=TEXT, bold=False)
legend(s)

# ============================================================= Slide 2: TUI-CL
s = prs.slides.add_slide(BLANK); title(s, "TUI-CL：传播观测不确定性感知的图对比学习结构模型")
mapbar(s, "对应章节：第5章\n输入：事件传播图(可观测子图)\n输出：结构表示 + 结构置信度\n验证：表5-4/5-5，图5-4 缺边曲线")
box(s, 0.5, 3.0, 1.9, 1.0, "观测传播图\nG=(V,E,X)", fill=GRAY, size=10)
# 阶段一：对比预训练
label(s, 3.0, 1.35, 4.5, 0.4, "阶段一：自监督对比预训练", size=12, color=DEEP)
box(s, 3.0, 1.8, 2.0, 0.75, "边推断→边丢弃\n视图1(创新)", fill=ORANGE, line=ORANGE, size=10)
box(s, 3.0, 3.4, 2.0, 0.75, "边推断→边丢弃\n视图2(创新)", fill=ORANGE, line=ORANGE, size=10)
box(s, 5.4, 2.6, 1.9, 0.9, "共享 GNN 编码器\n(2层, d=128)", fill=DEEP, size=10)
box(s, 7.6, 2.6, 1.7, 0.9, "投影头 +\nNT-Xent(τ=0.5)", fill=DEEP, size=10)
# 阶段二：微调
label(s, 9.7, 1.35, 3.3, 0.4, "阶段二：有监督微调", size=12, color=DEEP)
box(s, 9.7, 2.6, 1.6, 0.9, "分类头", fill=DEEP, size=11)
box(s, 11.5, 2.6, 1.5, 0.9, "输出:虚假/真实\n+结构置信度", fill=ORANGE, line=ORANGE, size=9.5)
for (x1,y1,x2,y2) in [(2.4,3.3,3.0,2.2),(2.4,3.7,3.0,3.7),
                      (5.0,2.2,5.4,2.9),(5.0,3.8,5.4,3.2),
                      (7.3,3.05,7.6,3.05),(9.3,3.05,9.7,3.05),(11.3,3.05,11.5,3.05)]:
    arrow(s, x1,y1,x2,y2)
box(s, 3.0, 5.1, 9.9, 0.9,
    "评价层显式区分：随机缺边(已测: 0/50/70%→F1 0.835/0.761/0.702)  vs  非随机压力测试(早期/高中心节点删除、时间截断、噪边、跨平台断裂 = 待测)",
    fill=LIGHT, txt=TEXT, size=10, bold=False, shape=MSO_SHAPE.RECTANGLE)
legend(s)

# ============================================================= Slide 3: TMUFD
s = prs.slides.add_slide(BLANK); title(s, "TMUFD：多维用户行为的可疑传播者辨识与源头候选排序模型")
mapbar(s, "对应章节：第6章\n输入：用户静态/动态/社交特征\n输出：可疑得分 + 源头候选顺序\n验证：表6-2/6-3/6-4")
box(s, 0.5, 1.5, 2.1, 0.7, "静态画像特征", fill=GRAY, size=10)
box(s, 0.5, 2.8, 2.1, 0.7, "动态行为序列", fill=GRAY, size=10)
box(s, 0.5, 4.1, 2.1, 0.7, "社交结构特征", fill=GRAY, size=10)
box(s, 3.1, 2.8, 2.2, 0.9, "阶段一:内在行为融合\n(注意力)", fill=ORANGE, line=ORANGE, size=10)
box(s, 5.7, 2.8, 2.2, 0.9, "阶段二:社会角色融合\n(注意力,创新)", fill=ORANGE, line=ORANGE, size=10)
box(s, 8.3, 2.8, 2.0, 0.9, "共享用户表示", fill=DEEP, size=11)
# 双头
box(s, 10.7, 1.6, 2.3, 0.9, "分类头→可疑传播者\n辨识(F1)", fill=DEEP, size=10)
box(s, 10.7, 3.9, 2.3, 1.0, "排序头→源头候选顺序\n(Acc@K/MRR)\n仅复核优先级,不定责", fill=ORANGE, line=ORANGE, size=9.5)
for (x1,y1,x2,y2) in [(2.6,1.85,3.1,3.0),(2.6,3.15,3.1,3.25),(2.6,4.45,3.1,3.5),
                      (5.3,3.25,5.7,3.25),(7.9,3.25,8.3,3.25),
                      (10.3,3.25,10.7,2.05),(10.3,3.25,10.7,4.4)]:
    arrow(s, x1,y1,x2,y2)
label(s, 3.1, 5.4, 8.0, 0.6, "两输出共享用户表示，但评价口径与责任含义分离：分类=是否异常；排序=事件级人工复核优先级。",
      size=10, color=TEXT, bold=False)
legend(s)

# ============================================================= Slide 4: 三维框架
s = prs.slides.add_slide(BLANK); title(s, "内容—结构—用户三维证据协同框架（第7章，含概念接口边界）")
mapbar(s, "对应章节：第7章\n输入：三分支校准输出+可观测掩码\n输出：融合概率+人工复核候选\n验证：表7-6(点估计),去维度消融待补")
box(s, 0.6, 1.7, 2.4, 0.9, "CTMC-Net\n内容证据(F1 .886)", fill=ORANGE, line=ORANGE, size=10)
box(s, 0.6, 3.1, 2.4, 0.9, "TUI-CL\n结构证据(F1 .835)", fill=ORANGE, line=ORANGE, size=10)
box(s, 0.6, 4.5, 2.4, 0.9, "TMUFD\n用户证据(F1 .845)", fill=ORANGE, line=ORANGE, size=10)
box(s, 3.6, 3.1, 2.0, 0.9, "概率校准\n(温度/ECE)", fill=DEEP, size=10)
box(s, 6.1, 2.7, 2.3, 1.6, "门控融合网络\nα_c+α_s+α_u=1\n+可观测掩码", fill=DEEP, size=11)
box(s, 9.0, 2.9, 2.1, 1.2, "融合概率\n(F1 .921,点估计)\n互补纠错:待证", fill=ORANGE, line=ORANGE, size=10)
box(s, 11.4, 2.9, 1.6, 1.2, "人工复核\n+审计日志", fill=GRAY, size=10)
for (x1,y1,x2,y2) in [(3.0,2.15,3.6,3.3),(3.0,3.55,3.6,3.55),(3.0,4.95,3.6,3.8),
                      (5.6,3.55,6.1,3.5),(8.4,3.5,9.0,3.5),(11.1,3.5,11.4,3.5)]:
    arrow(s, x1,y1,x2,y2)
# 概念接口(虚线)
arrow(s, 1.8, 2.6, 1.8, 3.1, color=GRAY, dashed=True)
arrow(s, 1.8, 4.0, 1.8, 4.5, color=GRAY, dashed=True)
label(s, 3.4, 5.6, 9.0, 0.8,
      "实线=已实现决策级融合；虚线=概念接口A/B(内容→结构、结构→候选，待实现/消融核验，与表1-6一致)。\n"
      "'不可观测'经掩码降权，不编码为'低风险'。融合高于单维仅点估计，去维度消融/错误集合交叉待复算。",
      size=10, color=TEXT, bold=False)
legend(s)

# ============================================================= Slide 5: 系统架构(七层)
s = prs.slides.add_slide(BLANK); title(s, "西藏区域舆情虚假信息检测与溯源系统架构（七层，原型边界）")
layers = [
    ("① 数据源层", "微博/公众号公开帖 · 权威辟谣平台 · 图文/传播/用户元数据", GRAY),
    ("② 数据采集与治理层", "关键词爬取 · 辟谣回溯 · 清洗去重 · 近重复去除 · 事件级划分 · 匿名化", DEEP),
    ("③ 特征处理层", "藏语规范化/tokenizer · 图像区域特征 · 传播图快照 · 用户行为聚合(缓存)", DEEP),
    ("④ 模型服务层", "CTMC-Net(内容) · TUI-CL(结构) · TMUFD(用户) · 概率校准", ORANGE),
    ("⑤ 证据融合与风险分析层", "门控融合+可观测掩码 · 风险分级 · 候选排序 · 证据片段抽取", ORANGE),
    ("⑥ 人工复核与审计层", "风险等级/证据/候选/不确定性展示 · 复核结论回流 · 审计日志(版本/输入哈希/申诉)", GRAY),
    ("⑦ 应用层", "舆情研判 · 分级预警 · 复核优先级(不定责) · 漂移监控", GRAY),
]
y = 1.15; h = 0.72; gap = 0.11
for name, desc, col in layers:
    box(s, 0.7, y, 3.0, h, name, fill=col, size=12,
        txt=TEXT if col == LIGHT else WHITE)
    d = box(s, 3.9, y, 8.6, h, desc, fill=LIGHT, txt=TEXT, size=10, bold=False,
            shape=MSO_SHAPE.RECTANGLE); d.line.color.rgb = GRAY; d.line.width = Pt(0.75)
    if y > 1.15:
        arrow(s, 2.2, y-gap-0.01, 2.2, y, color=GRAY)
    y += h + gap
# 离线/在线分区 + 数据库 + 原型边界
label(s, 12.6, 1.9, 0.7, 2.0, "离\n线\n训\n练", size=11, color=DEEP)
label(s, 12.6, 4.2, 0.7, 2.0, "在\n线\n推\n理", size=11, color=ORANGE)
box(s, 0.7, 6.85, 11.8, 0.5,
    "数据库/模型库/日志库贯穿各层 ｜ 虚线边界：系统为原型(未长期在线部署)，效率/漂移/并发指标待实测",
    fill=WHITE, txt=TEXT, size=9.5, bold=False, shape=MSO_SHAPE.RECTANGLE).line.color.rgb = GRAY

out = os.path.join(os.path.dirname(__file__), "示意图.pptx")
prs.save(out)
print("saved:", out, "| slides:", len(prs.slides._sldIdLst))
