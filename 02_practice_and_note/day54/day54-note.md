# D054 · 文档加载与文本切分

## 三个加载器一句话
- PDF（pypdf）：PdfReader(path).pages 逐页遍历，page.extract_text() 抽该页文字，一页一个 Document，metadata 带 page（从 1 起）
- Word（python-docx）：Document(path).paragraphs 逐段取 p.text，整篇拼成一个 Document（或按段切）
- Markdown / txt：没有专门库，Path(path).read_text(encoding='utf-8') 整篇读成一个 Document，metadata 记 source
- Document 的两个字段：page_content（正文，喂给 splitter 的就是它）+ metadata（source / page，检索时回指原文）

## 切分参数（我用的值 + 为什么）
| 参数 | 我的值 | 理由 |
|---|---|---|
| chunk_size | 150（手写演示与 md）/ 300（chunk_stats.py 默认） | 规则文档一条款约 50–150 字，150 大致「一块一条款」；PDF 按页抽出字数多、断行密，300 少出碎块 |
| chunk_overlap | 0（chunk_stats.py 默认）；p1 试过 20 字（≈13%） | 20 字 ≈ 150 的 13%，落在 10%–20%，相邻块共享一句语境又不重复太多 |
| separators | ['\n\n', '\n', '。', '；', '，', ''] 逐级递归；LangChain 版同 separators + keep_separator=True | 先段落、再句号分号逗号，最后才硬切，尽量切在语义边界 |

## 3 份文档的切分统计（填你 stats.txt 的数）
| 文档 | 字数 | 块数 | min | max | mean |
|---|---|---|---|---|---|
| 青柠书店_会员权益与积分规则.pdf | 1142 | 4 | 251 | 300 | 285.5 |
| 青柠书店_退换货与售后政策.pdf | 1159 | 6 | 16 | 300 | 193.2 |
| 青柠书店_配送与物流说明.pdf | 1172 | 5 | 152 | 300 | 234.4 |

> 合计 3 文件 / 15 块 / 平均 231.5 / 中位数 291 / 超长块 0；直方图 2+1+12=15。
> （分文件数字按 chunks.csv 汇总，可用 `python -c` 按 source 归组复核；md 150 版对照：三份各 3 块，[140,124,103] / [131,148,53] / [118,118,107]。）

## 我抽看的 2 个块（是不是「一块讲一件事」）
- 块 1：会员权益与积分规则.pdf p1 第 1 块（300 字）——标题 +「一、会员等级与升级条件」普通/银卡/金卡三档，一块讲一件事 ✅
- 块 2：会员权益与积分规则.pdf p2 第 1 块（300 字）——从「使用限制」讲到「生日权益」「金卡专属权益」「五、等级核算」，跨了 4 个条款 ❌；PDF 按页抽、页内再按 300 硬切，切点落在字数上而不是条款间

## 四个坑
- 扫描版 PDF：没有文字层，extract_text() 回空串、块数 0；先在预览里看能否选中文字，不行就上 OCR
- PDF 断行：extract_text() 保留版面换行，块里出现「9⏎折」「满  2000  元」这种半句与双空格；切前 re.sub(r'\s+', ' ', text) 合并空白
- 字符 vs token：len() 是字符数，中文约 1 字 ≈ 0.6–1 token，300 字约 450 token；要精确就换模型 tokenizer 当 length_function
- overlap 过大：超过 chunk_size 50% 会相邻块大量重复、召回两条一样；10%–20%（150 → 15–30 字）够用
