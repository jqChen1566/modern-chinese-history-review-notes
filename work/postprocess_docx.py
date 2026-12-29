from pathlib import Path
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

src = Path(sys.argv[1])
out = Path(sys.argv[2])
profile = sys.argv[3] if len(sys.argv) > 3 else "full"

doc = Document(src)
if profile == "compact":
    doc.core_properties.title = "中国近代史纲要复习资料（精简版）"
    doc.core_properties.subject = "38个复习考点与知识点一一对应"
else:
    doc.core_properties.title = "中国近代史纲要复习资料"
    doc.core_properties.subject = "中国近现代史纲要（2023年版）课程复习资料"
doc.core_properties.author = "复习资料"


def set_run_font(run, size=None, eastasia="宋体", ascii_font="Times New Roman", bold=None, color=None):
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), eastasia)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_page_number_start(section, start=0):
    sect_pr = section._sectPr
    existing = sect_pr.find(qn("w:pgNumType"))
    if existing is not None:
        existing.set(qn("w:start"), str(start))
        return
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), str(start))
    cols = sect_pr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(pg_num)
    else:
        sect_pr.append(pg_num)


for section in doc.sections:
    add_page_number_start(section, 0)

# 封面：添加副标题行和分隔线，插入分页
paragraphs = doc.paragraphs
date_para = next((p for p in paragraphs if p.style.name == "Date"), None)
if date_para is not None:
    tagline = date_para.insert_paragraph_before()
    tagline.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tagline.paragraph_format.space_before = Pt(4)
    tagline.paragraph_format.space_after = Pt(12)
    if profile == "compact":
        cover_line = "38个复习考点与知识点一一对应 · 考点总表 · 课后习题索引"
    else:
        cover_line = "导言与十章知识梳理 · 10组37道课后习题详解 · 大事年表与专题框架"
    tr = tagline.add_run(cover_line)
    set_run_font(tr, 11, "微软雅黑", "Microsoft YaHei", color=RGBColor(0x84, 0x23, 0x29))
    ppr = tagline._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "D8C8B6")
    pbdr.append(bottom)
    ppr.append(pbdr)
    page_break_p = OxmlElement("w:p")
    run = OxmlElement("w:r")
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    run.append(br)
    page_break_p.append(run)
    date_para._p.addnext(page_break_p)

# 目录标题汉化
for text_el in doc.element.body.iter(qn("w:t")):
    if text_el.text and "Table of Contents" in text_el.text:
        text_el.text = text_el.text.replace("Table of Contents", "目  录")

# 答案区域段落保持在同一页
block_paragraphs = [p for p in doc.paragraphs if p.style.name == "Block Text"]
groups = []
current = []
previous = None
for p in block_paragraphs:
    if previous is not None and p._p.getprevious() is previous._p:
        current.append(p)
    else:
        if current:
            groups.append(current)
        current = [p]
    previous = p
if current:
    groups.append(current)
for group in groups:
    for p in group:
        p.paragraph_format.keep_together = True
        p.paragraph_format.keep_with_next = True
    group[-1].paragraph_format.keep_with_next = False


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)


def set_cell_margins(table, top=40, bottom=40, left=70, right=70):
    tbl_pr = table._tbl.tblPr
    mar = tbl_pr.find(qn("w:tblCellMar"))
    if mar is None:
        mar = OxmlElement("w:tblCellMar")
        tbl_pr.append(mar)
    for edge, value in [("top", top), ("left", left), ("bottom", bottom), ("right", right)]:
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    old = tbl_pr.find(qn("w:tblBorders"))
    if old is not None:
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge, color in [("top", "C9B7A5"), ("left", "D8CCBE"), ("bottom", "C9B7A5"), ("right", "D8CCBE"), ("insideH", "E1D6C9"), ("insideV", "E7DDD2")]:
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6" if edge in ("top", "bottom") else "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


for table in doc.tables:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    set_cell_margins(table)
    rows = table.rows
    for r_idx, row in enumerate(rows):
        tr_pr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        tr_pr.append(cant)
        if r_idx == 0:
            header = OxmlElement("w:tblHeader")
            tr_pr.append(header)
        for cell in row.cells:
            if r_idx == 0:
                set_cell_shading(cell, "F3ECE3")
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.first_line_indent = Cm(0)
                paragraph.paragraph_format.space_before = Pt(1)
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.line_spacing = 1.25
                paragraph.paragraph_format.keep_with_next = False
                for run in paragraph.runs:
                    set_run_font(
                        run,
                        9.5,
                        "黑体" if r_idx == 0 else "宋体",
                        "Arial" if r_idx == 0 else "Times New Roman",
                        bold=True if r_idx == 0 else None,
                        color=RGBColor(0x3F, 0x2F, 0x26) if r_idx == 0 else None,
                    )

doc.save(out)
print(out)
