# LaTeX 版博士论文初稿工程

由 `论文初稿_修订版.docx` 自动转换生成，已在 TeX Live（XeLaTeX）下编译通过（192 页，`main.pdf` 为编译结果）。

## 编译

```bash
xelatex main.tex
xelatex main.tex   # 第二遍生成目录与书签
```

依赖：TeX Live 的 `ctex`、`fancyhdr`、`longtable/booktabs`、`adjustbox`、`soul`、`hyperref`；藏文需系统安装 Tibetan Machine Uni 字体（Windows 可改 `main.tex` 中 `\newfontfamily\tibfont` 为 `Microsoft Himalaya`）。

## 结构

```
main.tex                 主文件：页面(2cm/2.5cm)、章三号黑体/节四号宋体粗/小节小四黑体、
                         奇偶页眉、公式图表按章编号、上标引用宏 \upcite
chapters/frontmatter.tex 声明、中英文摘要（自动转换，需人工顺稿）
chapters/ch01..ch08.tex  第一章～第八章（ch08 含结论、致谢、参考文献、作者简介）
figures/media/           全部插图（22 张新示意图 + 结果图 + 公式位图）
```

## 与 Word 版的对应关系与已知事项

- 文内 247 处上标引用已转换为 `\upcite{refN}` 真引用，参考文献为 `thebibliography`（188 条，键 `ref1`–`ref188`），与 Word 版编号一一对应；重排编号时改键即可。
- 公式：OMML 公式已转为 LaTeX 数学；原 Word 中 17 个 MathType(OLE) 公式暂以位图（png）嵌入，建议后续手工改写为 LaTeX 公式。
- 封面为简化占位版，正式封面请套研究生院模板；摘要/声明页需人工顺稿分页。
- 藏文片段已用 `{\tibfont ...}` 显式标注（19 处）。
- 表格由 longtable 自动转换，个别宽表建议后续手工调列宽。
