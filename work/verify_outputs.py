from pathlib import Path
import re
import zipfile

import fitz
from bs4 import BeautifulSoup
from docx import Document

ROOT = Path(r"D:\project\中国近代史复习")
checks = []


def check(name, condition, detail):
    checks.append((name, bool(condition), detail))


def count(pattern, text, flags=0):
    return len(re.findall(pattern, text, flags))


required = [
    ROOT / "中国近代史纲要复习资料.md",
    ROOT / "中国近代史纲要复习资料.html",
    ROOT / "中国近代史纲要复习资料.docx",
    ROOT / "中国近代史纲要复习资料.pdf",
    ROOT / "latex" / "main.tex",
    ROOT / "latex" / "main.pdf",
]
for path in required:
    check(f"存在 {path.relative_to(ROOT)}", path.exists() and path.stat().st_size > 10000, f"{path.stat().st_size if path.exists() else 0} bytes")

# Markdown
md = (ROOT / "中国近代史纲要复习资料.md").read_text(encoding="utf-8")
check("MD 一级章节数", count(r"(?m)^# ", md) == 18, f"title + 17 = {count(r'(?m)^# ', md)}")
check("MD 课后习题数", count(r"(?m)^### 第\d+题 ", md) == 37, count(r"(?m)^### 第\d+题 ", md))
check("MD 参考答案数", md.count("**参考答案**") == 37, md.count("**参考答案**"))
check("MD 图数", md.count("](figures/png/") == 24, md.count("](figures/png/"))
check("MD 表格分隔行数", count(r"(?m)^\|---", md) == 32, count(r"(?m)^\|---", md))
check("MD 字数", count(r"[\u4e00-\u9fff]", md) > 50000, f"汉字 {count(r'[\u4e00-\u9fff]', md)}")

# HTML
soup = BeautifulSoup((ROOT / "中国近代史纲要复习资料.html").read_text(encoding="utf-8"), "html.parser")
check("HTML 答案折叠块", len(soup.select("details.answer")) == 37, len(soup.select("details.answer")))
check("HTML 答案均含参考答案", sum("参考答案" in d.get_text() for d in soup.select("details.answer")) == 37, sum("参考答案" in d.get_text() for d in soup.select("details.answer")))
check("HTML 表格数", len(soup.select(".table-wrap table")) == 32, len(soup.select(".table-wrap table")))
check("HTML 图数", len(soup.select("figure.tikz-figure")) == 24, len(soup.select("figure.tikz-figure")))
check("HTML 章节数", len(soup.select(".content h1")) == 17, len(soup.select(".content h1")))
check("HTML 二级标题数", len(soup.select(".content h2")) == 71, len(soup.select(".content h2")))
check("HTML 三级标题数", len(soup.select(".content h3")) == 80, len(soup.select(".content h3")))
ids = {el["id"] for el in soup.select("[id]")}
bad_links = [a["href"] for a in soup.select('a[href^="#"]') if a["href"][1:] not in ids]
check("HTML 内部锚点有效", not bad_links, f"bad={bad_links[:5]}")
bad_images = [img.get("src", "") for img in soup.select("img") if not img.get("src", "").startswith("data:image/")]
check("HTML 无外部资源", not soup.select("script[src], link[href]") and not bad_images, f"bad_images={len(bad_images)}")

# DOCX
docx_path = ROOT / "中国近代史纲要复习资料.docx"
doc = Document(docx_path)
styles = [p.style.name for p in doc.paragraphs]
h1 = styles.count("Heading 1")
h2 = styles.count("Heading 2")
h3 = styles.count("Heading 3")
q_headings = [p.text for p in doc.paragraphs if p.style.name == "Heading 3" and re.match(r"^第\d+题", p.text)]
blocks = [p for p in doc.paragraphs if p.style.name == "Block Text"]
groups = []
current = []
previous = None
for p in blocks:
    if previous is not None and p._p.getprevious() is previous._p:
        current.append(p)
    else:
        if current:
            groups.append(current)
        current = [p]
    previous = p
if current:
    groups.append(current)
group_texts = ["".join(p.text for p in group) for group in groups]
check("DOCX 章节数", h1 == 17, h1)
check("DOCX 二级标题数", h2 == 71, h2)
check("DOCX 三级标题数", h3 == 80, h3)
check("DOCX 课后习题数", len(q_headings) == 37, len(q_headings))
check("DOCX 答案块数", len(groups) == 37 and sum("参考答案" in text for text in group_texts) == 37, f"blocks={len(groups)} answers={sum('参考答案' in text for text in group_texts)}")
check("DOCX 表格数", len(doc.tables) == 32, len(doc.tables))
check("DOCX 图数", len(doc.inline_shapes) == 24, len(doc.inline_shapes))
for p in doc.paragraphs[:5]:
    pass
with zipfile.ZipFile(docx_path) as z:
    xml = z.read("word/document.xml").decode("utf-8")
    names = z.namelist()
check("DOCX 目录已更新", "TOC \\o" in xml and xml.count('w:val="TOC1"') == 17 and xml.count('w:val="TOC2"') == 71, f"TOC1={xml.count('w:val=\"TOC1\"')} TOC2={xml.count('w:val=\"TOC2\"')}")
sdt_match = re.search(r"<w:sdt>.*?</w:sdt>", xml, re.S)
toc_heading = ""
if sdt_match:
    first_para = re.search(r"<w:p(?: [^>]*)?>.*?</w:p>", sdt_match.group(0), re.S)
    if first_para:
        toc_heading = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", first_para.group(0)))
check("DOCX 目录标题为中文", re.sub(r"\s+", "", toc_heading) == "目录", toc_heading)
check("DOCX 页眉页脚存在", any("header" in n for n in names) and any("footer" in n for n in names), "ok")

# LaTeX
tex = (ROOT / "latex" / "main.tex").read_text(encoding="utf-8")
check("TeX 章节数", count(r"\\section\{", tex) == 17, count(r"\\section\{", tex))
check("TeX 二级标题数", count(r"\\subsection\{", tex) == 71, count(r"\\subsection\{", tex))
check("TeX 三级标题数", count(r"\\subsubsection\{", tex) == 80, count(r"\\subsubsection\{", tex))
check("TeX 课后习题数", count(r"\\subsubsection\{第\d+题", tex) == 37, count(r"\\subsubsection\{第\d+题", tex))
check("TeX 参考答案数", tex.count("\\textbf{参考答案}") == 37, tex.count("\\textbf{参考答案}"))
check("TeX 表格数", count(r"\\begin\{longtable\}", tex) == 32, count(r"\\begin\{longtable\}", tex))
check("TeX 图数", tex.count("\\begin{figure}[H]") == 24, tex.count("\\begin{figure}[H]"))
log = (ROOT / "latex" / "main.log").read_text(encoding="utf-8", errors="replace")
check("TeX 编译无 Warning", count(r"(?m)^.*Warning.*$", log) == 0, count(r"(?m)^.*Warning.*$", log))
check("TeX 无 Overfull", count(r"Overfull", log) == 0, count(r"Overfull", log))
check("TeX 无缺字", count(r"Missing character", log) == 0, count(r"Missing character", log))

# PDF
latex_pdf = fitz.open(ROOT / "latex" / "main.pdf")
pdf_text = "".join(page.get_text() for page in latex_pdf)
check("LaTeX PDF 页数", latex_pdf.page_count == 102, latex_pdf.page_count)
check("LaTeX PDF 书签数", len(latex_pdf.get_toc()) == 88, len(latex_pdf.get_toc()))
check("LaTeX PDF 关键内容", all(term in pdf_text for term in ["两个确立", "中国式现代化", "课后习题详解", "反侵略战争失败"]), "key terms found")
latex_pdf.close()
docx_pdf = fitz.open(ROOT / "work" / "docx_preview.pdf")
check("Word 导出 PDF 页数", docx_pdf.page_count == 110, docx_pdf.page_count)
docx_pdf.close()

for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL"), name, "|", detail)
failed = [name for name, ok, _ in checks if not ok]
print(f"\nTOTAL={len(checks)} FAILED={len(failed)}")
if failed:
    raise SystemExit(1)
