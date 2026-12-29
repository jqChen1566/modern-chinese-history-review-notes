from pathlib import Path
import re
import zipfile

import fitz
from bs4 import BeautifulSoup
from docx import Document

ROOT = Path(r"D:\project\中国近代史复习")
checks = []

EXPECTED = [
    "鸦片战争是中国近代史的开端",
    "资本-帝国主义列强入侵中国的影响",
    "近代中国的社会性质",
    "近代中国的两大历史任务及其相互关系",
    "近代反侵略战争失败的根本原因和教训",
    "近代中国的三种政治力量对国家出路的探索历程及结局",
    "太平天国农民战争的性质和失败原因、教训",
    "洋务运动的性质、内容和失败原因、教训",
    "戊戌维新运动的性质、内容、失败原因、教训",
    "辛亥革命爆发的原因、过程、纲领、人物、意义、失败原因、教训",
    "新民主主义革命的历史背景、特点、开端",
    "新文化运动",
    "五四运动及其精神内核",
    "中国共产党的成立及其意义",
    "先进分子选择马克思主义的原因和过程",
    "大革命的意义、失败原因、经验教训",
    "遵义会议的内容、历史意义及经验",
    "长征胜利的意义及长征精神",
    "中华民族抗日战争的性质以及抗日民族统一战线建立的意义",
    "国民党的正面战场，战争的三个阶段、地位与作用",
    "中国共产党在抗日战争中路线、方针、地位与作用",
    "中国共产党是抗日战争的“中流砥柱”",
    "抗战胜利的标志、历史意义、原因、经验",
    "重庆谈判、“五四指示”、中国土地法大纲",
    "中国共产党成立在新民主主义革命时期的土地政策演变历程及意义",
    "中国共产党成立以来不同时期的统一战线政策及其影响",
    "新民主主义革命取得胜利的原因、基本经验和意义",
    "新中国成立的历史意义",
    "新民主主义社会的性质",
    "过渡时期总路线内涵、性质、意义、历史必然性",
    "社会主义制度在中国确立的历程、标志、意义",
    "建立独立的比较完整的工业体系和国民经济体系的重大意义",
    "党的十一届三中全会的内容及历史意义",
    "改革开放全面展开与邓小平南方谈话",
    "习近平新时代中国特色社会主义思想的历史地位",
    "“两个确立”的基本内容",
    "“走在前列的广东实践”之粤港澳大湾区建设",
    "《中共中央关于党的百年奋斗重大成就和历史经验的决议》",
]


def check(name, condition, detail):
    checks.append((name, bool(condition), detail))


def norm(text):
    return re.sub(r"\s+", "", text)


files = {
    "md": ROOT / "中国近代史纲要复习资料（精简版）.md",
    "html": ROOT / "中国近代史纲要复习资料（精简版）.html",
    "docx": ROOT / "中国近代史纲要复习资料（精简版）.docx",
    "pdf": ROOT / "中国近代史纲要复习资料（精简版）.pdf",
    "tex": ROOT / "latex" / "compact.tex",
    "latex_pdf": ROOT / "latex" / "compact.pdf",
}
for key, path in files.items():
    check(f"存在 {key}", path.exists() and path.stat().st_size > 1000, path.stat().st_size if path.exists() else 0)

md = files["md"].read_text(encoding="utf-8")
point_matches = re.findall(r"^## 考点(\d{2}) (.+)$", md, re.M)
check("MD 考点数量", len(point_matches) == 38, len(point_matches))
check("MD 38个考点顺序和标题", all(int(num) == i + 1 and norm(title) == norm(EXPECTED[i]) for i, (num, title) in enumerate(point_matches)), "ok")
check("MD 知识点总数", len(re.findall(r"\*\*K\d{2}-\d+ ", md)) == 164, len(re.findall(r"\*\*K\d{2}-\d+ ", md)))
check("MD 图数", md.count("](figures/png/") == 24, md.count("](figures/png/"))
check("MD 速记数量", md.count("**速记**") == 38, md.count("**速记**"))
check("MD 常见设问数量", md.count("**常见设问**") == 38, md.count("**常见设问**"))

# 逐考点核对 K 编号连续、与总表范围一致
blocks = re.split(r"^## 考点(\d{2}) ", md, flags=re.M)[1:]
table_rows = re.findall(r"^\| (\d{2}) \| .+? \| K(\d{2})-(\d+)～K\2-(\d+) \|", md, re.M)
ranges = {num: (int(start), int(end)) for num, _, start, end in table_rows}
check("总表覆盖38个考点", len(ranges) == 38, len(ranges))
range_ok = True
for i in range(0, len(blocks), 2):
    num = blocks[i]
    chunk = blocks[i + 1]
    codes = [int(x) for x in re.findall(rf"\*\*K{num}-(\d+) ", chunk)]
    if len(codes) < 3 or codes != list(range(1, len(codes) + 1)):
        range_ok = False
        print("BAD_CODES", num, codes)
    if ranges.get(num) != (1, len(codes)):
        range_ok = False
        print("BAD_RANGE", num, ranges.get(num), len(codes))
check("K编号连续且与总表一致", range_ok, "164 K items")

# HTML
soup = BeautifulSoup(files["html"].read_text(encoding="utf-8"), "html.parser")
check("HTML H1", len(soup.select(".content h1")) == 7, len(soup.select(".content h1")))
check("HTML H2", len(soup.select(".content h2")) == 41, len(soup.select(".content h2")))
check("HTML 表格", len(soup.select(".table-wrap table")) == 2, len(soup.select(".table-wrap table")))
check("HTML 图数", len(soup.select("figure.tikz-figure")) == 24, len(soup.select("figure.tikz-figure")))
check("HTML 38考点", len([h for h in soup.select(".content h2") if h.get_text(strip=True).startswith("考点")]) == 38, "ok")
ids = {el["id"] for el in soup.select("[id]")}
bad_links = [a["href"] for a in soup.select('a[href^="#"]') if a["href"][1:] not in ids]
check("HTML 内部锚点", not bad_links, bad_links[:3])
bad_images = [img.get("src", "") for img in soup.select("img") if not img.get("src", "").startswith("data:image/")]
check("HTML 无外部资源", not soup.select("script[src], link[href]") and not bad_images, f"bad_images={len(bad_images)}")

# DOCX
doc = Document(files["docx"])
styles = [p.style.name for p in doc.paragraphs]
check("DOCX H1", styles.count("Heading 1") == 7, styles.count("Heading 1"))
check("DOCX H2", styles.count("Heading 2") == 41, styles.count("Heading 2"))
check("DOCX 表格", len(doc.tables) == 2, len(doc.tables))
check("DOCX 图数", len(doc.inline_shapes) == 24, len(doc.inline_shapes))
with zipfile.ZipFile(files["docx"]) as z:
    xml = z.read("word/document.xml").decode("utf-8")
check("DOCX 目录", xml.count('w:val="TOC1"') == 7 and "TOC2" not in xml, f"TOC1={xml.count('w:val=\"TOC1\"')}")
check("DOCX 目录标题", "目" in xml and "录" in xml, "ok")

# TeX
tex = files["tex"].read_text(encoding="utf-8")
check("TeX section", len(re.findall(r"\\section\{", tex)) == 7, len(re.findall(r"\\section\{", tex)))
check("TeX subsection", len(re.findall(r"\\subsection\{", tex)) == 41, len(re.findall(r"\\subsection\{", tex)))
check("TeX 图数", tex.count("\\begin{figure}[H]") == 24, tex.count("\\begin{figure}[H]"))
log = (ROOT / "latex" / "compact.log").read_text(encoding="utf-8", errors="replace")
check("TeX 无 Warning", len(re.findall(r"(?m)^.*Warning.*$", log)) == 0, len(re.findall(r"(?m)^.*Warning.*$", log)))
check("TeX 无 Overfull", log.count("Overfull") == 0, log.count("Overfull"))
check("TeX 无缺字", log.count("Missing character") == 0, log.count("Missing character"))

pdf = fitz.open(files["pdf"])
check("PDF 页数", pdf.page_count == 42, pdf.page_count)
check("PDF 书签数", len(pdf.get_toc()) == 48, len(pdf.get_toc()))
text = "".join(page.get_text() for page in pdf)
check("PDF 关键内容", all(x in text for x in ["粤港澳大湾区", "十个坚持", "遵义会议", "新民主主义社会"]), "ok")
pdf.close()
docx_pdf = fitz.open(ROOT / "work" / "compact_docx_preview.pdf")
check("Word PDF 页数", docx_pdf.page_count == 42, docx_pdf.page_count)
docx_pdf.close()

for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL"), name, "|", detail)
failed = [name for name, ok, _ in checks if not ok]
print(f"\nTOTAL={len(checks)} FAILED={len(failed)}")
if failed:
    raise SystemExit(1)
