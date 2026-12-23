from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\project\中国近代史复习")
WORK = ROOT / "work"
BASE = WORK / "reference_default.docx"
OUT = WORK / "reference_custom.docx"

doc = Document(BASE)


def set_fonts(style, ascii_font, eastasia_font):
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), eastasia_font)
    rfonts.set(qn("w:cs"), ascii_font)


def set_border(style, edge="bottom", color="842329", size=12, space=4):
    ppr = style.element.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    border = OxmlElement(f"w:{edge}")
    border.set(qn("w:val"), "single")
    border.set(qn("w:sz"), str(size))
    border.set(qn("w:space"), str(space))
    border.set(qn("w:color"), color)
    pbdr.append(border)


def set_shading(style, fill):
    ppr = style.element.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


normal = doc.styles["Normal"]
set_fonts(normal, "Times New Roman", "宋体")
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor(0x24, 0x21, 0x1F)
normal.paragraph_format.line_spacing = 1.55
normal.paragraph_format.space_after = Pt(4)
normal.paragraph_format.space_before = Pt(0)

for name in ["Body Text", "First Paragraph"]:
    style = doc.styles[name]
    set_fonts(style, "Times New Roman", "宋体")
    style.font.size = Pt(10.5)
    style.font.color.rgb = RGBColor(0x24, 0x21, 0x1F)
    style.paragraph_format.first_line_indent = Pt(21)
    style.paragraph_format.line_spacing = 1.6
    style.paragraph_format.space_after = Pt(4)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

compact = doc.styles["Compact"]
set_fonts(compact, "Times New Roman", "宋体")
compact.font.size = Pt(10.5)
compact.font.color.rgb = RGBColor(0x24, 0x21, 0x1F)
compact.paragraph_format.line_spacing = 1.55
compact.paragraph_format.space_before = Pt(0)
compact.paragraph_format.space_after = Pt(2)

block = doc.styles["Block Text"]
set_fonts(block, "Times New Roman", "宋体")
block.font.size = Pt(10)
block.font.color.rgb = RGBColor(0x3F, 0x37, 0x31)
block.paragraph_format.left_indent = Cm(0.25)
block.paragraph_format.right_indent = Cm(0.15)
block.paragraph_format.line_spacing = 1.52
block.paragraph_format.space_before = Pt(2)
block.paragraph_format.space_after = Pt(2)
set_shading(block, "FAF6F0")
set_border(block, "left", "BA965A", 18, 8)

h1 = doc.styles["Heading 1"]
set_fonts(h1, "Arial", "黑体")
h1.font.size = Pt(19)
h1.font.bold = True
h1.font.color.rgb = RGBColor(0x84, 0x23, 0x29)
h1.paragraph_format.page_break_before = True
h1.paragraph_format.space_before = Pt(0)
h1.paragraph_format.space_after = Pt(14)
h1.paragraph_format.line_spacing = 1.25
h1.paragraph_format.keep_with_next = True
set_border(h1, "bottom", "842329", 12, 6)

h2 = doc.styles["Heading 2"]
set_fonts(h2, "Arial", "黑体")
h2.font.size = Pt(14)
h2.font.bold = True
h2.font.color.rgb = RGBColor(0x84, 0x23, 0x29)
h2.paragraph_format.space_before = Pt(16)
h2.paragraph_format.space_after = Pt(6)
h2.paragraph_format.line_spacing = 1.3
h2.paragraph_format.keep_with_next = True

h3 = doc.styles["Heading 3"]
set_fonts(h3, "Arial", "黑体")
h3.font.size = Pt(12)
h3.font.bold = True
h3.font.color.rgb = RGBColor(0x3C, 0x2D, 0x27)
h3.paragraph_format.space_before = Pt(12)
h3.paragraph_format.space_after = Pt(4)
h3.paragraph_format.line_spacing = 1.3
h3.paragraph_format.keep_with_next = True

h4 = doc.styles["Heading 4"]
set_fonts(h4, "Arial", "黑体")
h4.font.size = Pt(11)
h4.font.bold = True
h4.font.color.rgb = RGBColor(0x3C, 0x2D, 0x27)

title = doc.styles["Title"]
set_fonts(title, "Arial", "黑体")
title.font.size = Pt(30)
title.font.bold = True
title.font.color.rgb = RGBColor(0x84, 0x23, 0x29)
title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(130)
title.paragraph_format.space_after = Pt(18)

subtitle = doc.styles["Subtitle"]
set_fonts(subtitle, "Arial", "微软雅黑")
subtitle.font.size = Pt(15)
subtitle.font.bold = False
subtitle.font.italic = False
subtitle.font.color.rgb = RGBColor(0x4A, 0x3C, 0x34)
subtitle.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.paragraph_format.space_before = Pt(0)
subtitle.paragraph_format.space_after = Pt(18)

date_style = doc.styles["Date"]
set_fonts(date_style, "Arial", "微软雅黑")
date_style.font.size = Pt(12)
date_style.font.color.rgb = RGBColor(0x6F, 0x65, 0x5D)
date_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
date_style.paragraph_format.space_before = Pt(12)

toc_heading = doc.styles["TOC Heading"]
set_fonts(toc_heading, "Arial", "黑体")
toc_heading.font.size = Pt(18)
toc_heading.font.bold = True
toc_heading.font.color.rgb = RGBColor(0x84, 0x23, 0x29)
toc_heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
toc_heading.paragraph_format.space_before = Pt(6)
toc_heading.paragraph_format.space_after = Pt(14)

for section in doc.sections:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.1)
    section.different_first_page_header_footer = True

# 页眉
header = doc.sections[0].header
header.is_linked_to_previous = False
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run("中国近现代史纲要复习资料")
hr.font.name = "Microsoft YaHei"
hr._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
hr.font.size = Pt(8.5)
hr.font.color.rgb = RGBColor(0x8A, 0x7D, 0x70)

# 页脚页码
footer = doc.sections[0].footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
run.font.name = "Times New Roman"
run.font.size = Pt(9)
run.font.color.rgb = RGBColor(0x7A, 0x6E, 0x63)
fld_begin = OxmlElement("w:fldChar")
fld_begin.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = " PAGE "
fld_sep = OxmlElement("w:fldChar")
fld_sep.set(qn("w:fldCharType"), "separate")
num = OxmlElement("w:t")
num.text = "1"
fld_end = OxmlElement("w:fldChar")
fld_end.set(qn("w:fldCharType"), "end")
run._r.append(fld_begin)
run._r.append(instr)
run._r.append(fld_sep)
run._r.append(num)
run._r.append(fld_end)

doc.save(OUT)
print(OUT)
