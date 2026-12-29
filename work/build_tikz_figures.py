from pathlib import Path
import subprocess

import fitz

ROOT = Path(r"D:\project\中国近代史复习")
TIKZ = ROOT / "figures" / "tikz"
PNG = ROOT / "figures" / "png"
BUILD = ROOT / "work" / "tikz_build"
PNG.mkdir(parents=True, exist_ok=True)
BUILD.mkdir(parents=True, exist_ok=True)

preamble = r"""\documentclass[border=7pt]{standalone}
\usepackage[UTF8,fontset=windows]{ctex}
\usepackage{amsmath}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,shapes.geometric,shapes.misc,fit,backgrounds,calc,decorations.pathreplacing,patterns,matrix}
\input{../../figures/tikz/style.tex}
\begin{document}
\input{../../figures/tikz/%s.tex}
\end{document}
"""

files = sorted(TIKZ.glob("fig*.tex"))
print("figures", len(files))
for path in files:
    name = path.stem
    wrapper = BUILD / f"{name}.tex"
    wrapper.write_text(preamble % name, encoding="utf-8")
    result = subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
        cwd=BUILD,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    log_path = BUILD / f"{name}.log"
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    if result.returncode != 0:
        print("FAIL", name)
        print("\n".join(log.splitlines()[-30:]))
        raise SystemExit(1)
    warnings = [line for line in log.splitlines() if "Overfull" in line or "Missing character" in line or "LaTeX Warning" in line]
    pdf_path = BUILD / f"{name}.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    pix = page.get_pixmap(dpi=300)
    target = PNG / f"{name}.png"
    pix.save(target)
    print("OK", name, f"{pix.width}x{pix.height}", f"{target.stat().st_size}", "warnings", len(warnings))
    if warnings:
        for line in warnings[:6]:
            print("  ", line)
    doc.close()
