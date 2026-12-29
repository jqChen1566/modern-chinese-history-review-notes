from pathlib import Path
import re

ROOT = Path(r"D:\project\中国近代史复习")
SRC = ROOT / "src"
WORK = ROOT / "work"

files = sorted(SRC.glob("*.md"))
parts = [path.read_text(encoding="utf-8").strip() for path in files]
body = "\n\n".join(parts) + "\n"

yaml_header = """---
title: "中国近现代史纲要复习资料"
subtitle: "依据《中国近现代史纲要（2023年版）》教材编写"
date: "2026年12月"
lang: zh-CN
---

"""
(WORK / "master_body.md").write_text(body, encoding="utf-8")
(WORK / "master.md").write_text(yaml_header + body, encoding="utf-8")

image_re = re.compile(r"^!\[([^\]]+)\]\(figures/png/([^)]+)\.png\)$", re.M)


def latex_figure(match):
    caption = re.sub(r"^图\d+\s*", "", match.group(1))
    stem = match.group(2)
    block = (
        "```{=latex}\n"
        "\\begin{figure}[H]\n"
        "\\centering\n"
        "\\resizebox{0.96\\linewidth}{!}{\\input{../figures/tikz/" + stem + ".tex}}\n"
        "\\caption{" + caption + "}\n"
        "\\end{figure}\n"
        "```"
    )
    return block


latex_body, figure_count = image_re.subn(latex_figure, body)
print("latex_figures", figure_count)
(WORK / "master_latex.md").write_text(yaml_header + latex_body, encoding="utf-8")


def slugify(text):
    text = text.strip().lower()
    text = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


h1 = [re.sub(r"^#\s+", "", line).strip() for line in body.splitlines() if re.match(r"^#\s+", line)]
toc_lines = ["## 目录", ""]
for title in h1:
    toc_lines.append(f"- [{title}](#{slugify(title)})")
toc_lines.append("")

front = [
    "# 中国近现代史纲要复习资料",
    "",
    "**依据《中国近现代史纲要（2023年版）》教材编写**",
    "",
    "适用对象：高校“中国近现代史纲要”课程复习、期末考试；兼顾考研政治基础。教材课后习题10组37题，逐题给出参考答案。",
    "",
    "编写日期：2026年12月",
    "",
    "",
]
final = "\n".join(front) + "\n".join(toc_lines) + "\n" + body
(ROOT / "中国近代史纲要复习资料.md").write_text(final, encoding="utf-8")

chars = len(re.sub(r"\s+", "", body))
print(f"files={len(files)} h1={len(h1)} body_chars={chars} total_lines={final.count(chr(10)) + 1}")
for title in h1:
    print(title)
