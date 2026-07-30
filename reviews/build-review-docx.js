const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, ShadingType, AlignmentType, BorderStyle, VerticalAlign,
  Footer, PageNumber, HeadingLevel,
} = require('docx');
const fs = require('fs');

const SONG = 'SimSun';          // 宋体 — body
const HEI = 'SimHei';           // 黑体 — headings
const KAI = 'KaiTi';            // 楷体 — quoted guideline text
const TIB = 'Microsoft Himalaya'; // 藏文

const CONTENT_W = 9638;         // A4 minus 2cm side margins

// ---------- run / paragraph helpers ----------

const r = (text, o = {}) => new TextRun({
  text, font: o.font || SONG, size: o.size || 24,
  bold: o.bold, italics: o.italics, color: o.color,
});

const tib = (text) => new TextRun({ text, font: TIB, size: 24 });

// body paragraph, 2-char first line indent, 1.5 line spacing
const p = (children, o = {}) => new Paragraph({
  children: Array.isArray(children) ? children : [r(children)],
  spacing: { line: 360, before: o.before || 0, after: o.after === undefined ? 80 : o.after },
  indent: o.indent === null ? undefined : { firstLine: o.indent === undefined ? 480 : o.indent, left: o.left },
  alignment: o.alignment,
});

const title = (text) => new Paragraph({
  children: [new TextRun({ text, font: HEI, size: 44, bold: true })],
  alignment: AlignmentType.CENTER,
  spacing: { before: 240, after: 160 },
});

const subtitle = (text) => new Paragraph({
  children: [new TextRun({ text, font: KAI, size: 28 })],
  alignment: AlignmentType.CENTER,
  spacing: { after: 320 },
});

// 一、二、三 level
const h1 = (text) => new Paragraph({
  children: [new TextRun({ text, font: HEI, size: 28, bold: true })],
  heading: HeadingLevel.HEADING_1,
  spacing: { before: 320, after: 140, line: 360 },
});

// （一）（二） level
const h2 = (text) => new Paragraph({
  children: [new TextRun({ text, font: HEI, size: 24, bold: true })],
  heading: HeadingLevel.HEADING_2,
  spacing: { before: 200, after: 100, line: 360 },
  indent: { firstLine: 480 },
});

// numbered finding: bold lead-in then prose in the same paragraph
const item = (lead, rest) => p([
  r(lead, { bold: true, font: HEI }),
  ...(rest ? [r(rest)] : []),
], { before: 120 });

// 建议：... block, indented, no first-line indent
const advise = (children) => new Paragraph({
  children: Array.isArray(children) ? children : [r(children)],
  spacing: { line: 360, after: 100 },
  indent: { left: 480, firstLine: 480 },
});

const bullet = (children) => new Paragraph({
  children: Array.isArray(children) ? children : [r(children)],
  spacing: { line: 340, after: 60 },
  indent: { left: 960, hanging: 240 },
});

// ---------- table helpers ----------

const cellPara = (text, o = {}) => new Paragraph({
  children: Array.isArray(text) ? text : [r(text, { size: 21, bold: o.bold, font: o.font })],
  spacing: { line: 300, before: 40, after: 40 },
  alignment: o.alignment,
});

const cell = (text, width, o = {}) => new TableCell({
  width: { size: width, type: WidthType.DXA },
  shading: o.shade ? { type: ShadingType.CLEAR, fill: o.shade, color: 'auto' } : undefined,
  verticalAlign: VerticalAlign.CENTER,
  margins: { top: 60, bottom: 60, left: 120, right: 120 },
  children: (Array.isArray(text) && text[0] instanceof Paragraph)
    ? text
    : [cellPara(text, o)],
});

const table = (columnWidths, rows) => new Table({
  columnWidths,
  width: { size: columnWidths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
  borders: {
    top: { style: BorderStyle.SINGLE, size: 6, color: '808080' },
    bottom: { style: BorderStyle.SINGLE, size: 6, color: '808080' },
    left: { style: BorderStyle.SINGLE, size: 6, color: '808080' },
    right: { style: BorderStyle.SINGLE, size: 6, color: '808080' },
    insideHorizontal: { style: BorderStyle.SINGLE, size: 4, color: 'A0A0A0' },
    insideVertical: { style: BorderStyle.SINGLE, size: 4, color: 'A0A0A0' },
  },
  rows,
});

const hdrRow = (labels, widths) => new TableRow({
  tableHeader: true,
  children: labels.map((l, i) => cell(l, widths[i], {
    shade: 'E8E8E8', bold: true, font: HEI, alignment: AlignmentType.CENTER,
  })),
});

const row = (cells, widths) => new TableRow({
  children: cells.map((c, i) => cell(c, widths[i])),
});

const caption = (text) => new Paragraph({
  children: [new TextRun({ text, font: HEI, size: 22, bold: true })],
  spacing: { before: 160, after: 100 },
  indent: { firstLine: 480 },
});

const spacer = (h = 120) => new Paragraph({ children: [], spacing: { after: h } });

// ================= document content =================

const children = [];

children.push(title('专家评审意见书'));
children.push(subtitle('（科技计划项目指南评审）'));

// ---- 表头信息表 ----
const infoW = [1900, 7738];
children.push(table(infoW, [
  row([[cellPara('指南名称', { bold: true, font: HEI })], '面向低资源藏语环境的多类别虚假信息检测关键技术研究与应用示范'], infoW),
  row([[cellPara('指南编号', { bold: true, font: HEI })], '指南 18'], infoW),
  row([[cellPara('评审专家', { bold: true, font: HEI })], '　'], infoW),
  row([[cellPara('专业领域', { bold: true, font: HEI })], '藏语自然语言处理、多模态虚假信息检测'], infoW),
  row([[cellPara('工作单位', { bold: true, font: HEI })], '　'], infoW),
  row([[cellPara('评审日期', { bold: true, font: HEI })], '2026 年 7 月 30 日'], infoW),
]));
children.push(spacer(200));

// ---- 一、评审依据 ----
children.push(h1('一、评审依据与评审范围'));
children.push(p('本意见依据指南 18 文本所列研究内容与考核指标，结合国内外多模态虚假信息检测、AIGC 生成内容鉴别及低资源语言自然语言处理的研究现状与技术发展水平，从合理性、科学性、先进性三个维度提出评审意见，并给出可直接采用的考核指标修订建议。'));
children.push(p('本意见仅针对指南文本本身的科学性与可操作性，不涉及对具体申报单位与申报方案的评价。'));

// ---- 二、总体评价 ----
children.push(h1('二、总体评价'));
children.push(p('选题方向成立且具有必要性。藏语在多模态虚假信息检测领域长期处于资源近乎空白的状态；随着生成式人工智能技术门槛快速下降，低资源语言正在成为伪造成本最低、检测能力最弱的薄弱环节。指南对这一态势的判断是准确的，所设置的研究任务具有真实的学术空白与治理需求，立项必要性充分。'));
children.push(p('同时，现有文本存在三处结构性问题，建议在正式发布前予以修订：'));
children.push(bullet([r('其一，'), r('标题限定"低资源"，研究内容却按高资源语言范式撰写', { bold: true }), r('。全文未设置任何针对低资源条件的专门方法学要求，题文之间存在逻辑缺口，这是最需要修补之处。')]));
children.push(bullet([r('其二，'), r('考核指标以识别准确率（accuracy）为核心，且缺少泛化性与鲁棒性约束', { bold: true }), r('。按现有写法，承担单位可以在未实质解决关键科学问题的情况下达标，指标的甄别功能失效。')]));
children.push(bullet([r('其三，'), r('"多类别"的定位与"不少于 2 类"的门槛自相矛盾', { bold: true }), r('，且未区分"事实真伪判定"与"内容合规判定"这两类性质不同的任务，易引入系统性标签噪声。')]));
children.push(p('总体结论为：研究方向应予支持，但考核指标体系需作实质性修订后方宜发布。'));

// ---- 三、主要问题与修改建议 ----
children.push(h1('三、主要问题与修改建议'));

children.push(h2('（一）关于合理性'));

children.push(item('1. 数据总量偏小，且缺少分层结构约束。', '指南要求"总样本数≥2 万条"，但该数据库需同时覆盖文本、图像、视频三种模态，篡改、图文变造、AIGC 生成等多个类别，以及藏、汉两个语种和真、伪两极标签。按上述维度均摊后，每个细分单元可能仅剩数百条，既不足以支撑模型训练，也不足以支撑具有统计显著性的评测——在 300 条测试样本规模上，90% 与 87% 的差异通常落在置信区间以内。作为藏语领域首个数据集，2 万条的总量可以接受，但必须写明结构，否则易被稀释为不可用的数据集。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('改为分层指标——文本类≥15,000 条（其中藏文原生语料≥10,000 条，非机器翻译）；图文对≥5,000 组（含跨模态错配样本≥1,500 组）；视频≥2,000 条且总时长≥50 小时；每一细分类别的测试集≥500 条；并明确规定藏文原生语料比例≥60%，以限制以汉文语料机器翻译充抵样本量的做法。')]));

children.push(item('2. 未设数据质量与标注规范条款，属关键缺失。', '藏语标注人力极度稀缺，若不设置质量硬约束，最终交付的很可能是标签噪声较大的数据集，后续全部模型指标将失去意义。'));
children.push(advise([
  r('建议：', { bold: true, font: HEI }),
  r('增列以下硬性要求——（1）母语者双人独立标注并设第三方仲裁，标注一致性 Cohen’s κ≥0.80，争议样本单独标记保留；（2）公开发布藏汉双语标注手册，含类别定义、边界案例与判定流程；（3）标注须附证据来源与核查依据；（4）语料覆盖卫藏、康、安多三大方言区，并说明乌金体（'),
  tib('དབུ་ཅན'),
  r('）与乌梅体（'),
  tib('དབུ་མེད'),
  r('）字体差异、Unicode 规范化（NFC/NFD、叠加字、缩写符 bsdus rtags）的处理方案；（5）训练集与测试集按时间切分（temporal split），禁止随机划分，以避免同一事件跨集泄漏造成指标虚高。'),
]));

children.push(item('3. 缺少数据共享与可复现机制。', '涉藏语料存在合规敏感性，但若完全不可共享，"构建数据库 1 个"将成为不可验证、不可复现、无法沉淀为学界公共资产的内部资产，学术价值大幅折损。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('明确数据分级共享机制——公开发布层（特征向量、感知哈希、去标识文本、样本编号与标签）、受控申请层（签署使用协议后供学术研究）、内部管控层。既满足合规要求，又保证成果的可引用性与可验证性。')]));

children.push(item('4. 伦理、合规与偏差审计条款缺失。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('补充《个人信息保护法》《数据安全法》合规说明与脱敏方案；补充标注人员接触极端、暴力内容的心理健康保护措施；补充模型偏差审计要求，即报告在不同方言、地域、宗教话题、账号类型上的误报率差异（如各子群假阳性率极差≤3 个百分点）。最后一项不仅是伦理要求，也是科学性要求——低资源语言模型极易将"方言特征"误学为"虚假特征"。')]));

children.push(item('5. "自动化管控"的表述宜作调整。', '研究内容中"实现涉藏网络内容风险的自动化筛查与精准管控"一句，将"自动化"与"管控"连用，易被理解为由模型直接决定处置。在当前技术水平下，藏语检测器的误报率必然显著高于中英文，该表述既存在技术风险，也存在应用风险。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('修改为"自动化筛查、分级预警与人工复核闭环"，并补充要求：系统输出须包含可核查证据与置信度；保留完整审计日志；建立误判纠错与申诉回溯机制。此项修改是以可交付的承诺替换不可行的承诺，对项目本身亦为保护。')]));

children.push(h2('（二）关于科学性'));

children.push(item('1. 以识别准确率作为核心指标在科学上不成立，为最需修改的一条。', '虚假信息检测是天然的类别不平衡任务，真实网络流量中虚假信息占比通常低于 10%。在此分布下，模型只需"全部判为真"即可获得 90% 以上的准确率。因此"识别准确率≥90%"这一指标不具备甄别能力。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('以宏平均 F1（macro-F1）≥0.85 与 AUC≥0.92 替代准确率，并分类别报告精确率与召回率；增设治理场景关键指标"假阳性率≤1% 时召回率≥70%"，以约束对真实内容的误伤；增设置信度校准误差 ECE≤0.05；要求报告 95% 置信区间与显著性检验结果。')]));

children.push(item('2. "藏汉跨语言语义匹配准确率≥85%"定义不清，无法验收。', '"语义匹配准确率"并非标准指标，其任务形式、数据来源与难度均未界定。以简单双语句对测试可轻易超过 95%，以真实社交媒体噪声文本测试则可能低于 60%。该指标目前既不可比较，也不可验证。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('明确任务形式与评测协议，例如：藏汉双语句对挖掘（BUCC/Tatoeba 式）Top-1 精确率≥85%，且干扰候选池规模≥10 万条；或藏汉跨语言语义相似度 Spearman 相关系数≥0.75。同时必须要求给出基线对比——相对 LaBSE、mBERT、CINO、NLLB 等现有多语模型在同一测试集上的最优结果，绝对提升≥8 个百分点。低资源语言研究的价值体现在相对提升；锁定绝对数值容易诱导承担单位挑选简单测试集。')]));

children.push(item('3. "在公开虚假信息基准数据集上≥90%"一条形同虚设。', '现有公开虚假信息基准中基本不包含藏语数据。若在 Weibo、Fakeddit、FakeSV 等中英文基准上测试，一方面部分基准的已发表方法已超过 90%，指标不具挑战性；另一方面该结果无法证明藏语处理能力。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('明确指定基准清单与数据划分协议（如在 FakeSV、NewsCLIPpings、DGM4、GenImage 中各选其一），并将要求改为跨域与跨时间泛化——在训练中未出现的数据域上，macro-F1 不低于同域结果的 85%。')]));

children.push(item('4. AIGC 检测缺少泛化性与鲁棒性指标，构成学术上的关键缺口。', 'AIGC 检测领域已形成基本共识：同分布内的检测准确率参考价值有限，对未见生成器的泛化能力与对后处理的鲁棒性才是核心问题。指南研究内容提出"隐匿痕迹挖掘与不变特征提取"，方向正确——"不变特征"正是针对泛化问题——但考核指标中没有任何对应条款，导致研究内容与考核指标脱节。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('补充三项指标——（1）跨生成器泛化：对训练时未见的≥3 种生成模型（含至少 1 种项目执行期内新出现的模型）AUC≥0.85；（2）后处理鲁棒性：经 JPEG 压缩（质量因子 50）、二次转码、裁剪、缩放、加噪、截屏重拍后，AUC 下降≤5 个百分点；（3）对抗鲁棒性：设置红队评测环节，在改写洗稿、对抗扰动、跨语言转译规避等条件下报告性能衰减，衰减幅度≤10 个百分点。')]));

children.push(item('5. 响应时间指标口径不明。', '"单条虚假信息检测响应时间≤1s"对文本模态过于宽松，对长视频则不具可行性，且未说明硬件配置、并发条件，以及是否包含证据检索环节。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('按模态分列——文本 P99 延迟≤300ms；图文 P99 延迟≤1s；视频处理耗时≤0.3×视频时长（或明确为每分钟视频≤20s）。同时补充并发吞吐量（≥50 QPS）、明确硬件配置口径，并规定以 P99 分位延迟而非平均延迟考核。')]));

children.push(item('6. 缺少第三方盲测机制。', '自建数据集、自行测试、自报 90% 的验收方式缺乏公信力，亦不符合本领域评测惯例。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('留出测试集由项目管理机构或第三方合作单位持有并组织盲测；更进一步，可要求项目牵头组织首个藏语虚假信息检测公开评测任务（参照 CLEF CheckThat!、SemEval 组织模式）。后者本身即构成高价值的学术贡献，且远比"申请发明专利 3 项"更能体现领域引领性。')]));

children.push(item('7. 缺少基线对比、消融实验与错误分析要求。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('要求与不少于 3 类代表性方法（含多模态大模型的零样本、少样本结果）在统一协议下对比；要求提供关键模块的消融实验；要求提交错误分析报告，含典型失败模式分类，并在结题研究报告中明确说明方法的失效边界。')]));

children.push(item('8. "事实真伪判定"与"内容合规判定"必须分离。', '"涉藏敏感篡改内容"这一表述将 veracity（事实真伪）与 harmfulness/compliance（有害性、合规性）混为一体。两者的标注体系、判定依据、技术方法与评价指标完全不同，且"真实但敏感"与"虚假但无害"两类样本大量存在。若混合为单一标签训练，必然引入系统性标签噪声，模型可能习得"话题敏感度"而非"伪造痕迹"，评测结果亦失去解释力。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('在标注体系中设置相互正交的多维标签（真实性、伪造类型、伪造技术、危害等级、传播态势），分别建模、分别评价。此项为提升本指南科学性的关键修改。')]));

children.push(h2('（三）关于先进性'));

children.push(item('1. "低资源"未落实到方法层面，为最大缺口。', '标题中的核心限定词在研究内容中没有任何对应任务。低资源语言检测的关键技术恰恰是一批专门方法，建议在研究内容中单列一项，并至少涵盖：'));
children.push(bullet([r('跨语言迁移与知识蒸馏', { bold: true }), r('：由中英文高资源检测器向藏语迁移，包括教师—学生蒸馏、对抗式表征对齐、adapter/LoRA 等参数高效迁移方法；')]));
children.push(bullet([r('数据高效学习', { bold: true }), r('：少样本与零样本学习、主动学习（将稀缺的母语标注力量投向信息量最大的样本）、弱监督与自训练、课程学习；')]));
children.push(bullet([r('合成数据构造', { bold: true }), r('：可控生成藏文虚假样本用于训练与压力测试，并说明合成数据与真实数据的分布差异评估方法；')]));
children.push(bullet([r('跨语言叙事溯源', { bold: true }), r('：对同一虚假叙事的藏、汉、英多语版本进行对齐与溯源。涉藏跨境虚假信息常先在其他语种出现、再译入藏文，出现的时间先后本身即是强判别信号。此项既是本项目相对通用检测方法最具特色的创新点，也是低资源条件下最具可行性的技术路径，建议明确写入。')]));

children.push(item('2. 藏文自然语言处理的基础环节被跳过。', '上游问题不解决，下游语义表征不可能可靠。藏文的特有难点包括：词间无空格、音节点（tsheg）切分、丰富的黏着形态与格助词、Unicode 编码变体与叠加字、缩写符号、藏文数字、Wylie 转写与汉字音译混排、社交媒体文本中的藏汉码切换（code-switching），以及藏文 OCR 噪声（乌梅体与手写体识别率偏低）。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('单列"藏文文本规范化与基础处理"子任务，并将"开源藏文处理工具包（规范化、分词、转写、OCR 后校正）≥1 套"列入考核指标。对低资源语言而言，一套可用的开源基础工具，其实际学术与社会贡献显著超过 3 项发明专利。')]));

children.push(item('3. 技术路线表述偏于传统，未体现 2024 年以后的范式演进。', '"统一语义表征—特征提取—检测框架"属于 2019 至 2021 年的主流范式。当前领域重心已转向：（1）多模态大模型（MLLM）结合检索增强生成（RAG）的证据式核查，即检索权威信源进行事实比对，而非仅依赖内容特征分类；（2）可解释、可溯源输出，即给出证据链而非黑箱标签，这也是治理场景的实际需求；（3）推理式核查，将真伪判定分解为主张抽取、证据检索、蕴含判断三个阶段。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('将"证据检索与可解释核查"写入研究内容，并配套建设藏文事实核查知识底座（权威发布信息、藏文百科与辞书、历史核查案例库）。相应增设指标：证据召回率≥70%，人工评估的证据可用率≥80%。缺少知识底座，检索增强路线无从落地；建成之后，项目成果的沉淀价值亦将显著提升。')]));

children.push(item('4. 伪造类别体系需扩展并明确定义。', '"不少于 2 类"与题目"多类别"的定位直接冲突，且研究内容自身已列出三类。同时，类别体系遗漏了跨模态错配（out-of-context, OOC），即以真实图片配错误文字说明的造假形态。此类造假成本最低、在涉藏议题中最为常见（将其他时间、地点的真实影像重新配文），且常规篡改检测方法对其完全无效——图像本身并不存在任何篡改痕迹。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('明确类别体系（taxonomy）并将门槛提高至不少于 4 类：①文本谣言与事实性错误；②跨模态错配 OOC；③局部篡改（拼接、修复填充、换脸）；④全合成 AIGC 内容（图像、视频、AI 配音）；⑤机器翻译洗稿与跨语言改写。')]));

children.push(item('5. 视频模态的技术路径未予交代，存在不可行风险。', '若涉及藏语深度伪造视频检测，则依赖藏语语音识别与视听对齐语料，而藏语 ASR 目前性能有限，藏语视听（唇动—语音）语料几近于无。指南仅写明"覆盖视频"而未说明技术路径，存在承诺无法兑现的风险。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('二者择一并写明：或将视频部分限定为视觉伪造痕迹检测、字幕 OCR 与说话人身份一致性校验，不依赖藏语 ASR；或将"藏语 ASR 与视听语料建设"作为显式子任务并配套相应资源与指标。含糊处理是最不可取的选择。')]));

children.push(item('6. 缺少传播结构与账号行为信号。', '在低资源语言条件下，内容侧信号本身较弱（模型能力有限、语料稀缺），此时传播结构与账号行为信号的判别力往往高于内容信号。'));
children.push(advise([r('建议：', { bold: true, font: HEI }), r('补充传播图与转发级联特征、账号协同行为检测、跨平台同源内容溯源等研究内容。此项亦构成对纯内容方法的重要补充与创新点。')]));

// ---- 四、考核指标修订建议对照表 ----
children.push(h1('四、考核指标修订建议对照表'));
children.push(p('下表所列建议表述可直接用于修改指南文本。'));
const cw = [3300, 6338];
children.push(table(cw, [
  hdrRow(['原文表述', '建议修订为'], cw),
  row(['总样本数≥2 万条', '总样本数≥2 万条，其中文本≥1.5 万条（藏文原生≥1 万条）、图文对≥5,000 组（含跨模态错配≥1,500 组）、视频≥2,000 条且总时长≥50 小时；标注一致性 Cohen’s κ≥0.80；训练集与测试集按时间切分；公开藏汉双语标注规范 1 份'], cw),
  row(['藏汉跨语言语义匹配准确率≥85%', '藏汉双语句对挖掘 Top-1 精确率≥85%（干扰候选池≥10 万条），或跨语言语义相似度 Spearman 相关系数≥0.75；相对 LaBSE、CINO、NLLB 等公开基线的最优结果提升≥8 个百分点'], cw),
  row(['支持不少于 2 类涉藏虚假信息的隐匿痕迹挖掘与不变特征提取', '支持不少于 4 类（文本谣言、跨模态错配、局部篡改、全合成 AIGC）；对未见生成模型（≥3 种）AUC≥0.85；常见后处理扰动下 AUC 衰减≤5 个百分点；对抗规避条件下衰减≤10 个百分点'], cw),
  row(['在公开虚假信息基准数据集上的识别准确率≥90%', '在指定公开基准上 macro-F1 不低于已发表最优结果；跨域测试 macro-F1≥同域结果的 85%（须明确基准清单与划分协议）'], cw),
  row(['在自建藏汉双语多模态数据集上的识别准确率≥90%', 'macro-F1≥0.85、AUC≥0.92、假阳性率≤1% 时召回率≥70%、校准误差 ECE≤0.05；留出测试集由第三方持有并盲测；报告 95% 置信区间'], cw),
  row(['单条虚假信息检测响应时间≤1s', '文本 P99≤300ms、图文 P99≤1s、视频≤0.3×时长；并发吞吐≥50 QPS；明确硬件配置口径及是否含证据检索环节'], cw),
  row(['申请发明专利≥3 项', '申请发明专利≥2 项；开源数据集、模型或评测基准≥1 项；开源藏文基础处理工具≥1 套；编制藏文虚假信息标注规范或数据分级标准≥1 项'], cw),
  row(['在西藏开展应用示范≥1 处', '应用示范≥1 处，连续稳定运行≥6 个月，具备人工复核闭环、审计日志与误判纠错机制，出具第三方使用评价报告 1 份'], cw),
]));

// ---- 五、成果与人才指标 ----
children.push(h1('五、成果与人才培养指标的意见'));
const gw = [3000, 6638];
children.push(table(gw, [
  hdrRow(['现有指标', '评审意见'], gw),
  row(['发明专利≥3 项、软件著作权≥3 项', '对语义表征一类基础研究而言，专利并非合适的成果载体，易催生低质量申请。建议弱化专利要求，增设开源数据集、模型或评测基准，开源藏文基础工具，以及标注规范、数据分级标准等标准化成果'], gw),
  row(['高水平论文≥3 篇，其中西藏本地期刊≥1 篇', '"高水平"与"本地期刊"之间存在内在张力，可能导致为满足指标而降低质量。建议改为"其中面向本地的成果≥1 项，可为藏文期刊论文、藏文技术报告、行业标准或白皮书"，并明确"高水平"的界定口径'], gw),
  row(['科普活动≥1 场次、≥50 人次', '偏低。虚假信息治理的长效手段在于提升公众媒介素养。建议提高至≥3 场次、≥300 人次，并要求形成面向中小学与基层的藏语科普材料≥1 套——藏语科普材料本身即为稀缺公共品'], gw),
  row(['科研助理岗位≥1 个、聘用西藏籍科研助理≥1 个', '对本地能力建设的贡献有限。建议增设藏语标注与数据治理人员培训≥20 人次，并与西藏本地高校联合培养研究生≥2 名'], gw),
  row(['在西藏开展应用示范≥1 处', '未指明示范主体与深度。建议明确示范单位类型（网信、公安、藏文媒体或平台），并对运行时长、累计筛查量、人工复核采纳率与误判纠错记录提出可核查要求'], gw),
]));

// ---- 六、项目管理条款 ----
children.push(h1('六、建议补充的项目管理条款'));
children.push(p('指南未设置阶段性里程碑，而本项目的主要风险恰集中于执行前期，建议补充如下条款：'));
children.push(bullet([r('风险应对说明', { bold: true }), r('（建议列为申报书必答项）：涉藏数据获取受限、藏语标注人力不足、藏语基座模型缺失、生成模型快速迭代导致检测器失效等风险的应对方案；')]));
children.push(bullet([r('中期考核节点', { bold: true }), r('（第 12 个月）：交付标注规范、种子数据集（不低于总规模的 30%）、基线系统及基线评测结果；')]));
children.push(bullet([r('数据与模型的持续维护承诺', { bold: true }), r('：项目结题后不少于 2 年的数据集维护与生成器更新机制。AIGC 检测数据集若不持续更新，约两年内即基本失效。')]));

// ---- 七、优先级 ----
children.push(h1('七、修改建议优先级'));
const pw = [700, 7238, 1700];
children.push(table(pw, [
  hdrRow(['序号', '修改建议', '重要程度'], pw),
  row(['1', '将识别准确率替换为 macro-F1、AUC 及低假阳性率下的召回率', '必须修改'], pw),
  row(['2', '补齐 AIGC 跨生成器泛化与后处理鲁棒性指标', '必须修改'], pw),
  row(['3', '在研究内容中补写低资源条件下的专门方法学', '必须修改'], pw),
  row(['4', '补充标注规范、一致性系数、时间切分等数据质量硬指标', '建议修改'], pw),
  row(['5', '分离"事实真伪判定"与"内容合规判定"标签维度', '建议修改'], pw),
  row(['6', '明确跨语言语义匹配指标的任务定义与基线对比方式', '建议修改'], pw),
  row(['7', '类别门槛由 2 类提高至 4 类，并补入跨模态错配 OOC', '建议修改'], pw),
  row(['8', '引入第三方盲测机制或组织公开评测任务', '建议修改'], pw),
  row(['9', '"自动化管控"改为"分级预警与人工复核闭环"，补充偏差审计与误判纠错', '建议修改'], pw),
  row(['10', '调整成果结构，弱化专利，强化开源数据、工具、标准与本地能力建设', '可供参考'], pw),
]));
children.push(p('其中第 1 至 3 项属于"不予修改将导致项目虽达标但缺乏实际科研价值"的问题，建议优先处理；第 4、5 项决定所建数据资产的长期可用性；其余为完善性建议。'));

// ---- 八、评审结论 ----
children.push(h1('八、评审结论'));
const kw = [8138, 1500];
children.push(table(kw, [
  hdrRow(['结论意见', '选定'], kw),
  row(['建议按原文发布', [cellPara('　', { alignment: AlignmentType.CENTER })]], kw),
  row(['建议修改考核指标后发布', [cellPara('√', { alignment: AlignmentType.CENTER, bold: true, font: HEI })]], kw),
  row(['建议作重大修改后再次评审', [cellPara('　', { alignment: AlignmentType.CENTER })]], kw),
  row(['建议不予发布', [cellPara('　', { alignment: AlignmentType.CENTER })]], kw),
]));
children.push(p('综合意见：本指南所设研究方向具有明确的学术空白与治理需求，立项必要性充分，建议予以支持。但现有考核指标体系存在可被规避、不可验收、与研究内容脱节等问题，且"低资源"这一核心定位未落实到方法层面。建议按本意见第四节所列对照表修订考核指标，按第三节（三）补充低资源专门方法学与藏文基础处理任务，修改完成后发布。', { before: 160 }));

children.push(spacer(400));
children.push(new Paragraph({
  children: [r('评审专家（签名）：______________________')],
  spacing: { line: 400, after: 120 },
  indent: { left: 4200 },
}));
children.push(new Paragraph({
  children: [r('日　　期：________年______月______日')],
  spacing: { line: 400 },
  indent: { left: 4200 },
}));

// ================= assemble =================

const doc = new Document({
  creator: '专家评审',
  title: '专家评审意见书——指南18 面向低资源藏语环境的多类别虚假信息检测关键技术研究与应用示范',
  description: '对指南18的合理性、科学性、先进性评审意见',
  styles: {
    default: {
      document: { run: { font: SONG, size: 24 }, paragraph: { spacing: { line: 360 } } },
      heading1: { run: { font: HEI, size: 28, bold: true, color: '000000' } },
      heading2: { run: { font: HEI, size: 24, bold: true, color: '000000' } },
    },
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1440, bottom: 1440, left: 1418, right: 1418 },
      },
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({ children: ['— ', PageNumber.CURRENT, ' —'], font: SONG, size: 20 })],
        })],
      }),
    },
    children,
  }],
});

Packer.toBuffer(doc).then((b) => {
  fs.writeFileSync(process.argv[2], b);
  console.log('wrote', process.argv[2], b.length, 'bytes');
});
