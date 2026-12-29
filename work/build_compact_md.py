from pathlib import Path
import re

ROOT = Path(r"D:\project\中国近代史复习")
SRC = ROOT / "compact_src"
WORK = ROOT / "work"

files = sorted(SRC.glob("*.md"))
parts = [path.read_text(encoding="utf-8").strip() for path in files]
body = "\n\n".join(parts) + "\n"

yaml_header = """---
title: "中国近代史纲要复习资料（精简版）"
subtitle: "38个复习考点与知识点一一对应"
date: "2026年12月"
lang: zh-CN
---

"""
(WORK / "compact_master_body.md").write_text(body, encoding="utf-8")
(WORK / "compact_master.md").write_text(yaml_header + body, encoding="utf-8")

image_re = re.compile(r"^!\[([^\]]+)\]\(figures/png/([^)]+)\.png\)$", re.M)


def latex_figure(match):
    caption = re.sub(r"^图\d+\s*", "", match.group(1))
    stem = match.group(2)
    return (
        "```{=latex}\n"
        "\\begin{figure}[H]\n"
        "\\centering\n"
        "\\resizebox{0.96\\linewidth}{!}{\\input{../figures/tikz/" + stem + ".tex}}\n"
        "\\caption{" + caption + "}\n"
        "\\end{figure}\n"
        "```"
    )


latex_body, figure_count = image_re.subn(latex_figure, body)
print("compact_latex_figures", figure_count)
(WORK / "compact_master_latex.md").write_text(yaml_header + latex_body, encoding="utf-8")


def slugify(text):
    text = text.strip().lower()
    text = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", text)
    return re.sub(r"\s+", "-", text)


h1 = [re.sub(r"^#\s+", "", line).strip() for line in body.splitlines() if re.match(r"^#\s+", line)]
toc_lines = ["## 目录", ""]
for title in h1:
    toc_lines.append(f"- [{title}](#{slugify(title)})")
toc_lines.append("")
front = [
    "# 中国近代史纲要复习资料（精简版）",
    "",
    "**38个复习考点与知识点一一对应**",
    "",
    "依据《中国近现代史纲要（2023年版）》和2026—2027学年复习范围编写。每个考点下设 Kxx-y 编号知识点，覆盖38个考点完整知识内容；配套完整版保留教材37道课后习题详解、大事年表和速查附录。",
    "",
    "编写日期：2026年12月",
    "",
    "",
]
final = "\n".join(front) + "\n".join(toc_lines) + "\n" + body
out = ROOT / "中国近代史纲要复习资料（精简版）.md"
out.write_text(final, encoding="utf-8")
print("files", len(files), "h1", len(h1), "chars", len(re.sub(r"\s+", "", body)), "bytes", out.stat().st_size)
