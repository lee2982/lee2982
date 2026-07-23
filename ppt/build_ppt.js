// 博士论文示意图PPT（特征空间视角）
// 面向西藏区域舆情的社交网络虚假信息检测与溯源技术研究
const pptxgen = require("pptxgenjs");
const path = require("path");

const FIG = p => path.join(__dirname, "..", "figures", "output", p);

// 图片实际像素尺寸（用于保持纵横比）
const DIM = {
  "fig3-x_TSMMD数据集统计.png": [1551, 630],
  "fig4-1_CTMC-Net总体框架_修正版.png": [1564, 792],
  "fig4-5_内容检测总体性能对比.png": [1231, 914],
  "fig4-6_CTMC-Net消融实验.png": [1204, 712],
  "fig4-8_胶囊路由特征空间示意.png": [1595, 758],
  "fig5-4_结构不完整性鲁棒性.png": [1311, 728],
  "fig5-5_标注比例训练策略对比.png": [1311, 728],
  "fig5-6_跨数据集性能对比.png": [1311, 840],
  "fig5-7_图对比学习特征空间示意.png": [1592, 758],
  "fig6-4_可疑传播者辨识性能对比.png": [1297, 746],
  "fig6-5_TMUFD多维特征消融.png": [1284, 762],
  "fig6-6_源头候选排序AccK.png": [1318, 746],
  "fig6-7_用户特征空间与候选排序示意.png": [1578, 806],
  "fig7-3_三维融合性能对比.png": [1231, 728],
  "fig7-5_三维证据决策空间示意.png": [1700, 861],
};

// 配色：学术深蓝 + 橙色强调（与论文结果图一致）
const NAVY = "1F3348";
const NAVY2 = "2C4A66";
const ICE = "D8E4EF";
const ORANGE = "D95F02";
const INK = "26313B";
const MUTE = "6B7784";
const PAPER = "FFFFFF";
const TINT = "F2F6FA";
const GREEN = "55A868";
const BLUE = "4C72B0";
const PURPLE = "9E86C8";

const ZH = "Microsoft YaHei";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5

// ---------- 辅助函数 ----------
function addImgFit(slide, file, x, y, maxW, maxH, opts = {}) {
  const [pw, ph] = DIM[file];
  const ar = pw / ph;
  let w = maxW, h = maxW / ar;
  if (h > maxH) { h = maxH; w = maxH * ar; }
  const cx = x + (maxW - w) / 2, cy = y + (maxH - h) / 2;
  slide.addImage({ path: FIG(file), x: cx, y: cy, w, h, ...opts });
  return { x: cx, y: cy, w, h };
}

function titleBar(slide, kicker, title) {
  slide.background = { color: PAPER };
  slide.addText(kicker, {
    x: 0.55, y: 0.28, w: 12.2, h: 0.32, fontFace: ZH, fontSize: 12,
    color: ORANGE, bold: true, charSpacing: 2, margin: 0,
  });
  slide.addText(title, {
    x: 0.55, y: 0.58, w: 12.2, h: 0.62, fontFace: ZH, fontSize: 27,
    color: NAVY, bold: true, margin: 0,
  });
}

function footNote(slide, text) {
  slide.addText(text, {
    x: 0.55, y: 7.02, w: 12.2, h: 0.34, fontFace: ZH, fontSize: 9.5,
    color: MUTE, italic: true, margin: 0,
  });
}

function chip(slide, x, y, w, h, head, body, color) {
  slide.addShape("roundRect", {
    x, y, w, h, rectRadius: 0.07, fill: { color: TINT },
    line: { color: "DCE5EC", width: 0.75 },
  });
  slide.addShape("ellipse", { x: x + 0.18, y: y + 0.19, w: 0.26, h: 0.26, fill: { color } });
  slide.addText(head, {
    x: x + 0.54, y: y + 0.12, w: w - 0.65, h: 0.4, fontFace: ZH,
    fontSize: 12.5, bold: true, color: NAVY, margin: 0,
  });
  slide.addText(body, {
    x: x + 0.2, y: y + 0.52, w: w - 0.4, h: h - 0.64, fontFace: ZH,
    fontSize: 10.2, color: INK, margin: 0, lineSpacingMultiple: 1.12, valign: "top",
  });
}

// =====================================================================
// S1 封面
// =====================================================================
{
  const s = pres.addSlide();
  s.background = { color: NAVY };
  // 特征空间点缀（散点示意）
  const pts = [[10.6,1.2],[11.3,1.7],[11.9,1.05],[12.4,1.9],[11.0,2.45],[12.1,2.6],[10.4,2.0],[12.7,1.3]];
  pts.forEach(([x, y], i) => s.addShape("ellipse", {
    x, y, w: 0.16, h: 0.16, fill: { color: i % 3 === 0 ? ORANGE : (i % 3 === 1 ? "7FA6C9" : "55A868") },
  }));
  [[10.6,1.2,11.3,1.7],[11.3,1.7,12.1,2.6],[11.3,1.7,11.9,1.05],[11.0,2.45,11.3,1.7]].forEach(([x1,y1,x2,y2]) =>
    s.addShape("line", { x: x1+0.08, y: y1+0.08, w: x2-x1, h: y2-y1, line: { color: "5A7A99", width: 0.75, dashType: "dash" } }));

  s.addText("博士学位论文 · 示意图集（特征空间视角）", {
    x: 0.9, y: 1.7, w: 11.5, h: 0.5, fontFace: ZH, fontSize: 15,
    color: "9FB8CF", charSpacing: 3, margin: 0,
  });
  s.addText("面向西藏区域舆情的社交网络\n虚假信息检测与溯源技术研究", {
    x: 0.9, y: 2.35, w: 11.5, h: 1.9, fontFace: ZH, fontSize: 37, bold: true,
    color: "FFFFFF", margin: 0, lineSpacingMultiple: 1.2,
  });
  s.addText("内容 · 传播结构 · 用户行为三维证据的检测—解释—候选排序—人工复核闭环", {
    x: 0.9, y: 4.45, w: 11.5, h: 0.5, fontFace: ZH, fontSize: 15.5,
    color: ICE, margin: 0,
  });
  s.addShape("line", { x: 0.9, y: 5.35, w: 3.2, h: 0, line: { color: ORANGE, width: 2.5 } });
  s.addText("研究生：李鹏    东南大学", {
    x: 0.9, y: 5.6, w: 8, h: 0.45, fontFace: ZH, fontSize: 14, color: "C9D7E4", margin: 0,
  });
  s.addText("图中特征空间散点均为机制示意（模拟数据）；结果图均为论文表格所载单次点估计", {
    x: 0.9, y: 6.75, w: 11.5, h: 0.4, fontFace: ZH, fontSize: 10.5, italic: true,
    color: "8FA6BB", margin: 0,
  });
}

// =====================================================================
// S2 总体研究框架
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "OVERALL FRAMEWORK", "总体研究框架：三维证据协同与人工复核闭环");

  const y0 = 1.5, cw = 3.55, ch = 1.7, gap = 0.42;
  const x0 = 0.55;
  chip(s, x0, y0, cw, ch, "内容证据 CTMC-Net｜第4章",
    "藏语形态保真编码（CINO-large）\n跨模态胶囊两级动态路由\n图文支持 / 冲突 / 弱相关关系组织", BLUE);
  chip(s, x0, y0 + ch + 0.22, cw, ch, "结构证据 TUI-CL｜第5章",
    "传播观测不确定性显式建模\n边丢弃 + 边推断构造增强视图\n图对比预训练—微调两阶段", GREEN);
  chip(s, x0, y0 + 2 * (ch + 0.22), cw, ch, "用户证据 TMUFD｜第6章",
    "静态画像 / 动态行为 / 社交结构\n层次化注意力两阶段融合\n可疑传播者辨识 + Top-K候选排序", PURPLE);

  // 中间：融合
  const fx = x0 + cw + gap + 0.25, fy = 2.55, fw = 3.35, fh = 2.9;
  s.addShape("roundRect", {
    x: fx, y: fy, w: fw, h: fh, rectRadius: 0.09,
    fill: { color: NAVY }, line: { color: NAVY, width: 1 },
  });
  s.addText("三维门控融合（第七章）", {
    x: fx + 0.2, y: fy + 0.22, w: fw - 0.4, h: 0.42, fontFace: ZH,
    fontSize: 15.5, bold: true, color: "FFFFFF", margin: 0,
  });
  s.addText([
    { text: "统一事件级评价队列与观测截止时间", options: { bullet: true, breakLine: true } },
    { text: "概率校准（温度校准 / ECE约束）", options: { bullet: true, breakLine: true } },
    { text: "证据可用性掩码：不可观测 ≠ 低风险", options: { bullet: true, breakLine: true } },
    { text: "门控权重 ∑=1，逐样本动态分配（式7-1）", options: { bullet: true } },
  ], {
    x: fx + 0.22, y: fy + 0.75, w: fw - 0.42, h: fh - 1.0, fontFace: ZH,
    fontSize: 11.5, color: ICE, margin: 0, paraSpaceAfter: 6, valign: "top",
  });

  // 箭头
  [y0 + ch / 2, y0 + ch + 0.22 + ch / 2, y0 + 2 * (ch + 0.22) + ch / 2].forEach(cy => {
    s.addShape("rightArrow", {
      x: x0 + cw + 0.06, y: cy - 0.14, w: gap + 0.16, h: 0.28,
      fill: { color: "B9C6D2" },
    });
  });

  // 右侧：输出与复核
  const rx = fx + fw + 0.62, rw = 4.15;
  s.addShape("rightArrow", { x: fx + fw + 0.04, y: fy + fh / 2 - 0.16, w: 0.55, h: 0.32, fill: { color: "B9C6D2" } });
  chip(s, rx, 1.5, rw, 1.62, "系统输出｜限定为辅助研判",
    "风险等级与校准置信度\n图文一致性证据 / 传播路径证据\n源头候选Top-K与得分分解", ORANGE);
  chip(s, rx, 3.32, rw, 1.62, "人工复核闭环",
    "候选仅为复核优先级，不作责任认定\n复核结论回流校准阈值\n审计日志：模型版本 / 输入哈希 / 解释", NAVY2);
  chip(s, rx, 5.14, rw, 1.62, "数据基座 TSMMD｜第3章",
    "5832条高置信图文样本（8350条候选）\n事件级70%/15%/15%划分，防泄漏契约\n伦理合规：匿名化 / 最小字段 / 受控访问", "5B8DB8");

  footNote(s, "对应论文图1-2 / 图7-2；跨分支箭头为概念接口，已完成结论以三个独立分支与第7章决策级融合为准。");
}

// =====================================================================
// S3 TSMMD 数据集
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "DATASET & PROTOCOL", "TSMMD：面向西藏区域舆情的统一多模态评测数据");

  // 大数字
  const stats = [
    ["8350", "采集候选图文帖子", "关键词爬取 + 辟谣平台回溯（2022–2024）"],
    ["5832", "高置信核心样本", "事实核查 · 近重复去除 · 完备性筛选"],
    ["2117 / 3715", "虚假 / 真实样本", "比例 36.3% / 63.7%"],
    ["97130", "匿名化关联用户", "画像 · 行为 · 传播交互三类字段"],
  ];
  stats.forEach((t, i) => {
    const x = 0.55 + i * 3.13;
    s.addShape("roundRect", {
      x, y: 1.5, w: 2.9, h: 1.62, rectRadius: 0.08,
      fill: { color: i === 1 ? NAVY : TINT }, line: { color: "DCE5EC", width: 0.75 },
    });
    s.addText(t[0], { x: x + 0.15, y: 1.6, w: 2.6, h: 0.62, fontFace: "Arial", fontSize: t[0].length > 6 ? 24 : 30, bold: true, color: i === 1 ? "FFFFFF" : ORANGE, margin: 0 });
    s.addText(t[1], { x: x + 0.15, y: 2.22, w: 2.6, h: 0.36, fontFace: ZH, fontSize: 12.5, bold: true, color: i === 1 ? ICE : NAVY, margin: 0 });
    s.addText(t[2], { x: x + 0.15, y: 2.58, w: 2.6, h: 0.5, fontFace: ZH, fontSize: 9.5, color: i === 1 ? "AFC3D6" : MUTE, margin: 0 });
  });

  addImgFit(s, "fig3-x_TSMMD数据集统计.png", 0.55, 3.4, 12.23, 3.5);
  footNote(s, "数据源：论文表4-3 / 表7-1；帖子级与样本划分统计；事件数口径以划分索引复算为准（第3.8节）。");
}

// =====================================================================
// S4 CTMC-Net 总体架构
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 4 · CONTENT EVIDENCE", "CTMC-Net：藏语形态保真与跨模态胶囊路由");
  addImgFit(s, "fig4-1_CTMC-Net总体框架_修正版.png", 0.55, 1.55, 12.23, 4.35);

  const y = 6.05;
  const msgs = [
    ["形态保真输入", "NFC规范化保留tsheg与藏汉边界，词元级上下文表示进入胶囊层", BLUE],
    ["两级动态路由", "局部胶囊 → 概念胶囊 → 决策胶囊，路由系数即结构化证据", ORANGE],
    ["重构约束", "决策胶囊须可重构内容信息，抑制分类捷径（式4-14/4-15）", GREEN],
  ];
  msgs.forEach((m, i) => {
    const x = 0.55 + i * 4.18;
    s.addShape("roundRect", { x, y, w: 3.94, h: 0.86, rectRadius: 0.06, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
    s.addShape("ellipse", { x: x + 0.14, y: y + 0.13, w: 0.2, h: 0.2, fill: { color: m[2] } });
    s.addText(m[0], { x: x + 0.42, y: y + 0.06, w: 3.4, h: 0.32, fontFace: ZH, fontSize: 12, bold: true, color: NAVY, margin: 0 });
    s.addText(m[1], { x: x + 0.16, y: y + 0.4, w: 3.66, h: 0.44, fontFace: ZH, fontSize: 9.5, color: INK, margin: 0 });
  });
  footNote(s, "对应论文图4-1（修正版：按第4.3.2节声明，Adapter未列为已实现模块）；公式编号与论文正文一致。");
}

// =====================================================================
// S5 CTMC-Net 特征空间机制
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 4 · FEATURE SPACE VIEW", "特征空间视角：胶囊路由如何组织图文证据");
  addImgFit(s, "fig4-8_胶囊路由特征空间示意.png", 0.55, 1.5, 12.23, 4.7);

  s.addShape("roundRect", { x: 0.55, y: 6.3, w: 12.23, h: 0.62, rectRadius: 0.06, fill: { color: "FCF1E8" }, line: { color: "F0D9C4", width: 0.75 } });
  s.addText([
    { text: "机制要点：", options: { bold: true, color: ORANGE } },
    { text: "  路由迭代强化一致证据、抑制不一致证据（式4-11）；局部冲突不被全局相似度平均掉 → 图文错配样本在决策空间偏向虚假侧，并可由错配证据分数 D(x) 分桶复核。", options: { color: INK } },
  ], { x: 0.75, y: 6.34, w: 11.9, h: 0.55, fontFace: ZH, fontSize: 11, margin: 0 });
  footNote(s, "对应论文图4-8（新增）；散点为机制示意（模拟数据），不代表实测特征分布。");
}

// =====================================================================
// S6 CTMC-Net 实验结果
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 4 · RESULTS", "CTMC-Net 实验结果：总体对比与组件消融");
  addImgFit(s, "fig4-5_内容检测总体性能对比.png", 0.4, 1.55, 6.4, 4.6);
  addImgFit(s, "fig4-6_CTMC-Net消融实验.png", 7.0, 1.55, 5.9, 3.6);

  s.addShape("roundRect", { x: 7.0, y: 5.3, w: 5.9, h: 1.5, rectRadius: 0.06, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
  s.addText([
    { text: "F1 = 88.6%，较最强基线 MFIR 高 2.1 个百分点", options: { bullet: true, bold: true, color: NAVY, breakLine: true } },
    { text: "w/o PLM −4.8、w/o Routing −2.5、w/o Rec −1.3", options: { bullet: true, breakLine: true } },
    { text: "解释边界：单次点估计；机制归因需藏汉分桶、路由替代与错配子集实验共同支撑", options: { bullet: true, color: MUTE } },
  ], { x: 7.2, y: 5.42, w: 5.55, h: 1.3, fontFace: ZH, fontSize: 11, color: INK, margin: 0, paraSpaceAfter: 4, valign: "top" });
  footNote(s, "数据源：论文表4-5 / 表4-7；同一事件级划分下的单次点估计，无跨种子方差与显著性检验。");
}

// =====================================================================
// S7 TUI-CL 特征空间机制
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 5 · STRUCTURE EVIDENCE", "TUI-CL：传播观测不确定性下的图对比学习");

  s.addShape("roundRect", { x: 0.55, y: 1.5, w: 12.23, h: 0.72, rectRadius: 0.06, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
  s.addText([
    { text: "增强视图构造：", options: { bold: true, color: NAVY } },
    { text: "边丢弃（模拟观测缺边）+ 边推断（相似度候选连接，阈值仅验证集确定）  ", options: { color: INK } },
    { text: "→  NT-Xent对比目标（式5-3）  →  预训练—微调两阶段", options: { bold: true, color: ORANGE } },
  ], { x: 0.75, y: 1.58, w: 11.9, h: 0.56, fontFace: ZH, fontSize: 12, margin: 0 });

  addImgFit(s, "fig5-7_图对比学习特征空间示意.png", 0.55, 2.35, 12.23, 4.5);
  footNote(s, "对应论文图5-1 / 图5-7（新增）；表示坐标为机制示意（模拟数据）；鲁棒性结论限于受控随机缺边协议。");
}

// =====================================================================
// S8 TUI-CL 结果
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 5 · RESULTS", "TUI-CL 实验结果：缺边鲁棒性与低标注收益");
  addImgFit(s, "fig5-4_结构不完整性鲁棒性.png", 0.4, 1.6, 6.25, 3.6);
  addImgFit(s, "fig5-5_标注比例训练策略对比.png", 6.75, 1.6, 6.25, 3.6);

  const y = 5.5;
  const cards = [
    ["70%缺边 F1=0.702", "各基线降至0.55左右时仍保持相对平缓退化", ORANGE],
    ["10%标注 F1=0.785", "预训练—微调在低标注比例下差值最大", GREEN],
    ["结论边界", "覆盖受控随机缺边；关键节点删除/时间截断/跨平台断裂列为压力测试协议", MUTE],
  ];
  cards.forEach((c, i) => {
    const x = 0.55 + i * 4.18;
    s.addShape("roundRect", { x, y, w: 3.94, h: 1.15, rectRadius: 0.06, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
    s.addText(c[0], { x: x + 0.16, y: y + 0.08, w: 3.6, h: 0.36, fontFace: ZH, fontSize: 13, bold: true, color: c[2] === MUTE ? NAVY : c[2], margin: 0 });
    s.addText(c[1], { x: x + 0.16, y: y + 0.46, w: 3.62, h: 0.62, fontFace: ZH, fontSize: 10, color: INK, margin: 0 });
  });
  footNote(s, "数据源：论文图5-4 / 图5-5与第5.6.3节正文数值；单次点估计；纵轴0—1避免局部坐标放大差异。");
}

// =====================================================================
// S9 TMUFD 特征空间机制
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 6 · USER EVIDENCE", "TMUFD：多维用户特征空间与可审计候选排序");
  addImgFit(s, "fig6-7_用户特征空间与候选排序示意.png", 0.55, 1.5, 12.23, 4.7);

  s.addShape("roundRect", { x: 0.55, y: 6.3, w: 12.23, h: 0.62, rectRadius: 0.06, fill: { color: "FCF1E8" }, line: { color: "F0D9C4", width: 0.75 } });
  s.addText([
    { text: "机制要点：", options: { bold: true, color: ORANGE } },
    { text: "  静态画像×动态行为→内在行为表示（式6-6）；×社交结构→社会角色表示（式6-7）；候选得分=可疑度+早期性+路径+中心性（式6-10），逐项可回溯、仅作复核优先级。", options: { color: INK } },
  ], { x: 0.75, y: 6.34, w: 11.9, h: 0.55, fontFace: ZH, fontSize: 10.8, margin: 0 });
  footNote(s, "对应论文图6-1 / 图6-7（新增）；散点与得分分解为机制示意（模拟数据）；source-invisible事件单列，不入Top-K统计。");
}

// =====================================================================
// S10 TMUFD 结果
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 6 · RESULTS", "TMUFD 实验结果：传播者辨识与源头候选排序");
  addImgFit(s, "fig6-4_可疑传播者辨识性能对比.png", 0.4, 1.6, 6.25, 3.7);
  addImgFit(s, "fig6-6_源头候选排序AccK.png", 6.75, 1.6, 6.25, 3.7);

  const y = 5.55;
  const cards = [
    ["检测 F1=0.845 (TSMMD)", "高于Bot-SVM/CSI/dEFEND等用户基线", PURPLE],
    ["Top-5 Acc=0.803", "较最强基线CSI (0.621) 明显前置真实源头", ORANGE],
    ["应用边界", "输出为人工复核优先级与证据分解，不构成现实责任认定", MUTE],
  ];
  cards.forEach((c, i) => {
    const x = 0.55 + i * 4.18;
    s.addShape("roundRect", { x, y, w: 3.94, h: 1.1, rectRadius: 0.06, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
    s.addText(c[0], { x: x + 0.16, y: y + 0.08, w: 3.6, h: 0.36, fontFace: ZH, fontSize: 12.5, bold: true, color: c[2] === MUTE ? NAVY : c[2], margin: 0 });
    s.addText(c[1], { x: x + 0.16, y: y + 0.46, w: 3.62, h: 0.58, fontFace: ZH, fontSize: 10, color: INK, margin: 0 });
  });
  footNote(s, "数据源：论文表6-2 / 表6-4；source-visible事件中的单次点估计。");
}

// =====================================================================
// S11 三维融合决策空间
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 7 · FUSION", "三维证据决策空间与门控融合机制");
  addImgFit(s, "fig7-5_三维证据决策空间示意.png", 0.55, 1.5, 12.23, 4.75);

  s.addShape("roundRect", { x: 0.55, y: 6.32, w: 12.23, h: 0.6, rectRadius: 0.06, fill: { color: "FCF1E8" }, line: { color: "F0D9C4", width: 0.75 } });
  s.addText([
    { text: "机制要点：", options: { bold: true, color: ORANGE } },
    { text: "  单维证据失效样本（证据冲突/缺失）由其余维度接管；掩码强制“不可观测≠低风险”，证据不足样本降置信或转人工复核。", options: { color: INK } },
  ], { x: 0.75, y: 6.36, w: 11.9, h: 0.52, fontFace: ZH, fontSize: 11, margin: 0 });
  footNote(s, "对应论文图7-2 / 图7-5（新增）；散点与权重为机制示意（模拟数据），不代表实测融合权重。");
}

// =====================================================================
// S12 融合结果与结论边界
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CHAPTER 7 · RESULTS & BOUNDARY", "三维融合结果与结论边界");
  addImgFit(s, "fig7-3_三维融合性能对比.png", 0.4, 1.6, 6.7, 4.1);

  const x = 7.35, w = 5.45;
  s.addShape("roundRect", { x, y: 1.6, w, h: 2.0, rectRadius: 0.07, fill: { color: NAVY }, line: { color: NAVY, width: 1 } });
  s.addText("融合F1 = 0.921", { x: x + 0.25, y: 1.75, w: w - 0.5, h: 0.55, fontFace: "Arial", fontSize: 27, bold: true, color: "FFFFFF", margin: 0 });
  s.addText("高于单维最优（内容0.886）3.5个百分点；结构0.835、用户0.845分别覆盖不同失效样本。", {
    x: x + 0.25, y: 2.38, w: w - 0.5, h: 1.1, fontFace: ZH, fontSize: 12, color: ICE, margin: 0, lineSpacingMultiple: 1.15,
  });

  s.addShape("roundRect", { x, y: 3.85, w, h: 2.9, rectRadius: 0.07, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
  s.addText("诚实报告的结论边界", { x: x + 0.22, y: 3.98, w: w - 0.45, h: 0.4, fontFace: ZH, fontSize: 13.5, bold: true, color: NAVY, margin: 0 });
  s.addText([
    { text: "单次点估计：无五种子方差、p值与显著性星号", options: { bullet: true, breakLine: true } },
    { text: "去维度消融（去内容/结构/用户）无同队列日志，标注“未报告”", options: { bullet: true, breakLine: true } },
    { text: "协同纠错案例为机制示例，不计入实验统计", options: { bullet: true, breakLine: true } },
    { text: "输出限定为风险预警与复核候选，不延伸到现实责任", options: { bullet: true } },
  ], { x: x + 0.24, y: 4.42, w: w - 0.5, h: 2.2, fontFace: ZH, fontSize: 11.5, color: INK, margin: 0, paraSpaceAfter: 7, valign: "top" });
  footNote(s, "数据源：论文表7-6；该边界表述与论文第7.3.3节一致，是可信论证的一部分。");
}

// =====================================================================
// S13 创新点总结
// =====================================================================
{
  const s = pres.addSlide();
  titleBar(s, "CONTRIBUTIONS", "创新点总结：难题—机制—证据—适用范围");

  const cards = [
    ["创新点 1 · 内容证据链", BLUE,
     "面向低资源藏汉图文，从输入保真到跨模态关系组织",
     "藏语适配编码 + 胶囊两级路由连接文本跨度与视觉区域；F1=88.6%（+2.1 pp vs MFIR）",
     "适用于图文与局部语义证据可见样本；外部时间/地点/知识冲突需检索与人工核查"],
    ["创新点 2 · 结构扰动建模", GREEN,
     "把传播链不完整从背景噪声改写为可评价的结构扰动问题",
     "边丢弃+边推断+图对比预训练；50%缺边F1=76.1%、70%缺边70.2%、10%标注78.5%",
     "限于已定义随机缺边与低标注协议；不外推到关键节点/跨平台整段缺失"],
    ["创新点 3 · 可审计候选排序", PURPLE,
     "把不可验证的单点源头判断改写为可审计的Top-K候选排序",
     "多维用户表示+独立双任务输出；检测F1=84.5%，Top-5=80.3%，得分逐项可回溯",
     "限于source-visible且候选规则固定事件；仅提供复核优先级"],
  ];
  cards.forEach((c, i) => {
    const x = 0.55 + i * 4.18, y = 1.55, w = 3.94, h = 4.6;
    s.addShape("roundRect", { x, y, w, h, rectRadius: 0.08, fill: { color: TINT }, line: { color: "DCE5EC", width: 0.75 } });
    s.addShape("ellipse", { x: x + 0.22, y: y + 0.24, w: 0.3, h: 0.3, fill: { color: c[1] } });
    s.addText(c[0], { x: x + 0.62, y: y + 0.18, w: w - 0.8, h: 0.42, fontFace: ZH, fontSize: 13.5, bold: true, color: NAVY, margin: 0 });
    s.addText(c[2], { x: x + 0.24, y: y + 0.72, w: w - 0.48, h: 0.85, fontFace: ZH, fontSize: 11.5, bold: true, color: INK, margin: 0, lineSpacingMultiple: 1.12 });
    s.addText(c[3], { x: x + 0.24, y: y + 1.66, w: w - 0.48, h: 1.5, fontFace: ZH, fontSize: 10.5, color: INK, margin: 0, lineSpacingMultiple: 1.15 });
    s.addShape("line", { x: x + 0.24, y: y + 3.2, w: w - 0.48, h: 0, line: { color: "C9D3DA", width: 0.75, dashType: "dash" } });
    s.addText([{ text: "适用范围  ", options: { bold: true, color: ORANGE } }, { text: c[4], options: { color: MUTE } }],
      { x: x + 0.24, y: y + 3.32, w: w - 0.48, h: 1.2, fontFace: ZH, fontSize: 9.8, margin: 0, lineSpacingMultiple: 1.12, valign: "top" });
  });

  s.addText("三维门控融合（F1=0.921）界定为工程集成贡献；互补性量化留待同队列去维度消融补证 —— 结论边界本身即学术规范的组成部分。", {
    x: 0.55, y: 6.35, w: 12.23, h: 0.5, fontFace: ZH, fontSize: 11.5, italic: true, color: NAVY2, margin: 0, align: "center",
  });
  footNote(s, "对应论文第8.3节；数值均为论文表格所载单次点估计。");
}

pres.writeFile({ fileName: path.join(__dirname, "示意图集_特征空间视角.pptx") }).then(() => {
  console.log("PPTX written");
});
