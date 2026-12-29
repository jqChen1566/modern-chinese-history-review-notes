# 中国近代史纲要复习资料

依据马克思主义理论研究和建设工程重点教材《中国近现代史纲要（2023年版）》编写，覆盖导言和十章，对照2026—2027学年复习范围38个考点组织内容，含教材“学习思考”10组37道课后习题的逐题解答。

## 文件说明

| 文件 | 用途 |
|---|---|
| `中国近代史纲要复习资料.md` | 完整 Markdown 稿，适合直接阅读、检索和二次编辑 |
| `中国近代史纲要复习资料.html` | 单文件离线网页，支持目录导航、全文检索、答案展开与折叠、打印样式 |
| `中国近代史纲要复习资料.docx` | Word 版，A4 页面，含封面、自动目录、页眉页脚、答案底纹框，共 102 页 |
| `中国近代史纲要复习资料.pdf` | LaTeX 排版导出的 PDF，共 94 页，含书签目录 |
| `latex/main.tex` | LaTeX 源文件，使用 XeLaTeX 编译 |
| `latex/main.pdf` | 与根目录 PDF 相同的 LaTeX 编译结果 |
| `src/` | 分章 Markdown 源稿，共 16 个文件 |
| `work/` | 构建脚本、HTML 样式与脚本、Word 参考样式、验证脚本和检查输出 |
| `检查记录.md` | 内容范围、格式核对和验证结果 |

## 使用建议

复习时先看“全书总览”的“2026—2027学年复习范围38个考点对照”表定位考点，再结合各章“本章导学”“时间线”“知识框架与核心考点”“易混辨析”掌握内容；最后用书末“附录五 课后习题详解”检查能否独立作答。书末五个附录适合考前集中复盘，其中附录五集中收录10组37道课后习题及参考答案。

HTML 文件双击即可在浏览器中打开，不依赖网络。搜索框支持检索考点、事件和人名；课后习题答案默认展开，可以使用顶部“折叠全部”“展开全部”统一控制，也可以逐题点击“参考答案与解析”展开或收起。打印网页时答案会自动全部展开。

## 编制依据

- 正文依据附件 Markdown 底稿（源文件为教材 2023 年版 PDF，428 页）。
- 对照附件《2026-2027第一学期〈中国近现代史纲要〉课程复习大纲》38个考点，新增复习范围对照表，并补充新民主主义社会性质、粤港澳大湾区建设、第三个历史决议等内容。
- 课后习题以教材各章“学习思考”栏目为准，共 10 组 37 题，题目保留教材原文。
- 答案按“答题思路、参考答案、教材依据、易错提醒”组织，历史表述以教材正文和党和国家重要文献为准。
- 不同学校、不同专业的考试范围和题型可能不同，使用时应以任课教师要求为准。

## 重新生成

在项目根目录依次执行：

```powershell
python work\build_md.py
python work\build_html.py
python work\make_reference.py
pandoc work\master.md -o work\draft_custom.docx --reference-doc=work\reference_custom.docx --toc --toc-depth=2
python work\postprocess_docx.py work\draft_custom.docx work\docx_pre_word.docx
python work\word_finalize.py work\docx_pre_word.docx "中国近代史纲要复习资料.docx" work\docx_preview.pdf
pandoc work\master.md -t latex -s --template=work\templates\book.latex -o latex\main.tex
```

然后在 `latex` 目录运行 `xelatex main.tex` 两次以上，并把 `latex\main.pdf` 复制为项目根目录的 `中国近代史纲要复习资料.pdf`。Word 目录更新和 PDF 导出使用本机安装的 Microsoft Word，运行 `word_finalize.py` 需要 `pywin32`。
