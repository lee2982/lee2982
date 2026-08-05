#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal HTML -> DOCX converter for the proposal document."""
import sys, re
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, OUT = sys.argv[1], sys.argv[2]
soup = BeautifulSoup(open(SRC, encoding='utf-8').read(), 'html.parser')
doc = Document()

# page setup + CJK fonts
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)

st = doc.styles['Normal']
st.font.name = 'Microsoft YaHei'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.4

for i, sz in ((1, 20), (2, 15), (3, 13), (4, 11.5)):
    hs = doc.styles['Heading %d' % i]
    hs.font.name = 'Microsoft YaHei'
    hs.font.size = Pt(sz)
    hs.font.bold = True
    hs.font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)
    hs.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')


# CT_TcPr / CT_PPr child order is schema-enforced; shd must precede these.
TCPR_AFTER_SHD = ('w:noWrap', 'w:tcMar', 'w:textDirection', 'w:tcFitText',
                  'w:vAlign', 'w:hideMark', 'w:headers', 'w:cellIns',
                  'w:cellDel', 'w:cellMerge', 'w:tcPrChange')
PPR_AFTER_SHD = ('w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap',
                 'w:overflowPunct', 'w:topLinePunct', 'w:autoSpaceDE',
                 'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid',
                 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:mirrorIndents',
                 'w:suppressOverlap', 'w:jc', 'w:textDirection',
                 'w:textAlignment', 'w:textboxTightWrap', 'w:outlineLvl',
                 'w:divId', 'w:cnfStyle', 'w:rPr', 'w:sectPr', 'w:pPrChange')


def _shd(hexcolor):
    el = OxmlElement('w:shd')
    el.set(qn('w:val'), 'clear')
    el.set(qn('w:color'), 'auto')
    el.set(qn('w:fill'), hexcolor)
    return el


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.insert_element_before(_shd(hexcolor), *TCPR_AFTER_SHD)


def shade_par(par, hexcolor):
    pPr = par._p.get_or_add_pPr()
    pPr.insert_element_before(_shd(hexcolor), *PPR_AFTER_SHD)


def emit_inline(par, node, bold=False):
    """Walk inline children, honouring <b>/<br>/<span>."""
    for ch in node.children:
        if isinstance(ch, NavigableString):
            txt = str(ch).replace('\n', ' ')
            txt = re.sub(r'\s+', ' ', txt)
            if txt.strip() or (txt == ' ' and par.runs):
                r = par.add_run(txt)
                r.bold = bold
                r.font.name = 'Microsoft YaHei'
                r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        elif isinstance(ch, Tag):
            if ch.name == 'br':
                par.add_run().add_break()
            elif ch.name in ('b', 'strong'):
                emit_inline(par, ch, True)
            elif ch.name == 'span':
                n0 = len(par.runs)
                emit_inline(par, ch, bold)
                if 'font-size:8pt' in (ch.get('style') or ''):
                    for r in par.runs[n0:]:
                        r.font.size = Pt(8)
            else:
                emit_inline(par, ch, bold)


def add_table(tag):
    rows = tag.find_all('tr', recursive=True)
    ncols = 0
    for tr in rows:
        n = sum(int(c.get('colspan', 1)) for c in tr.find_all(['th', 'td'], recursive=False))
        ncols = max(ncols, n)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for ri, tr in enumerate(rows):
        ci = 0
        for cell in tr.find_all(['th', 'td'], recursive=False):
            span = int(cell.get('colspan', 1))
            tc = t.cell(ri, ci)
            if span > 1:
                tc = tc.merge(t.cell(ri, min(ci + span - 1, ncols - 1)))
            tc.text = ''
            par = tc.paragraphs[0]
            par.paragraph_format.space_after = Pt(2)
            par.paragraph_format.line_spacing = 1.15
            emit_inline(par, cell, bold=(cell.name == 'th'))
            for r in par.runs:
                r.font.size = Pt(9)
            style = (cell.get('style') or '') + ' ' + ' '.join(cell.get('class', []))
            if cell.name == 'th':
                shade(tc, 'E4E4E4')
            elif 'f8d7da' in style:
                shade(tc, 'F8D7DA')
            elif 'k' in cell.get('class', []):
                shade(tc, 'FFF3CD')
            ci += span
    doc.add_paragraph()


body = soup.body or soup
for el in body.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'ul', 'ol', 'table'], recursive=False):
    if el.name in ('h1', 'h2', 'h3', 'h4'):
        lvl = int(el.name[1])
        p = doc.add_heading('', level=lvl)
        emit_inline(p, el)
        if lvl == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif el.name == 'p':
        cls = el.get('class', [])
        p = doc.add_paragraph()
        emit_inline(p, el)
        if 'note' in cls or 'k' in cls:
            p.paragraph_format.left_indent = Cm(0.4)
            for r in p.runs:
                r.font.size = Pt(9.5)
            shade_par(p, 'FFF3CD' if 'k' in cls else 'F2F2F2')
        if 'text-align:center' in (el.get('style') or ''):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif el.name in ('ul', 'ol'):
        sty = 'List Bullet' if el.name == 'ul' else 'List Number'
        for li in el.find_all('li', recursive=False):
            p = doc.add_paragraph(style=sty)
            emit_inline(p, li)
    elif el.name == 'table':
        add_table(el)

# python-docx's default template ships a <w:zoom/> with no w:percent, which
# fails XSD validation; give it the required attribute.
_zoom = doc.settings.element.find(qn('w:zoom'))
if _zoom is not None and _zoom.get(qn('w:percent')) is None:
    _zoom.set(qn('w:percent'), '100')

doc.save(OUT)
print('saved', OUT)
