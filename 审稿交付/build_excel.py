# -*- coding: utf-8 -*-
"""构建"第4-7章实验数据"Excel工作簿。
诚信原则：所有数值均为【初稿已报告的点估计】，逐项提取自上传初稿的表格，未新跑实验、未编造。
凡初稿未提供的统计量（Mean±Std/95%CI/p值/去维度消融/MRR等）一律留空并标"待复算"，
供作者用 统计复算工具/compute_stats.py 在真实日志上算出后回填。"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

OUT = '/home/user/lee2982/审稿交付/第4-7章实验数据_点估计与待复算.xlsx'
wb = openpyxl.Workbook()

# 样式
H = Font(bold=True, color='FFFFFF', size=11)
HB = PatternFill('solid', fgColor='2F5597')          # 表头深蓝
FILLED = PatternFill('solid', fgColor='E8F0E3')      # 已报告点估计（浅绿）
TODO = PatternFill('solid', fgColor='FFF3CC')        # 待复算（浅黄）
OURS = PatternFill('solid', fgColor='FCE4D6')        # 本文模型（浅橙）
thin = Side(style='thin', color='BBBBBB')
BORD = Border(thin, thin, thin, thin)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center', wrap_text=True)

def sheet(title):
    ws = wb.create_sheet(title)
    return ws

def put(ws, r, c, v, fill=None, bold=False, align=CEN, color=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.border = BORD; cell.alignment = align
    if fill: cell.fill = fill
    if bold or fill is HB: cell.font = Font(bold=True, color='FFFFFF' if fill is HB else (color or '000000'))
    elif color: cell.font = Font(color=color)
    return cell

def header_row(ws, r, headers, widths=None):
    for j, h in enumerate(headers, 1):
        put(ws, r, j, h, fill=HB)
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w

# ============================================================ 说明页
ws = wb.active; ws.title = '说明(必读)'
ws.column_dimensions['A'].width = 100
notes = [
 ('第4–7章实验数据工作簿 — 点估计与待复算', True, '2F5597', 14),
 ('', False, None, 11),
 ('【数据来源与诚信声明】', True, 'C00000', 12),
 ('1. 本工作簿所有数值均为“初稿已报告的点估计”，逐项提取自上传的博士论文初稿（20260716）各表，未新跑实验、未编造任何数字。', False, None, 11),
 ('2. 初稿摘要已明确：随稿材料不含五次独立运行序列与样本级配对预测，故不含 Mean/Std/95%CI/p值/显著性；', False, None, 11),
 ('   且表4-5四项指标无法与 317/558 测试集类别数构成整数混淆矩阵。因此这些点估计的统计地位为“单次/来源待核”。', False, None, 11),
 ('3. 凡初稿未提供的统计量（Mean±Std、95%CI、McNemar/Wilcoxon p、去维度消融、MRR、源头可见率等），', False, None, 11),
 ('   本簿一律留空并底色标黄“待复算”，须由作者在真实日志上用 审稿交付/统计复算工具/compute_stats.py 算出后回填。', False, None, 11),
 ('4. 本簿不能、也未把任何点估计升级为“实测结论”；升级需满足附录A / 交付件05 甲类的全部证据。', False, None, 11),
 ('', False, None, 11),
 ('【颜色图例】', True, '2F5597', 12),
 ('  浅绿 = 初稿已报告的点估计（真实提取）  |  浅橙 = 本文模型  |  浅黄 = 待复算（作者跑真实实验后回填）', False, None, 11),
 ('', False, None, 11),
 ('【工作表清单】', True, '2F5597', 12),
 ('  表4-5 内容检测总体 / 表4-7 CTMC-Net消融 / 表5-4 结构总体 / 表5-5 TUI-CL消融 /', False, None, 11),
 ('  表6-2 传播者检测 / 表6-3 TMUFD消融 / 表6-4 源头候选排序 / 表7-6 三维融合与去维度 /', False, None, 11),
 ('  超参数(4-4,5-3) / 待复算总表', False, None, 11),
 ('', False, None, 11),
 ('【重要】本簿是“把已有点估计整理进Excel + 预留待复算结构”，不是“跑出了第4-7章实验”。', True, 'C00000', 12),
 ('真正的实验须由作者用自有 TSMMD 数据与模型实现运行；本簿与配套脚本负责其统计复算与呈现。', False, None, 11),
]
for i, (txt, bold, color, size) in enumerate(notes, 1):
    c = ws.cell(row=i, column=1, value=txt)
    c.font = Font(bold=bold, color=color or '000000', size=size)
    c.alignment = LEFT

# ============================================================ 表4-5
ws = sheet('表4-5 内容检测总体')
put(ws,1,1,'表4-5 不同模型在 TSMMD 上的性能点估计（%）+ 待复算统计',bold=True); ws.merge_cells('A1:K1')
header_row(ws,2,['模型','准确率(%)','精确率(%)','召回率(%)','虚假类F1(%)',
  'F1 Mean±Std(5种子)','F1 95%CI','vs MFIR McNemar p','Wilcoxon p(种子)','显著性','Macro-F1/PR-AUC'],
  [20,10,10,10,11,15,14,15,13,9,14])
rows45=[('Text-CNN',78.3,75.1,76.8,75.9),('Text-BERT',84.5,82.3,83.5,82.9),
 ('EANN',82.1,80.5,81.1,80.8),('MCAN',86.2,84.9,85.3,85.1),('MFIR(最强基线)',87.5,86.1,86.9,86.5),
 ('CTMC-Net(本文)',89.8,88.2,89.1,88.6)]
r=3
for name,a,p,rc,f in rows45:
    isours='本文' in name
    put(ws,r,1,name,fill=OURS if isours else FILLED,bold=isours,align=LEFT)
    for j,v in enumerate([a,p,rc,f],2): put(ws,r,j,v,fill=OURS if isours else FILLED)
    for j in range(6,12): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
    r+=1
put(ws,r,1,'性能变化(vs MFIR，个百分点)',bold=True,align=LEFT)
for j,v in enumerate(['+2.3','+2.1','+2.2','+2.1'],2): put(ws,r,j,v,fill=FILLED)
for j in range(6,12): put(ws,r,j,'—',fill=TODO)

# ============================================================ 表4-7
ws=sheet('表4-7 CTMC-Net消融')
put(ws,1,1,'表4-7 CTMC-Net 消融（虚假类F1%）+ 待复算',bold=True); ws.merge_cells('A1:F1')
header_row(ws,2,['模型变体','F1值(%)','相对完整模型下降(个百分点)','F1 Mean±Std(待复算)','等容量对照(待复算)','vs完整 配对p(待复算)'],[26,10,20,16,16,16])
rows47=[('CTMC-Net w/o Routing',86.1,'-2.5'),('CTMC-Net w/o Reconstruction',87.3,'-1.3'),
 ('CTMC-Net w/o PLM',83.8,'-4.8'),('CTMC-Net (完整模型)',88.6,'—')]
r=3
for name,f,drop in rows47:
    full='完整' in name
    put(ws,r,1,name,fill=OURS if full else FILLED,align=LEFT,bold=full)
    put(ws,r,2,f,fill=OURS if full else FILLED); put(ws,r,3,drop,fill=OURS if full else FILLED)
    for j in range(4,7): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
    r+=1

# ============================================================ 表5-4 / 5-5 (Acc/F1 拆两列)
def accf1_sheet(title, cap, headers_datasets, rows, ours_key='本文'):
    ws=sheet(title)
    put(ws,1,1,cap,bold=True); ws.merge_cells('A1:'+openpyxl.utils.get_column_letter(1+2*len(headers_datasets)+3)+'1')
    hdr=['模型/变体']
    for ds in headers_datasets: hdr += [f'{ds} Acc(%)', f'{ds} F1(%)']
    hdr += ['F1 Mean±Std(待复算)','95%CI(待复算)','配对p(待复算)']
    header_row(ws,2,hdr,[24]+[10]*(2*len(headers_datasets))+[15,13,13])
    r=3
    for name,vals in rows:
        isours=ours_key in name
        put(ws,r,1,name,fill=OURS if isours else FILLED,align=LEFT,bold=isours)
        c=2
        for pair in vals:
            acc,f1=pair
            put(ws,r,c,acc,fill=OURS if isours else FILLED); put(ws,r,c+1,f1,fill=OURS if isours else FILLED); c+=2
        for j in range(c,c+3): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
        r+=1
    return ws

def sp(s):  # "92.8% / 92.1%" -> (92.8, 92.1)
    a,b=s.split('/'); return (float(a.strip().rstrip('%')), float(b.strip().rstrip('%')))
rows54=[('DTC',[sp('45.4%/41.5%'),sp('47.3%/43.2%'),sp('61.2%/59.8%'),sp('68.2%/66.5%')]),
 ('SVM-RBF',[sp('56.5%/52.3%'),sp('57.4%/53.8%'),sp('67.8%/65.4%'),sp('70.4%/68.7%')]),
 ('RvNN',[sp('72.3%/69.8%'),sp('73.7%/71.2%'),sp('81.2%/79.8%'),sp('76.8%/74.9%')]),
 ('PPC-RNN',[sp('84.2%/82.1%'),sp('86.3%/84.2%'),sp('87.6%/86.2%'),sp('79.6%/77.8%')]),
 ('Bi-GCN',[sp('88.6%/87.2%'),sp('89.7%/88.3%'),sp('91.2%/90.1%'),sp('81.2%/79.5%')]),
 ('PGNN',[sp('89.3%/88.1%'),sp('90.3%/89.1%'),sp('91.8%/90.8%'),sp('82.0%/80.1%')]),
 ('BiMGCL',[sp('91.2%/90.3%'),sp('92.1%/91.2%'),sp('93.2%/92.4%'),sp('83.1%/81.7%')]),
 ('TUI-CL(本文)',[sp('92.8%/92.1%'),sp('93.6%/92.9%'),sp('94.5%/93.8%'),sp('85.1%/83.5%')])]
accf1_sheet('表5-4 结构总体','表5-4 各模型在不同数据集上的 Acc/F1 点估计 + 待复算',
            ['Twitter15','Twitter16','Weibo','TSMMD'],rows54)
rows55=[('TUI-CL (Full,本文)',[sp('92.8%/92.1%'),sp('93.6%/92.9%'),sp('85.1%/83.5%')]),
 ('w/o Edge Dropping',[sp('91.2%/90.3%'),sp('92.1%/91.2%'),sp('83.2%/81.9%')]),
 ('w/o Edge Inference',[sp('90.5%/89.6%'),sp('91.5%/90.6%'),sp('82.7%/81.2%')]),
 ('w/o Pre-training',[sp('87.6%/86.2%'),sp('88.9%/87.5%'),sp('82.0%/80.8%')]),
 ('w/o Projection Head',[sp('91.8%/90.8%'),sp('92.6%/91.8%'),sp('84.0%/82.6%')]),
 ('Random Augmentation',[sp('88.9%/87.8%'),sp('89.8%/88.6%'),sp('81.6%/80.1%')])]
accf1_sheet('表5-5 TUI-CL消融','表5-5 TUI-CL 消融 Acc/F1 点估计 + 待复算',
            ['Twitter15','Twitter16','TSMMD'],rows55,ours_key='Full')

# ============================================================ 表6-2
ws=sheet('表6-2 传播者检测')
put(ws,1,1,'表6-2 可疑传播者辨识 点估计 + 待复算',bold=True); ws.merge_cells('A1:J1')
header_row(ws,2,['数据集','模型','Accuracy','Precision','Recall','F1值','Mean±Std(待复算)','95%CI(待复算)','配对p(待复算)','显著性(待复算)'],[10,14,10,10,10,10,15,13,13,10])
rows62=[('Twitter15','SVM-TS',.812,.805,.821,.813),('Twitter15','dEFEND',.856,.849,.863,.856),
 ('Twitter15','User-GCN',.871,.865,.878,.871),('Twitter15','TMUFD',.923,.918,.929,.923),
 ('TSMMD','Bot-SVM',.751,.728,.741,.734),('TSMMD','CSI',.802,.785,.793,.789),
 ('TSMMD','dEFEND',.815,.798,.807,.802),('TSMMD','TMUFD',.853,.841,.849,.845)]
r=3
for ds,name,a,p,rc,f in rows62:
    isours=name=='TMUFD'
    put(ws,r,1,ds,fill=FILLED); put(ws,r,2,name,fill=OURS if isours else FILLED,bold=isours,align=LEFT)
    for j,v in enumerate([a,p,rc,f],3): put(ws,r,j,v,fill=OURS if isours else FILLED)
    for j in range(7,11): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
    r+=1

# ============================================================ 表6-3
ws=sheet('表6-3 TMUFD消融')
put(ws,1,1,'表6-3 TMUFD 消融（F1，括号=绝对下降个百分点）+ 待复算',bold=True); ws.merge_cells('A1:F1')
header_row(ws,2,['模型变体','Twitter15 F1','TSMMD F1','特征可用率(待复算)','Mean±Std(待复算)','配对p(待复算)'],[22,14,14,15,15,14])
rows63=[('TMUFD (完整模型)','0.923','0.845'),('w/o 静态特征','0.901 (-2.2)','0.762 (-8.3)'),
 ('w/o 动态特征','0.885 (-3.8)','0.798 (-4.7)'),('w/o 社交结构特征','0.892 (-3.1)','0.781 (-6.4)'),
 ('w/o 层次化注意力','0.898 (-2.5)','0.819 (-2.6)')]
r=3
for name,t15,ts in rows63:
    full='完整' in name
    put(ws,r,1,name,fill=OURS if full else FILLED,align=LEFT,bold=full)
    put(ws,r,2,t15,fill=OURS if full else FILLED); put(ws,r,3,ts,fill=OURS if full else FILLED)
    for j in range(4,7): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
    r+=1

# ============================================================ 表6-4
ws=sheet('表6-4 源头候选排序')
put(ws,1,1,'表6-4 源头候选排序 Top-K/Recall@K 点估计 + 待复算（MRR/覆盖率）',bold=True); ws.merge_cells('A1:K1')
header_row(ws,2,['数据集','模型','Top-1','Top-3','Top-5','Recall@5','MRR(待复算)','源头可见率(待复算)','候选集规模(待复算)','并列规则(待复算)','边界说明'],
  [10,12,9,9,9,10,12,14,14,13,26])
rows64=[('Twitter15','Random',.052,.151,.248,.248,'随机参考，不作现实责任判断'),
 ('Twitter15','CAMI',.356,.589,.712,.712,'候选排序参考'),
 ('Twitter15','TUI-CL',.412,.653,.785,.785,'结构证据排序参考'),
 ('Twitter15','TMUFD',.521,.782,.891,.891,'人工复核优先级'),
 ('TSMMD','Random',.031,.092,.154,.154,'随机参考，不作现实责任判断'),
 ('TSMMD','CSI',.352,.513,.621,.621,'内容/用户基线'),
 ('TSMMD','TMUFD',.528,.715,.803,.803,'仅表示候选优先级，不构成现实责任认定')]
r=3
for ds,name,t1,t3,t5,rec,bnd in rows64:
    isours=name=='TMUFD'
    put(ws,r,1,ds,fill=FILLED); put(ws,r,2,name,fill=OURS if isours else FILLED,bold=isours,align=LEFT)
    for j,v in enumerate([t1,t3,t5,rec],3): put(ws,r,j,v,fill=OURS if isours else FILLED)
    for j in range(7,11): put(ws,r,j,'待复算',fill=TODO,color='9C6500')
    put(ws,r,11,bnd,fill=FILLED,align=LEFT); r+=1

# ============================================================ 表7-6
ws=sheet('表7-6 三维融合与去维度')
put(ws,1,1,'表7-6 三维框架、单维结果与去维度消融的证据状态（初稿口径）',bold=True); ws.merge_cells('A1:F1')
header_row(ws,2,['模型/融合策略','输入证据','F1或证据状态','统计状态(初稿原文)','融合独有纠正比例(待复算)','解释边界'],[18,14,14,30,18,22])
rows76=[('CTMC-Net','内容','0.886','主表单次点估计；本稿不报告跨种子方差或p值','待复算','内容证据单维上限'),
 ('TUI-CL','结构','0.835','主表单次点估计；缺边曲线按既有记录解释','待复算','结构异常不等同于虚假'),
 ('TMUFD','用户','0.845','主表单次点估计；用户证据只作风险提示','待复算','用户证据只作风险提示'),
 ('校准后门控融合','三维','0.921','文稿记录0.921；本稿不报告p值或显著性星号','待复算','当前三维协同主结果'),
 ('去内容(结构+用户)','双分支','—(未报告)','未报告：无同队列运行记录','待复算','不量化内容维度增量'),
 ('去结构(内容+用户)','双分支','—(未报告)','未报告：无同队列运行记录','待复算','不量化结构维度增量'),
 ('去用户(内容+结构)','双分支','—(未报告)','未报告：无同队列运行记录','待复算','不量化用户维度增量')]
r=3
for name,inp,f1,stat,fx,bnd in rows76:
    fus='融合' in name; miss='未报告' in f1
    fill=OURS if fus else (TODO if miss else FILLED)
    put(ws,r,1,name,fill=fill,align=LEFT,bold=fus); put(ws,r,2,inp,fill=fill)
    put(ws,r,3,f1,fill=fill); put(ws,r,4,stat,fill=fill,align=LEFT)
    put(ws,r,5,fx,fill=TODO,color='9C6500'); put(ws,r,6,bnd,fill=fill,align=LEFT); r+=1

# ============================================================ 超参数(4-4,5-3)
ws=sheet('超参数配置')
put(ws,1,1,'表4-4 CTMC-Net 超参数（初稿）',bold=True); ws.merge_cells('A1:C1')
header_row(ws,2,['超参数','描述','取值'],[26,30,16])
hp44=[('优化器','Adam','Adam'),('学习率','初始','1e-4'),('学习率衰减','余弦退火','CosineAnnealing'),
 ('批次大小','','32'),('训练轮数','','50'),('早停','容忍轮数','10'),('路由迭代 r','','3'),
 ('文本/图像初级胶囊数','','64 / 64'),('初级胶囊维度','','16'),('概念胶囊数/维度','','32 / 24'),
 ('决策胶囊数/维度','','2 / 16'),('Margin(+/-)','','0.9 / 0.1'),('负样本损失权重','','0.5'),
 ('重构损失权重','','0.0005'),('Dropout','','0.3'),('权重衰减','L2','1e-5')]
r=3
for a,b,c in hp44:
    put(ws,r,1,a,fill=FILLED,align=LEFT); put(ws,r,2,b,fill=FILLED,align=LEFT); put(ws,r,3,c,fill=FILLED); r+=1
r+=1
put(ws,r,1,'表5-3 TUI-CL 超参数（初稿）',bold=True); ws.merge_cells(f'A{r}:C{r}'); r+=1
header_row(ws,r,['参数','值','描述']); r+=1
hp53=[('学习率','0.001','优化器学习率'),('批次大小','128',''),('预训练轮数','100',''),('微调轮数','50',''),
 ('GNN层数','2',''),('隐藏层维度','128',''),('温度系数τ','0.5','NT-Xent'),('边丢弃率','0.2',''),
 ('边推断率','0.1',''),('推断邻居数','10','')]
for a,b,c in hp53:
    put(ws,r,1,a,fill=FILLED,align=LEFT); put(ws,r,2,b,fill=FILLED); put(ws,r,3,c,fill=FILLED,align=LEFT); r+=1

# ============================================================ 待复算总表
ws=sheet('待复算总清单')
put(ws,1,1,'待复算清单（初稿未提供，须真实实验后回填；对应交付件05甲类）',bold=True); ws.merge_cells('A1:D1')
header_row(ws,2,['缺失项','涉及表','复算工具/方法','对应问题'],[26,22,34,12])
todo=[('五种子 Mean±Std','4-5/4-7/5-4/5-5/6-2/6-3','compute_stats.py five_seed_summary','P0-1'),
 ('95%CI + McNemar/Wilcoxon p + Holm校正','4-5/6-2','compute_stats.py 配对检验','P0-1'),
 ('混淆矩阵反算(与主表一致)','4-5','confusion_check（现无法整数复现，需真实预测）','P0-2'),
 ('去内容/去结构/去用户消融','7-6','fusion/ 目录 + error_set_analysis','P0-3'),
 ('融合独有纠正比例/错误交叉率','7-6','error_set_analysis','P0-3'),
 ('MRR/源头可见率/候选规模/并列规则','6-4','ranking_metrics','P1-3'),
 ('等容量对照(分离机制vs参数)','4-7','需作者训练等参数量变体','P1-1'),
 ('非随机缺边压力测试实测','5-6','早期/高中心/时间截断/噪边/跨平台','P1-2'),
 ('特征可用率(各数据集)','6-3','数据统计','P1-4'),
 ('工程效率(参数量/时延/显存)','7-4','实测硬件日志','P1-8')]
r=3
for a,b,c,d in todo:
    put(ws,r,1,a,fill=TODO,align=LEFT,color='9C6500'); put(ws,r,2,b,fill=FILLED,align=LEFT)
    put(ws,r,3,c,fill=FILLED,align=LEFT); put(ws,r,4,d,fill=FILLED); r+=1

wb.save(OUT)
print('saved:', OUT, '| sheets:', wb.sheetnames)
