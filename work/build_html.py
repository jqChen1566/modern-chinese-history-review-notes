from pathlib import Path
import base64
import html
import json
import re

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(r"D:\project\中国近代史复习")
WORK = ROOT / "work"
TEMPLATE = WORK / "templates" / "html_template.html"
CSS = WORK / "html_assets" / "style.css"
JS = WORK / "html_assets" / "app.js"
BODY = WORK / "master_body.md"
OUT = ROOT / "中国近代史纲要复习资料.html"

body_md = BODY.read_text(encoding="utf-8")
md = markdown.Markdown(
    extensions=["tables", "toc", "sane_lists"],
    extension_configs={"toc": {"permalink": False, "toc_depth": "1-3"}},
)
html_body = md.convert(body_md)
soup = BeautifulSoup(html_body, "html.parser")

for level in range(1, 5):
    for heading in soup.find_all(f"h{level}"):
        if not heading.get("id"):
            heading["id"] = f"heading-{len(soup.find_all(id=True)) + 1}"

# 将每道课后习题后的引用块转换为可折叠的答案区
exercise_count = 0
for h3 in list(soup.find_all("h3")):
    candidate = h3.find_next_sibling()
    while isinstance(candidate, NavigableString):
        candidate = candidate.find_next_sibling()
    if isinstance(candidate, Tag) and candidate.name == "blockquote":
        details = soup.new_tag("details", attrs={"class": "answer", "open": ""})
        summary = soup.new_tag("summary")
        summary.string = "参考答案与解析"
        details.append(summary)
        answer_body = soup.new_tag("div", attrs={"class": "answer-body"})
        candidate.extract()
        answer_body.append(candidate)
        details.append(answer_body)
        h3.insert_after(details)
        exercise_count += 1

assert exercise_count == 37, f"expected 37 exercises, got {exercise_count}"

for table in soup.find_all("table"):
    wrap = soup.new_tag("div", attrs={"class": "table-wrap"})
    table.wrap(wrap)

figure_count = 0
for img in list(soup.find_all("img")):
    src = img.get("src", "")
    if not src.startswith("figures/"):
        continue
    image_path = (ROOT / src).resolve()
    assert image_path.exists(), image_path
    alt = img.get("alt", "")
    img["src"] = "data:image/png;base64," + base64.b64encode(image_path.read_bytes()).decode("ascii")
    img["loading"] = "lazy"
    figure = soup.new_tag("figure", attrs={"class": "tikz-figure"})
    caption = soup.new_tag("figcaption")
    caption.string = alt
    parent_p = img.find_parent("p")
    img.extract()
    figure.append(img)
    figure.append(caption)
    if parent_p is not None and not parent_p.get_text(strip=True):
        parent_p.replace_with(figure)
    else:
        img.insert_before(figure)
    figure_count += 1

assert figure_count == 24, f"expected 24 figures, got {figure_count}"

# 生成侧栏目录：章为一级，节为二级
headings = [el for el in soup.find_all(["h1", "h2"]) if el.get("id")]
groups = []
current = None
for heading in headings:
    text = heading.get_text(" ", strip=True)
    href = "#" + heading["id"]
    if heading.name == "h1":
        current = {"title": text, "href": href, "sections": []}
        groups.append(current)
    elif heading.name == "h2" and current is not None:
        current["sections"].append({"title": text, "href": href})

toc_parts = []
for group in groups:
    toc_parts.append('<div class="toc-group">')
    toc_parts.append(f'<a class="toc-chapter" href="{html.escape(group["href"])}">{html.escape(group["title"])}</a>')
    if group["sections"]:
        toc_parts.append('<div class="toc-sections">')
        for section in group["sections"]:
            toc_parts.append(f'<a class="toc-section" href="{html.escape(section["href"])}">{html.escape(section["title"])}</a>')
        toc_parts.append("</div>")
    toc_parts.append("</div>")
toc_html = "\n".join(toc_parts)

template = TEMPLATE.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")
js = JS.read_text(encoding="utf-8")
rendered = (
    template.replace("{{CSS}}", css)
    .replace("{{TOC}}", toc_html)
    .replace("{{BODY}}", str(soup))
    .replace("{{JS}}", js)
)
OUT.write_text(rendered, encoding="utf-8")

# 供后续格式核对使用
stats = {
    "exercise_details": exercise_count,
    "h1": len(soup.find_all("h1")),
    "h2": len(soup.find_all("h2")),
    "h3": len(soup.find_all("h3")),
    "tables": len(soup.find_all("table")),
    "figures": figure_count,
    "toc_groups": len(groups),
    "toc_sections": sum(len(g["sections"]) for g in groups),
    "bytes": OUT.stat().st_size,
}
(WORK / "html_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print(stats)
