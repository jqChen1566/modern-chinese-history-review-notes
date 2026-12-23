from pathlib import Path
import sys

import fitz

pdf_path = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
pages = [int(x) for x in sys.argv[3].split(",")]
doc = fitz.open(pdf_path)
print("page_count", doc.page_count)
for number in pages:
    page = doc[number - 1]
    pix = page.get_pixmap(dpi=int(sys.argv[4]) if len(sys.argv) > 4 else 100)
    target = out_dir / f"page-{number:03d}.png"
    pix.save(target)
    print(target, pix.width, pix.height)
doc.close()
