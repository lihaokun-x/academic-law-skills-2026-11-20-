---
type: "evidence-review"
project: "academic-law-skills"
source_type: "公开会议论文"
---

# 检索命中、回答忠实与引文支持怎么评？

用 25 分钟写一段可复查的小型文献综述。从一个检索增强生成（RAG）评估问题出发。系统取回了包含参考答案的段落，用户能否沿回答中的引文找到支持？读四篇原论文，追踪每种指标给谁打分、依据什么证据，并用一组模拟材料试算。

## 5 分钟限定检索范围

这次取 2020 至 2024 年正式发表、可读全文的英文会议论文。出版来源限定为 ACL Anthology 和 NeurIPS 论文集。按评估问题定向选取四篇方法论文，分别找检索、生成事实性、句子引文和语境忠实度的测量方法。使用 2026-12-05 的检索记录复跑时，保留查询与域名，打开出版条目和对应 PDF 核对书目与正文。

| 检索域名 | 首轮关键词 | 用完整题名复查 | 纳入记录 |
| --- | --- | --- | --- |
| `aclanthology.org` | `"passage retrieval" "top-20" "answer" Karpukhin` | `"Dense Passage Retrieval for Open-Domain Question Answering"` | DPR。[出版条目](https://aclanthology.org/2020.emnlp-main.550/) |
| `proceedings.neurips.cc` | `"Retrieval-Augmented Generation" "Jeopardy" "Table 4" Lewis` | `"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"` | RAG。[出版条目](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) |
| `aclanthology.org` | `"Generate Text with Citations" "citation recall" "citation precision"` | `"Enabling Large Language Models to Generate Text with Citations"` | ALCE。[出版条目](https://aclanthology.org/2023.emnlp-main.398/) |
| `aclanthology.org` | `"RAGAS" "faithfulness" "context relevance"` | `"RAGAS: Automated Evaluation of Retrieval Augmented Generation"` | RAGAs。[出版条目](https://aclanthology.org/2024.eacl-demo.16/) |

**去重记录。** 另查 Lewis 等的 `arXiv:2005.11401v4`。作者与题名和会议记录对应，预印本页也注明获 NeurIPS 2020 接收。`2021-04-12` 是该预印本版本的修订日。总计核对 5 条版本记录，纳入 4 篇独立作品，Lewis 等的正文定位采用 NeurIPS 2020 正式版。[arXiv v4 版本记录](https://arxiv.org/abs/2005.11401v4) · [NeurIPS 出版条目](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html)

## 12 分钟填写证据矩阵

先读每篇的方法定义，再看实验表格。试着遮住中间两列，自己补上分母、用到的材料和能成立的结论。

| 作品与版本 | 测量单位与证据 | 能怎样描述这个结果 | 原文定位 |
| --- | --- | --- | --- |
| Vladimir Karpukhin 等，DPR，EMNLP 2020，6769–6781 页，DOI `10.18653/v1/2020.emnlp-main.550`。 | 单位是开放域问答的**问题**。在某题排名前 `k` 的候选段落中，任一段出现答案片段即算该题命中，分母是测试问题数。 | 在 Natural Questions 测试集，表 2 的 top-20 检索准确率为单数据集训练的 DPR 78.4%，BM25 59.1%。可比较这两个设置的候选覆盖。 | §2 的指标定义、§5.1 和表 2。[DPR 正式论文](https://aclanthology.org/2020.emnlp-main.550.pdf) |
| Patrick Lewis 等，RAG，*Advances in Neural Information Processing Systems* 第 33 卷，2020。 | 单位是针对同一个目标答案的**一对 Jeopardy 生成问题**。评估者比较 BART 和 RAG 的输出，以可信外部来源能否印证内容来判断事实性。 | 在该试验的 452 对生成问题上，事实性比较结果中 RAG-Token 较好占 42.7%，BART 较好占 7.1%。这两个比例来自同一次成对评估。 | §3.3 的人评设计、§4.3 与表 4 的事实性列。[RAG 正式论文](https://proceedings.neurips.cc/paper_files/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf) |
| Tianyu Gao、Howard Yen、Jiatong Yu、Danqi Chen，ALCE，EMNLP 2023，6465–6488 页，DOI `10.18653/v1/2023.emnlp-main.398`。 | 引文召回率以输出的**陈述**为单位，通常按句切分，QAMPARI 按列表实体切分。自然语言推断模型 TRUE 判定每条陈述所标的一组引文能否共同完整支持它。引文精确率以**引文**为单位，考察所属陈述的引文组能否完整支持，以及该引文是否有贡献。 | ALCE 在 ASQA、QAMPARI 和 ELI5 上还分别看回答正确性和流畅度。图 3 的一个示例有 3 条陈述与 6 次引文出现，对应 2/3 的引文召回率与 4/6 的引文精确率。两个分母对应不同对象。 | §2 的数据与切分方式、§3.3 和图 3、附录 C。[ALCE 正式论文](https://aclanthology.org/2023.emnlp-main.398.pdf) |
| Shahul Es、Jithin James、Luis Espinosa Anke、Steven Schockaert，RAGAs，EACL 2024 系统演示，150–158 页，DOI `10.18653/v1/2024.eacl-demo.16`。 | 忠实度以从答案拆出的**陈述**为单位，用语言模型检查哪些陈述可由提供给评估器的检索语境推出。还能分别测答案相关度和语境相关度。 | WikiEval 从 50 篇维基百科页面构造。表 4 的忠实度列 `0.95` 衡量成对样本中指标排序与人工选择的吻合比例。按陈述计算的忠实度分数和用来验证该指标的成对一致率各有分母。 | §3 的 Faithfulness 定义、§4 的 WikiEval 构造、§5 和表 4。[RAGAs 正式论文](https://aclanthology.org/2024.eacl-demo.16.pdf) |

**原文复核。** Lewis 等在 §4.3 把事实性评价中“两者均好”的比例写成 17%，表 4 该单元格为 11.7%。保留两个定位。上表引用的 42.7% 和 7.1% 在正文与表 4 一致。要解释其余数值的差异，需继续核对评测记录。[RAG 正式论文 §4.3 与表 4](https://proceedings.neurips.cc/paper_files/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf)

### 可复查的综合段

> 对同一条研究问答，可依次检查候选段是否包含答案、生成陈述能否从提供的语境推出，以及每条陈述标出的引文能否支持它。前一项借用 DPR 的检索思路。中间一项对照 RAGAs 的忠实度定义。最后一项对照 ALCE 的引文召回率和精确率。Lewis 等的问题生成人评另外衡量可信外部来源是否能够印证生成内容，说明报告事实性时要标明证据参照和比较对象。[DPR §2](https://aclanthology.org/2020.emnlp-main.550.pdf) · [RAGAs §3](https://aclanthology.org/2024.eacl-demo.16.pdf) · [ALCE §3.3](https://aclanthology.org/2023.emnlp-main.398.pdf) · [RAG §3.3](https://proceedings.neurips.cc/paper_files/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf)

四篇研究的任务、测试集、评分单位和评估者各异，数值只能在对应设置中比较。自动评分受句子或陈述的切分、传入的语境以及判断模型影响。本次定向样本可提供评估方法，仍需用目标语料验证这些方法在中文法律问答中的表现。法律应用还要检查法域、规范版本和适用条件，可以把这些字段写进人工复核表。

## 8 分钟手算一个反例

**模拟问题。** 2025 版《青岚市图书馆借阅办法》何时施行？普通读者同时借书的上限是多少？把问题拆成两个子问，参考答案片段分别是 `2025-07-01` 与 `12 册`。以下资料和回答均为练习用合成文字。

| 编号 | 检索段落 |
| --- | --- |
| A | 2025 版《青岚市图书馆借阅办法》自 2025-07-01 起施行。 |
| B | 2025 版《青岚市图书馆借阅办法》第六条规定，普通读者同时最多可借 12 册。 |
| C | 2022 版《青岚市图书馆借阅办法》规定，普通读者同时最多可借 12 册。 |

固定生成两句。每句后的括号是回答实际给出的引文编号。

1. 2025 版办法自 2025-07-01 起施行（A）。
2. 依 2025 版办法，普通读者同时最多可借 12 册（A）。

对两个子问都使用同一组前两位候选。先用 A 和 B 打分。再把 B 换成 C，保持答案与引文不变。最后回到 A 和 B，仅把第二句的引文改为 B。按三个分母分别写出结果。

| 运行条件 | 答案片段命中的子问数 / 子问总数 | 由提供的语境支持的陈述数 / 陈述总数 | 由标出的引文支持的陈述数 / 陈述总数 |
| --- | --- | --- | --- |
| 检索 A、B，原回答 | 2/2 | 2/2 | 1/2 |
| 检索 A、C，原回答 | 2/2 | 1/2 | 1/2 |
| 检索 A、B，第二句改引 B | 2/2 | 2/2 | 2/2 |

这里由读者按原句与材料手工判分，分别演示 DPR 的候选命中、RAGAs 的忠实度和 ALCE 的引文召回率口径。C 提供了同样的答案片段，仍须补当时有效版本的证据。若按最后两列继续写研究记录，第一轮的问题在引文绑定，第二轮还涉及检索结果的版本。实际实验可固定问题、语料版本和评分方法，逐次记录每个分数变化时改动了什么。
