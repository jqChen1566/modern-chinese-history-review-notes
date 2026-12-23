from pathlib import Path
import re

ROOT = Path(r"D:\project\中国近代史复习")
SRC = ROOT / "src"

issues = []
texts = {}
for path in sorted(SRC.glob("*.md")):
    text = path.read_text(encoding="utf-8")
    texts[path.name] = text
    for pat, label in [
        (r"不是[^。；\n]{0,25}而是", "不是…而是句式"),
        (r"并非[^。；\n]{0,25}而是", "并非…而是句式"),
        (r"粉粹|覆火|的的|了了|在在|是是|地地|得得|党党|会会", "重复或错别字"),
        (r"[\U0001F300-\U0001FAFF\u2705\u274C\u2B50]", "表情符号"),
    ]:
        for m in re.finditer(pat, text):
            snippet = text[max(0, m.start() - 12): m.end() + 12].replace("\n", " ")
            issues.append((path.name, label, snippet))

    for left, right, label in [("“", "”", "双引号"), ("（", "）", "圆括号"), ("《", "》", "书名号")]:
        if text.count(left) != text.count(right):
            issues.append((path.name, f"{label}不配对", f"{text.count(left)} vs {text.count(right)}"))

    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            header_cols = line.count("|") - 1
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                cols = lines[j].count("|") - 1
                if cols != header_cols:
                    issues.append((path.name, "表格列数不一致", f"line {j + 1}: {cols} != {header_cols}"))
                j += 1

full = "\n\n".join(texts.values())
for label in ["答题思路", "参考答案", "教材依据", "易错提醒"]:
    n = len(re.findall(rf"^> \*\*{label}\*\*$", full, re.M))
    if n != 37:
        issues.append(("ALL", f"{label}数量", n))

if issues:
    for item in issues:
        print("ISSUE", item)
else:
    print("NO_ISSUES")
print("files", len(texts), "chars", len(re.sub(r"\s+", "", full)))
