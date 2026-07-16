# -*- coding: utf-8 -*-
"""把修订稿 DOCX 忠实渲染为可阅读 HTML（正文/标题/表格/内嵌图片），供转 PDF 展示。"""
import io, base64, html
from docx import Document
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image

PATH = '/home/user/lee2982/审稿交付/面向西藏区域舆情_博士论文_修订稿.docx'
doc = Document(PATH)
rels = doc.part.related_parts

def img_tag(rid):
    try:
        part = rels[rid]
        data = part.blob
        im = Image.open(io.BytesIO(data)).convert('RGB')
        w, h = im.size
        if w > 1000:
            im = im.resize((1000, int(h*1000/w)))
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=82)
        b64 = base64.b64encode(buf.getvalue()).decode()
        return f'<img src="data:image/jpeg;base64,{b64}"/>'
    except Exception:
        return ''  # WMF(公式)等无法解码 -> 跳过

def para_images(p):
    out = []
    for blip in p._p.findall('.//' + qn('a:blip')):
        rid = blip.get(qn('r:embed'))
        if rid:
            t = img_tag(rid)
            if t: out.append(t)
    return out

STYLE_MAP = {
    'Heading 1': 'h1', 'Heading 2': 'h2', 'Heading 3': 'h3', 'Heading 4': 'h4',
    '图片标题': 'figcap', '表格标题': 'tabcap', '参考文献条目': 'ref',
    '摘要正文': 'abs', '英文摘要正文': 'abs', '英文摘要标题': 'h2', '摘要标题': 'h2',
}

def render_table(t):
    rows = []
    for ri, row in enumerate(t.rows):
        cells = []
        tag = 'th' if ri == 0 else 'td'
        for c in row.cells:
            txt = html.escape(c.text.strip()).replace('\n', '<br>')
            cells.append(f'<{tag}>{txt}</{tag}>')
        rows.append('<tr>' + ''.join(cells) + '</tr>')
    return '<div class="tblwrap"><table>' + ''.join(rows) + '</table></div>'

parts = []
for child in doc.element.body.iterchildren():
    if isinstance(child, CT_P):
        p = Paragraph(child, doc)
        txt = p.text.strip()
        imgs = para_images(p)
        style = p.style.name if p.style else 'Normal'
        cls = STYLE_MAP.get(style, 'p')
        if imgs:
            parts.append('<div class="fig">' + ''.join(imgs) + '</div>')
        if not txt:
            continue
        et = html.escape(txt)
        if cls == 'h1':
            parts.append(f'<h1>{et}</h1>')
        elif cls == 'h2':
            parts.append(f'<h2>{et}</h2>')
        elif cls == 'h3':
            parts.append(f'<h3>{et}</h3>')
        elif cls == 'h4':
            parts.append(f'<h4>{et}</h4>')
        elif cls == 'figcap':
            parts.append(f'<p class="cap figcap">{et}</p>')
        elif cls == 'tabcap':
            parts.append(f'<p class="cap tabcap">{et}</p>')
        elif cls == 'ref':
            parts.append(f'<p class="ref">{et}</p>')
        elif cls == 'abs':
            parts.append(f'<p class="abs">{et}</p>')
        else:
            parts.append(f'<p>{et}</p>')
    elif isinstance(child, CT_Tbl):
        parts.append(render_table(Table(child, doc)))

body = '\n'.join(parts)
htmldoc = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<style>
@page {{ size: A4; margin: 20mm 18mm; }}
body {{ font-family:"Noto Serif CJK SC","Source Han Serif SC","WenQuanYi Zen Hei",serif;
  font-size:10.5pt; line-height:1.7; color:#1a1a1a; }}
h1 {{ font-size:17pt; margin:26px 0 12px; padding-top:8px; border-top:2px solid #2F5597;
  color:#2F5597; page-break-before:always; }}
h1:first-of-type {{ page-break-before:avoid; }}
h2 {{ font-size:13.5pt; color:#2F5597; margin:20px 0 8px; }}
h3 {{ font-size:12pt; color:#333; margin:16px 0 6px; }}
h4 {{ font-size:11pt; color:#444; margin:12px 0 4px; }}
p {{ margin:6px 0; text-align:justify; text-indent:2em; }}
p.abs {{ text-indent:2em; }}
p.cap {{ text-align:center; text-indent:0; font-size:9.5pt; color:#333; margin:6px 0; font-weight:bold; }}
p.ref {{ text-indent:-2em; margin-left:2em; text-align:left; font-size:9pt; margin:2px 0; }}
.tblwrap {{ overflow-x:auto; margin:8px 0 14px; }}
table {{ border-collapse:collapse; width:100%; font-size:8.8pt; }}
th,td {{ border:none; padding:4px 7px; text-align:left; vertical-align:top; }}
table {{ border-top:1.5px solid #333; border-bottom:1.5px solid #333; }}
tr:first-child th {{ border-bottom:1px solid #333; font-weight:bold; background:#f4f6fa; }}
.fig {{ text-align:center; margin:10px 0; page-break-inside:avoid; }}
.fig img {{ max-width:82%; height:auto; border:1px solid #eee; }}
</style></head><body>
{body}
</body></html>"""
open('/tmp/revised.html', 'w').write(htmldoc)
print('HTML bytes:', len(htmldoc), '| paragraphs+tables blocks:', len(parts))
