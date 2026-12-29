from pathlib import Path
import base64
import html
import json

import markdown
from bs4 import BeautifulSoup, Tag

ROOT = Path(r"D:\project\中国近代史复习")
WORK = ROOT / "work"
TEMPLATE = WORK / "templates" / "compact_template.html"
CSS = WORK / "html_assets" / "style.css"
COMPACT_CSS = WORK / "html_assets" / "style_compact.css"
JS = WORK / "html_assets" / "app.js"
BODY = WORK / "compact_master_body.md"
OUT = ROOT / "中国近代史纲要复习资料（精简版）.html"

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
rendered = (
    template.replace("{{CSS}}", CSS.read_text(encoding="utf-8"))
    .replace("{{COMPACT_CSS}}", COMPACT_CSS.read_text(encoding="utf-8"))
    .replace("{{TOC}}", toc_html)
    .replace("{{BODY}}", str(soup))
    .replace("{{JS}}", JS.read_text(encoding="utf-8"))
)
OUT.write_text(rendered, encoding="utf-8")
stats = {
    "h1": len(soup.find_all("h1")),
    "h2": len(soup.find_all("h2")),
    "h3": len(soup.find_all("h3")),
    "tables": len(soup.find_all("table")),
    "figures": figure_count,
    "toc_groups": len(groups),
    "toc_sections": sum(len(g["sections"]) for g in groups),
    "bytes": OUT.stat().st_size,
}
(WORK / "compact_html_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print(stats)
