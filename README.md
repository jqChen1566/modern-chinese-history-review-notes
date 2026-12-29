# 中国近代史纲要复习资料

依据马克思主义理论研究和建设工程重点教材《中国近现代史纲要（2023年版）》编写，覆盖导言和十章，对照2026—2027学年复习范围38个考点组织内容，含教材“学习思考”10组37道课后习题的逐题解答。完整版配有24幅 TikZ 知识图；仓库同时提供**完整版**和**精简版**：完整版保留章节知识梳理、24幅图、五个附录和37道课后习题详解；精简版按38个考点编排，每个考点对应若干 K 编号知识点，覆盖全部考点内容。

## 文件说明

### 完整版

| 文件 | 用途 |
|---|---|
| `中国近代史纲要复习资料.md` | 完整 Markdown 稿，含24幅图链接，适合直接阅读、检索和二次编辑 |
| `中国近代史纲要复习资料.html` | 单文件离线网页（内嵌24幅图），支持目录导航、全文检索、答案展开与折叠、打印样式 |
| `中国近代史纲要复习资料.docx` | Word 版，A4 页面，含封面、自动目录、页眉页脚、24幅图、答案底纹框，共 110 页 |
| `中国近代史纲要复习资料.pdf` | LaTeX 排版，含24幅矢量 TikZ 图，共 102 页，含书签目录 |
| `latex/main.tex` | 完整版 LaTeX 源文件，使用 XeLaTeX 编译，图表使用原生 TikZ |
| `latex/main.pdf` | 与根目录完整版 PDF 相同的 LaTeX 编译结果 |
| `figures/tikz/` | 24幅 TikZ 图源码与统一样式 `style.tex` |
| `figures/png/` | 24幅图的300 dpi PNG导出，用于 Markdown、HTML 和 Word |
| `src/` | 完整版分章 Markdown 源稿，共 16 个文件 |
| `中国近代史复习.rar` | 完整版四种成品、LaTeX 源文件及编译 PDF 的压缩包 |

### 精简版

| 文件 | 用途 |
|---|---|
| `中国近代史纲要复习资料（精简版）.md` | 38个考点与164个 K 编号知识点一一对应，含24幅图链接、考点总表和课后习题索引 |
| `中国近代史纲要复习资料（精简版）.html` | 单文件离线网页，内嵌24幅图，支持目录导航和全文检索 |
| `中国近代史纲要复习资料（精简版）.docx` | Word 版，42页，含24幅图和目录 |
| `中国近代史纲要复习资料（精简版）.pdf` | LaTeX 排版，42页、48个书签，含24幅原生 TikZ 图 |
| `latex/compact.tex`、`latex/compact.pdf` | 精简版 LaTeX 源文件与编译结果 |
| `compact_src/` | 精简版 Markdown 源稿，共 7 个文件 |
| `中国近代史纲要复习资料（精简版）.rar` | 精简版四种成品、LaTeX 源文件、编译 PDF 及图源的压缩包 |

### 构建与检查

| 文件 | 用途 |
|---|---|
| `work/` | 构建脚本、HTML 样式与脚本、Word 参考样式、验证脚本和检查输出 |
| `检查记录.md` | 内容范围、格式核对和验证结果 |

## 使用建议

完整版适合系统复习：先看“全书总览”的“2026—2027学年复习范围38个考点对照”表定位考点，再结合各章导学、时间线、知识框架、24幅 TikZ 图和易混辨析掌握内容，最后用书末“附录五 课后习题详解”检查能否独立作答。TikZ 图把时间线、逻辑关系、因果结构和知识框架可视化，可先看图回忆，再回读正文。

精简版适合考前快速背诵：先看“38个考点与知识点对应总表”，按考点回忆 K 编号知识点；再读正文“对应知识点—速记—常见设问”，配合24幅 TikZ 图加深印象，确保每个考点都能完整复述。精简版不删减38个考点的知识内容，教材37道课后习题原文及详解仍保留在完整版附录五，精简版附录提供37道题与考点的索引。

HTML 文件双击即可在浏览器中打开，不依赖网络。搜索框支持检索考点、事件和人名；完整版课后习题答案默认展开，可以使用顶部“折叠全部”“展开全部”统一控制，也可以逐题点击“参考答案与解析”展开或收起。打印网页时答案会自动全部展开。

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
python work\build_tikz_figures.py
python work\make_reference.py
pandoc work\master.md -o work\draft_custom.docx --reference-doc=work\reference_custom.docx --toc --toc-depth=2
python work\postprocess_docx.py work\draft_custom.docx work\docx_pre_word.docx
python work\word_finalize.py work\docx_pre_word.docx "中国近代史纲要复习资料.docx" work\docx_preview.pdf
pandoc work\master_latex.md -t latex -s --template=work\templates\book.latex -o latex\main.tex

python work\build_compact_md.py
python work\build_compact_html.py
pandoc work\compact_master.md -o work\compact_draft.docx --reference-doc=work\reference_custom.docx --toc --toc-depth=1
python work\postprocess_docx.py work\compact_draft.docx work\compact_pre_word.docx compact
python work\word_finalize.py work\compact_pre_word.docx "中国近代史纲要复习资料（精简版）.docx" work\compact_docx_preview.pdf
pandoc work\compact_master_latex.md -t latex -s --template=work\templates\compact_book.latex -o latex\compact.tex
```

然后在 `latex` 目录分别运行 `xelatex main.tex` 和 `xelatex compact.tex` 两次以上，并把 `latex\main.pdf`、`latex\compact.pdf` 复制为项目根目录对应的 PDF 文件。Word 目录更新和 PDF 导出使用本机安装的 Microsoft Word，运行 `word_finalize.py` 需要 `pywin32`。
