# -*- coding: utf-8 -*-
"""对 条件核对 表的公式做独立求值，与手工预期值比对。
LibreOffice 在本环境无法启动，故自行实现 SUMIFS / COUNTIFS / SUMPRODUCT 的语义。"""
import re, shutil, datetime
from openpyxl import load_workbook

SRC = "docs/成果台账_正高级实验师.xlsx"
TMP = "/tmp/claude-0/-home-user-lee2982/77609b74-ea65-5f43-95f8-d616a98fe443/scratchpad/verify.xlsx"

# ---------- 1. 写入测试数据 ----------
shutil.copy(SRC, TMP)
wb = load_workbook(TMP)
lg = wb["成果台账"]
for i in range(1, 12):          # 清掉示例行
    lg.cell(2, i).value = None

ROWS = [
 # 日期, 类别, 名称, 排名, 单位, 层级, 状态, 数量
 ("2021-03-01","实验课程","数据结构实验","第一","西藏民族大学","校级","已完成",4),
 ("2023-03-01","实验课程","数据库原理实验","第一","西藏民族大学","校级","已完成",6),
 ("2021-09-01","实验室人时数","计算机基础实验室","第一","西藏民族大学","校级","已完成",30000),
 ("2024-09-01","实验室人时数","计算机基础实验室","第一","西藏民族大学","校级","已完成",25000),
 # 培训：一条在办法生效前(不计)，两条在生效后(计)
 ("2022-06-01","培训讲座演练","实验室安全培训","第一","西藏民族大学","校级","已完成",5),
 ("2023-06-01","培训讲座演练","危化品应急演练","第一","西藏民族大学","校级","已完成",4),
 ("2024-06-01","培训讲座演练","仪器操作规范讲座","第一","西藏民族大学","校级","已完成",4),
 # 论文：4条，只有2条应计入(独立/第一 + 藏民大 + 已见刊 + 高水平层级)
 ("2028-06-01","论文","P4 藏语Tokenization审计","第一","西藏民族大学","EI","已见刊",1),
 ("2028-09-01","论文","P7 三维融合","独立","西藏民族大学","SCI三区","已见刊",1),
 ("2028-12-01","论文","P6 TSMMD数据集","第二","西藏民族大学","CSSCI","已见刊",1),   # 排名不符
 ("2027-05-01","论文","P1 CTMC-Net","第一","东南大学","SCI三区","已见刊",1),        # 单位不符
 ("2029-01-01","论文","P8 AIGC检测","第一","西藏民族大学","SCI二区","已录用",1),     # 未见刊
 # 项目
 ("2027-09-01","项目","国社科西部项目","第一","西藏民族大学","国家级","在研",1),
 ("2029-06-01","项目","区教育厅项目","第一","西藏民族大学","厅局级","已结项",1),
 # 专利：2条授权，1条排名不符
 ("2027-12-01","发明专利","Z2 跨模态胶囊路由","第一","西藏民族大学","校级","已授权",1),
 ("2029-06-01","发明专利","Z5 门控融合","第三","西藏民族大学","校级","已授权",1),
 # 学术会议
 ("2027-07-01","学术会议","全国信息检索学术会议","第一","西藏民族大学","省部级","已完成",1),
 # 公共服务
 ("2026-09-01","公共服务","担任班主任","第一","西藏民族大学","校级","已完成",2),
]
for j, rec in enumerate(ROWS, start=2):
    d = datetime.datetime.strptime(rec[0], "%Y-%m-%d")
    lg.cell(j,1).value = d
    for i, v in enumerate(rec[1:], start=2):
        lg.cell(j,i).value = v
wb.save(TMP)

# ---------- 2. 求值器 ----------
wb2 = load_workbook(TMP)
lg2, ck2 = wb2["成果台账"], wb2["条件核对"]

def col(letter):
    """取 成果台账 某列 2..150 行的值列表"""
    idx = ord(letter) - 64
    return [lg2.cell(r, idx).value for r in range(2, 151)]

RANGE = re.compile(r"成果台账!\$([A-K])\$2:\$\1\$150")

def series(txt):
    m = RANGE.fullmatch(txt.strip())
    return col(m.group(1)) if m else None

def eq_mask(rng_txt, lit):
    return [1 if (v is not None and str(v) == lit) else 0 for v in series(rng_txt)]

def split_top(s, sep):
    """按顶层分隔符切分，忽略括号与引号内部"""
    out, depth, q, cur = [], 0, False, ""
    for ch in s:
        if ch == '"':
            q = not q
        if not q:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == sep and depth == 0:
                out.append(cur); cur = ""; continue
        cur += ch
    out.append(cur)
    return out

def strip_outer(s):
    """若整串被一对括号包裹则剥掉；反复剥到不能剥为止"""
    s = s.strip()
    while s.startswith("(") and s.endswith(")"):
        depth = 0
        for i, ch in enumerate(s):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and i != len(s) - 1:
                    return s          # 首括号不与末括号配对，不能剥
        s = s[1:-1].strip()
    return s


def eval_term(t):
    """(range="lit") 或 ((r="a")+(r="b")) → 0/1 向量"""
    t = t.strip()
    if len(split_top(t, "+")) == 1:
        t = strip_outer(t)
    parts = split_top(t, "+")
    if len(parts) > 1:
        vecs = [eval_term(p) for p in parts]
        return [min(1, sum(x)) for x in zip(*vecs)]
    m = re.fullmatch(r'\(?(成果台账!\$[A-K]\$2:\$[A-K]\$150)="([^"]*)"\)?', t)
    if not m:
        raise ValueError(f"无法解析项: {t!r}")
    return eq_mask(m.group(1), m.group(2))

def sumproduct(args):
    factors = split_top(args, "*")
    vecs = [eval_term(f) for f in factors]
    return sum(
        1 if all(v[i] for v in vecs) else 0
        for i in range(149)
    ) if all(set(v) <= {0,1} for v in vecs) else None

def criteria_match(vals, crit):
    if crit.startswith('">="&DATE('):
        y,mo,d = map(int, re.findall(r"\d+", crit))
        cut = datetime.datetime(y,mo,d)
        return [1 if (isinstance(v, datetime.datetime) and v >= cut) else 0 for v in vals]
    lit = crit.strip().strip('"')
    return [1 if (v is not None and str(v) == lit) else 0 for v in vals]

def eval_formula(f):
    f = f.lstrip("=")
    if f.startswith("SUMIFS("):
        args = split_top(f[len("SUMIFS("):-1], ",")
        srange = series(args[0])
        masks = [criteria_match(series(args[i]), args[i+1]) for i in range(1, len(args), 2)]
        return sum(srange[i] or 0 for i in range(149) if all(m[i] for m in masks))
    if f.startswith("COUNTIFS("):
        args = split_top(f[len("COUNTIFS("):-1], ",")
        masks = [criteria_match(series(args[i]), args[i+1]) for i in range(0, len(args), 2)]
        return sum(1 for i in range(149) if all(m[i] for m in masks))
    if f.startswith("SUMPRODUCT("):
        return sumproduct(f[len("SUMPRODUCT("):-1])
    if f.startswith("IF(AND("):
        inner = f[len("IF(AND("):]
        conds_part, rest = inner.split("),", 1) if False else (None, None)
        # 手工拆：找到 AND(...) 的闭合
        depth, i = 1, len("IF(AND(")
        while depth:
            if f[i] == "(": depth += 1
            elif f[i] == ")": depth -= 1
            i += 1
        conds = split_top(f[len("IF(AND("):i-1], ",")
        outs = split_top(f[i+1:-1], ",")
        ok = all(eval_formula("=" + c.split(">")[0]) > float(c.split(">")[1]) for c in conds)
        return outs[0 if ok else 1].strip().strip('"')
    raise ValueError(f"未支持的公式: {f[:60]}")

# ---------- 3. 比对 ----------
EXPECT = {
 "E6":  (10,     "实验课程 4+6"),
 "E7":  (55000,  "人时数 30000+25000"),
 "E8":  (8,      "培训仅计 2023-05-08 之后的 4+4，2022 年那条 5 次不计"),
 "E9":  (2,      "论文仅 P4(第一/藏民大/已见刊/EI) 与 P7(独立/SCI三区) 计入；第二作者、东大署名、未见刊三条均剔除"),
 "E11": ("已满足","国家级在研 + 厅局级已结项"),
 "E16": (1,      "专利仅 Z2(第一) 计入，Z5(第三) 剔除"),
 "E17": (0,      "无学科竞赛记录"),
 "E21": (1,      "省部级学术会议 1 次"),
 "E22": (2,      "班主任 2 年"),
}

print(f"{'单元格':<6}{'条款':<10}{'预期':<10}{'实算':<10}结果")
print("-" * 78)
fail = 0
for cell, (exp, why) in EXPECT.items():
    f = ck2[cell].value
    got = eval_formula(f)
    ok = (got == exp)
    if not ok: fail += 1
    print(f"{cell:<6}{str(ck2.cell(ck2[cell].row,2).value):<10}{str(exp):<10}{str(got):<10}{'✓' if ok else '✗ 不符'}")
    print(f"      └ {why}")

# 差额列 MAX(0, 目标-已完成)
print("-" * 78)
for cell in ["F6","F7","F8","F9","F16"]:
    row = ck2[cell].row
    tgt = ck2.cell(row,4).value
    ecell = f"E{row}"
    got = eval_formula(ck2[ecell].value) if isinstance(ck2[ecell].value,str) else ck2[ecell].value
    if isinstance(tgt,(int,float)) and isinstance(got,(int,float)):
        print(f"{cell}  差额 = MAX(0, {tgt} - {got}) = {max(0, tgt-got)}")

print("-" * 78)
print("全部通过" if fail == 0 else f"{fail} 条不符，需修正")
