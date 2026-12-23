from pathlib import Path
import sys

import win32com.client

src = Path(sys.argv[1]).resolve()
out_docx = Path(sys.argv[2]).resolve()
out_pdf = Path(sys.argv[3]).resolve()

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(str(src), ReadOnly=False, AddToRecentFiles=False)
    doc.Fields.Update()
    for section in doc.Sections:
        for part in list(section.Headers) + list(section.Footers):
            part.Range.Fields.Update()
    for toc in doc.TablesOfContents:
        toc.Update()

    matched = []
    for index in range(1, doc.Styles.Count + 1):
        style = doc.Styles(index)
        name = str(style.NameLocal)
        if name.startswith("toc 1") or name.startswith("TOC 1") or name == "目录 1":
            style.Font.Size = 10.5
            style.Font.Bold = True
            style.Font.Name = "Times New Roman"
            style.Font.NameFarEast = "宋体"
            style.ParagraphFormat.SpaceBefore = 4
            style.ParagraphFormat.SpaceAfter = 0
            style.ParagraphFormat.LineSpacingRule = 4
            style.ParagraphFormat.LineSpacing = 15
            matched.append(name)
        elif name.startswith("toc 2") or name.startswith("TOC 2") or name == "目录 2":
            style.Font.Size = 9.5
            style.Font.Bold = False
            style.Font.Name = "Times New Roman"
            style.Font.NameFarEast = "宋体"
            style.ParagraphFormat.SpaceBefore = 0
            style.ParagraphFormat.SpaceAfter = 0
            style.ParagraphFormat.LineSpacingRule = 4
            style.ParagraphFormat.LineSpacing = 13
            matched.append(name)
    print("toc_styles", matched)

    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Repaginate()
    if doc.TablesOfContents.Count > 0:
        first = doc.TablesOfContents(1).Range.Paragraphs(1).Range.Text.strip()
        print("toc_first", repr(first))
    doc.SaveAs2(str(out_docx), FileFormat=16)
    doc.ExportAsFixedFormat(str(out_pdf), 17)
    print("pages", doc.ComputeStatistics(2))
    doc.Close(False)
finally:
    word.Quit()
