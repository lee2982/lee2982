# -*- coding: utf-8 -*-
"""对博士论文初稿docx进行定点修订：只修改文字run，不触碰公式(oMath)、图片与表格结构。"""
import docx, re, sys

SRC = "/root/.claude/uploads/4947d533-597b-5e76-b703-2179835f3757/cc9c8a24-_________________20260710_1.docx"
DST = "/home/user/lee2982/论文修改交付/02_修订版_面向西藏区域舆情_博士论文_2026-07-11.docx"
LOG = "/home/user/lee2982/论文修改交付/03_修订对照说明.md"

doc = docx.Document(SRC)

def replace_in_paragraph(p, old, new):
    """跨run精确替换，保留未涉及run的格式与oMath等非run元素。"""
    runs = p.runs
    full = "".join(r.text for r in runs)
    if old not in full:
        return False
    while old in full:
        idx = full.index(old)
        end = idx + len(old)
        # 定位受影响的runs
        pos = 0
        affected = []
        for r in runs:
            rlen = len(r.text)
            if pos + rlen > idx and pos < end:
                affected.append((r, pos))
            pos += rlen
        if not affected:
            return False
        first_r, first_pos = affected[0]
        # 在首个受影响run中放入替换文本，其余受影响部分清除
        pieces = []
        for r, rpos in affected:
            s = max(idx - rpos, 0)
            e = min(end - rpos, len(r.text))
            if r is first_r:
                r.text = r.text[:s] + new + (r.text[e:] if len(affected) == 1 else "")
            else:
                tail = r.text[e:] if (r, rpos) == affected[-1] else ""
                r.text = r.text[:0] + ("" if s == 0 else r.text[:s]) + tail
        runs = p.runs
        full = "".join(r.text for r in runs)
    return True

# ---------- 替换清单 ----------
R = []  # (类别, 旧, 新)
def add(cat, old, new):
    R.append((cat, old, new))

# A 类：在上述基础上+动词
add("A-病句", "在上述基础上认识，本文在后续研究中", "基于上述认识，本文在后续研究中")
add("A-病句", "在上述基础上认识，用户维度模型", "基于上述认识，用户维度模型")
add("A-病句", "在上述基础上机制判断，本文", "基于上述机制判断，本文")
add("A-病句", "在上述基础上判断，本文在后续研究中", "基于上述判断，本文在后续研究中")
add("A-病句", "在上述基础上设计，本文在不同维度之间", "在上述设计基础上，本文在不同维度之间")
# B 类：介词结构残缺
add("B-病句", "在社交媒体的广泛普及，信息传播方式", "随着社交媒体的广泛普及，信息传播方式")
add("B-病句", "在社交媒体成为信息传播的核心渠道，虚假信息", "在社交媒体成为信息传播核心渠道的背景下，虚假信息")
add("B-病句", "近年来，在深度伪造技术快速发展，面向", "近年来，随着深度伪造技术的快速发展，面向")
add("B-病句", "在结构缺失比例上升，所有方法", "随着结构缺失比例上升，所有方法")
add("B-病句", "在边缺失比例升高，各模型性能", "随着边缺失比例升高，各模型性能")
add("B-病句", "在传播边缺失比例上升，各模型性能", "随着传播边缺失比例上升，各模型性能")
add("B-病句", "在标注比例增加，三者差距", "随着标注比例增加，三者差距")
# C 类：本章以……问题
add("C-病句", "本章以西藏区域舆情场景下的社交网络虚假信息检测与溯源技术问题，系统说明",
    "本章围绕西藏区域舆情场景下的社交网络虚假信息检测与溯源技术问题，系统说明")
add("C-病句", "本章以后续模型构建所需的理论与技术基础展开论述", "本章围绕后续模型构建所需的理论与技术基础展开论述")
add("C-病句", "本章以后续模型构建所需的概念、语言和技术基础展开", "本章围绕后续模型构建所需的概念、语言和技术基础展开")
add("C-病句", "本章以 TSMMD 数据集的构建展开", "本章围绕 TSMMD 数据集的构建展开")
add("C-病句", "本章以 TSMMD 数据集的构建依据、数据来源、清洗去重、事实核查、标注体系、质量控制、统计划分与伦理合规进行了系统说明",
    "本章对 TSMMD 数据集的构建依据、数据来源、清洗去重、事实核查、标注体系、质量控制、统计划分与伦理合规进行了系统说明")
add("C-病句", "本章以西藏区域舆情中藏语局部形态线索易被稀释", "本章针对西藏区域舆情中藏语局部形态线索易被稀释")
add("C-病句", "本章以西藏区域舆情传播链观测不完整", "本章针对西藏区域舆情传播链观测不完整")
add("C-病句", "本章以区域舆情传播中“异常传播者如何识别、可疑源头如何排序”这一问题，提出",
    "本章针对区域舆情传播中“异常传播者如何识别、可疑源头如何排序”这一问题，提出")
# D 类：错字与冗字
add("D-错字", "并围绕比损失函数", "并通过对比损失函数")
add("D-错字", "采用了预训练—微调（预训练—微调）的两阶段策略", "采用了预训练—微调（Pre-training—Fine-tuning）的两阶段策略")
add("D-错字", "作也说明", "作一说明")
add("D-错字", "研究也也表明", "研究也表明")
add("D-错字", "相关内容将在2.2.4节中也说明", "相关内容已在2.2.4节中说明")
add("D-错字", "以为后续可疑传播者识别与溯源技术提供支撑", "为后续可疑传播者识别与源头溯源提供支撑")
add("D-错字", "如3.4节所述，根据融合发生的阶段", "如1.4.3节所述，根据融合发生的阶段")
add("D-错字", "提醒我们，虚假信息的接受", "表明，虚假信息的接受")
add("D-错字", "分别基于一系列关键深度学习技术之上", "分别建立在一系列关键深度学习技术之上")
add("D-错字", "，具体超参数设置见表 5-2。", "。")
add("D-错字", "内容证据仍需充分显露、传播结构仍需完全形成的早期阶段", "内容证据尚未充分显露、传播结构尚未完全形成的早期阶段")
# E 类：元话语
add("E-元话语", "参照样本论文在模型章节中设置“关键问题解决方案总结”的写法，本文将",
    "为使问题建模、网络设计与实验验证相互对应，本文将")
add("E-元话语", "而是覆盖外审意见中关注的低资源语言、多模态预训练、动态图传播和大模型推理四类近期方向",
    "而是覆盖低资源语言、多模态预训练、动态图传播和大模型推理四类近期研究方向")
add("E-元话语", "针对评审专家提出的泛化能力验证不足问题，本文将泛化验证明确拆分为",
    "为系统检验泛化能力，本文将泛化验证明确拆分为")
# F 类：术语——“溯源技术”机械替换修复
add("F-术语", "实现可解释的传播者识别与溯源技术？", "实现可解释的传播者识别与源头候选排序？")
add("F-术语", "使异常传播者识别与溯源技术两个目标", "使异常传播者识别与源头溯源两个目标")
add("F-术语", "异常传播者伪装和溯源技术不确定的问题", "异常传播者伪装和源头候选不确定的问题")
add("F-术语", "审慎地降格为“溯源技术”", "审慎地降格为“源头候选排序”")
add("F-术语", "系统输出包括虚假概率、溯源技术和关键证据提示", "系统输出包括虚假概率、溯源候选排序结果和关键证据提示")
add("F-术语", "输出：用户可疑度分数 Su 与溯源技术 R", "输出：用户可疑度分数 Su 与溯源候选列表 R")
add("F-术语", "生成 Top-K 溯源技术 R", "生成 Top-K 溯源候选列表 R")
add("F-术语", "可用于溯源技术的稳定信号", "可用于溯源分析的稳定信号")
add("F-术语", "进一步服务溯源技术解释", "进一步服务溯源解释")
add("F-术语", "进而实现可疑传播者识别与溯源技术。", "进而实现可疑传播者识别与源头候选排序。")
add("F-术语", "6.5.2 溯源技术", "6.5.2 源头候选排序")
add("F-术语", "7.4.3 溯源技术性能", "7.4.3 源头候选排序性能")
add("F-术语", "进而服务于溯源技术。", "进而服务于源头候选排序。")
add("F-术语", "该定义使候选排序结果成为溯源技术，", "该定义使候选排序结果成为溯源线索，")
add("F-术语", "并完成可疑传播者识别和溯源技术。", "并完成可疑传播者识别和源头候选排序。")
add("F-术语", "对应可疑传播者识别概率p_i和溯源技术得分S_u", "对应可疑传播者识别概率p_i和溯源候选得分S_u")
add("F-术语", "用户可信度表示能够转化为溯源技术信号", "用户可信度表示能够转化为溯源排序信号")
add("F-术语", "异常传播者识别和溯源技术有助于将内容判别结果", "异常传播者识别和源头候选排序有助于将内容判别结果")
add("F-术语", "异常传播者识别和溯源技术仅能用于生成候选优先级", "异常传播者识别和源头候选排序仅能用于生成候选优先级")
add("F-术语", "对于异常账号识别和溯源技术结果", "对于异常账号识别和溯源候选排序结果")
add("F-术语", "提出多视图用户异常检测与溯源技术框架", "提出多视图用户异常检测与源头候选排序框架")
add("F-术语", "转化为面向候选排序的候选优先级", "转化为面向源头溯源的候选优先级")
# G 类：其他术语统一
add("G-术语", "F1 分数（F1 值）", "F1 值（F1-score）")
add("G-术语", "以执行二元分类", "以执行二分类")
add("G-术语", "跨语言跨文化知识 grounding", "跨语言跨文化知识对齐（knowledge grounding）")
add("G-术语", "降幅为4.8%。", "降幅为 4.8 个百分点。")
# H 类：重复内容删减
add("H-重复", "；Wu等人[26]提出的多模态共注意力网络（MCAN）则利用交叉注意力机制学习图文之间的细粒度对应关系，取得了较好效果。", "。")
add("H-重复", "，Han 等[96]则将误信息检测重构为大模型辩论式验证任务。", "。")
# I 类：编号与图注
add("I-编号", "表 7-1b 事件级有效样本量与候选排序复核口径（复核口径）", "表 3-6 事件级有效样本量与候选排序复核口径（复核口径）")
add("I-编号", "图 7-4 参数敏感性分析（边丢弃率，TUI-CL）", "图 7-4 不同边丢弃率下各结构分析模型的鲁棒性对比")
add("I-编号", "附录B 实验数据与复现材料补齐清单", "附录A 实验数据与复现材料补齐清单")
add("I-编号", "协议性分析或结论边界表述。实验数据与复现材料补齐清单", "协议性分析或结论边界表述。")
# J 类：RQ 编号统一（第八章对齐第一章 RQ1–RQ5）
add("J-一致性", "针对第一章提出的四个研究问题", "针对第一章提出的五个研究问题（其中 RQ1 作为内容侧子问题并入 RQ2 一并回答）")
add("J-一致性", "（1）RQ1（内容维度）：", "（1）RQ1—RQ2（内容维度）：")
add("J-一致性", "（2）RQ2（结构维度）：", "（2）RQ3（结构维度）：")
add("J-一致性", "（3）RQ3（用户维度）：", "（3）RQ4（用户维度）：")
add("J-一致性", "（4）RQ4（协同维度）：", "（4）RQ5（协同维度）：")
# K 类：封面与格式
add("K-格式", "博士毕业论文", "博士学位论文")
add("K-格式", "专 业 名 称：电子与信息领域", "专 业 名 称：电子信息")
add("K-格式", "专业名称为电子与信息（领域）", "专业名称为电子信息")
# L 类：句式疏通
add("L-病句", "由以下部分构成单模态特征编码、分层跨模态胶囊融合、分类与重构三个模块",
    "由单模态特征编码、分层跨模态胶囊融合、分类与重构三个模块构成")
add("L-病句", "由以下部分构成三个核心组件：", "由三个核心组件构成：")
add("L-病句", "本文同步采集其多维度数据，由以下部分构成：", "本文同步采集其多维度数据，包括以下三类：")
add("L-病句", "如表 7-4 与图 7-2共同表明，", "表 7-4 与图 7-2 共同表明，")
add("L-病句", "如表 7-5 与图 7-4表明，", "表 7-5 与图 7-4 表明，")
add("L-病句", "如表 7-9 与图 7-7 显示，", "表 7-9 与图 7-7 显示，")

# ---------- 执行替换 ----------
applied, missed = [], []
paras = list(doc.paragraphs)
# 表格内段落也纳入
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            paras.extend(c.paragraphs)

for cat, old, new in R:
    hit = False
    for p in paras:
        if old in p.text:
            if replace_in_paragraph(p, old, new):
                hit = True
    (applied if hit else missed).append((cat, old, new))

# ---------- 悬空空格修复：初始化能力 + 多空格 + 。 ----------
fixed_space = 0
for p in paras:
    if "初始化能力" in p.text and re.search(r"初始化能力\s+。", p.text):
        for r in p.runs:
            if re.search(r"\s+。", r.text):
                r.text = re.sub(r"\s+。", "。", r.text)
                fixed_space += 1
        # 若空格与句号跨run
        full = "".join(r.text for r in p.runs)
        if re.search(r"初始化能力\s+。", full):
            m = re.search(r"初始化能力(\s+)。", full)
            replace_in_paragraph(p, "初始化能力" + m.group(1) + "。", "初始化能力。")
            fixed_space += 1

# ---------- 段落断裂合并：公开用户 / 画像和历史行为数据 ----------
merged = False
body_paras = doc.paragraphs
for i, p in enumerate(body_paras):
    if p.text.strip().endswith("所有参与传播的用户的公开用户") and i + 1 < len(body_paras):
        nxt = body_paras[i + 1]
        if nxt.text.strip().startswith("画像和历史行为数据"):
            replace_in_paragraph(p, "所有参与传播的用户的公开用户",
                                 "所有参与传播用户的公开画像和历史行为数据。")
            el = nxt._element
            el.getparent().remove(el)
            merged = True
            break

# ---------- 标题样式修复 ----------
style_fixes = []
def set_style(text_exact, style_name):
    for p in doc.paragraphs:
        if p.text.strip() == text_exact:
            old_style = p.style.name if p.style else "?"
            try:
                p.style = doc.styles[style_name]
                style_fixes.append((text_exact, old_style, style_name))
            except KeyError:
                # 找同类标题的样式对象
                for q in doc.paragraphs:
                    if q.style and q.style.name == style_name:
                        p.style = q.style
                        style_fixes.append((text_exact, old_style, style_name))
                        break
            return

set_style("第七章 综合实验设计与分析", "Heading 1")
set_style("3.1.1 独特的书写系统", "Heading 3")

doc.save(DST)

# ---------- 写修订说明 ----------
with open(LOG, "w", encoding="utf-8") as f:
    f.write("# 修订对照说明\n\n")
    f.write("**原稿**：面向西藏区域舆情_插图润色终稿_2026-07-08.docx\n")
    f.write("**修订稿**：02_修订版_面向西藏区域舆情_博士论文_2026-07-11.docx\n")
    f.write("**修订原则**：只做定点文字修订与标题样式修复，不改动公式、图片、表格结构与参考文献位置；"
            "所有修改逐条列示如下，供作者与导师核对。\n\n")
    f.write(f"## 一、已应用的文字修订（共 {len(applied)} 条）\n\n")
    f.write("| 类别 | 原文 | 修改后 |\n|---|---|---|\n")
    for cat, old, new in applied:
        f.write(f"| {cat} | {old} | {new} |\n")
    f.write(f"\n## 二、标题样式修复（共 {len(style_fixes)} 条）\n\n")
    for t, o, n in style_fixes:
        f.write(f"- “{t}”：{o} → {n}（修复后请在 Word 中更新目录域）\n")
    if merged:
        f.write("\n## 三、段落断裂合并\n\n- 3.5.1 “用户数据：……公开用户 / 画像和历史行为数据”两段合并为一段。\n")
    f.write(f"\n## 四、悬空空格修复：{fixed_space} 处（1.4.1 “初始化能力　　。”）\n")
    if missed:
        f.write(f"\n## 五、未命中的替换（原文未找到，可能已被其他修改覆盖，共 {len(missed)} 条）\n\n")
        for cat, old, new in missed:
            f.write(f"- [{cat}] {old}\n")
    f.write("\n## 六、需作者手工完成的修改（脚本不代劳）\n\n")
    f.write("1. 填写导师姓名及职称（封面、英文页、致谢共 3 处）、基金信息、攻读期间成果清单。\n")
    f.write("2. 在 Word 中更新目录域（F9），并按东南大学模板补插图目录、表格目录与缩略词表。\n")
    f.write("3. 统一式(6-10)三处候选得分定义（涉及公式对象，须人工改公式）。\n")
    f.write("4. 将 1.8 节两组“补丁式”段落分别并入第二、三章；将 6.1.2 三段挑战移回该小节。\n")
    f.write("5. 调整图 2-1、图 4-2 位置；清理表 1-4a/3-4a/4-3a/4-4a/5-2a/7-1a/7-2a 等字母后缀编号。\n")
    f.write("6. 调整后置部分顺序为：致谢 → 参考文献 → 附录 → 作者攻读学位期间成果；“数据可用性声明”并入附录。\n")

print(f"APPLIED={len(applied)} MISSED={len(missed)} STYLE={len(style_fixes)} MERGED={merged} SPACE={fixed_space}")
for cat, old, _ in missed:
    print("MISS:", cat, old[:50])
