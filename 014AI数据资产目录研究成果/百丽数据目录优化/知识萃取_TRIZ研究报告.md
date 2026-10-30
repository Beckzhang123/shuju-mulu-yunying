# 知识萃取 TRIZ 研究报告——外部权威资料全景与方法论解构

**课题**：知识萃取（Knowledge Elicitation / Knowledge Extraction）
**性质**：外部权威资料收集 × TRIZ 系统思维解构
**编制**：张北海（zhang.bh@belle.com.cn）｜ 2026-10-27 ｜ 存放：百丽数据目录优化目录
**资料基础**：三轮外部检索（理论经典/方法族谱/企业实践/ML 与 LLM 前沿），全部来源见文末清单

---

## 摘要

知识萃取的核心难题自 1966 年被命名以来从未改变：**"我们知道的，远多于我们能说出的"（Polanyi 悖论）**。五十年间该课题经历三波浪潮——专家系统时代的知识获取瓶颈（1970-90s）、知识管理时代的 SECI 螺旋与组织实践（1995-2010s）、AI 时代的再复兴（2015-至今）——每一波都换了工具，但都在解同一个物理矛盾。本报告以 TRIZ 系统思维解构该课题：给出概念地图（萃取/蒸馏/提取之辨）、六源流权威资料谱系、五族方法总表、中心矛盾的四分离解法，并落到百丽语境：**知识萃取是事理本体库（R9-G1，291 锚建模≈0）的上游工艺，AI-led 访谈（2025 已实证更省时更结构化）是补齐该瓶颈的当前最优解**。

## 概念界定：四个"知识 K"之辨

| 概念 | 知识源 | 方向 | 一句话 |
|---|---|---|---|
| **知识萃取 Knowledge Elicitation** | **人类专家** | 人→机器 | 从领域专家处提取、捕获并形式化其知识（专家系统时代经典领域，Hoffman 1995 被引 900+） |
| 知识提取 Knowledge Extraction | 文档/数据 | 文本→结构 | 从非结构化文本中抽取实体/关系/规则（NLP 任务，如 OntoKGen 管线） |
| 知识蒸馏 Knowledge Distillation | 教师模型 | 模型→模型 | Hinton/Vinyals/Dean 2015：大模型向小模型迁移软标签，**无人类参与**，目标是模型压缩 |
| 知识工程 Knowledge Engineering | 综合学科 | —— | Feigenbaum 开创：围绕知识获取-表示-运用的整个工程学科（萃取是其最难的瓶颈环节） |

**易混警示**：中文语境"知识萃取"常兼指 Elicitation（从人）与 Extraction（从文本）；本报告以 Elicitation 为主线、Extraction 为辅线。蒸馏与萃取**仅一字之差而方向相反**——蒸馏压缩模型已学会的，萃取捕获人类尚不能说出的。

## 权威资料谱系：六源流

### 源流一：理论基座（为什么难）

- **Polanyi 悖论**：Michael Polanyi《The Tacit Dimension》（1966）——隐性知识（tacit knowledge）"知而不能言"；该术语由 MIT 经济学家 David Autor 于 2014 年正式命名为"Polanyi's Paradox"用以解释为何某些人类任务抵抗自动化。2024-25 年业界重新辩论"AI 能否终于打破该悖论"（Exponential View）与"Polanyi 的复仇：AI 让人类专长更值钱"（Medium）。
- **SECI 模型**：Nonaka & Takeuchi《The Knowledge-Creating Company》（1995）——知识创造经由四模式螺旋：**社会化（隐性→隐性，共同经验）/外化（隐性→显性，隐喻类比文档化——知识萃取的主战场）/组合化（显性→显性，系统化）/内化（显性→隐性，实践）**。注意学术界的批判性分析（EJKM）：隐性↔显性的二分本身被质疑为过度简化。

### 源流二：知识工程史（上一波 AI 的教训）

- **Feigenbaum 与专家系统**（1970-80s，Stanford）：DENDRAL/MYCIN 一系基于"知识工程"——从专家提取规则并编码；直接撞上 Polanyi 之墙，形成**知识获取瓶颈（knowledge acquisition bottleneck）**：专家难以言说、专家时间昂贵、规则 brittle——专家系统商业化受挫的主因之一。
- 历史教训的当代回响：本体（ontology）当年正是为缓解该瓶颈而提出的路径之一（"Ontologies and the knowledge acquisition bottleneck"）。

### 源流三：方法族谱（怎么萃）

经典分类来自 **Cooke 1994《Varieties of Knowledge Elicitation Techniques》**（被引 1000+）与 **Hoffman 等《Eliciting Knowledge from Experts: A Methodological Analysis》1995** 及 IHMC《Protocols for Cognitive Task Analysis》实操手册（含表格与流程）：

| 族 | 代表方法 | 要点 |
|---|---|---|
| **访谈族** | 结构化访谈、关键决策法 CDM（Klein）、关键事件技术 CIT、Clean Language 提问 | 情境化还原（把专家带回真实决策现场深挖线索识别/假设形成），中文实践概括为"情境化＋提问技术"两关键 |
| **观察族** | 出声思考/协议分析（protocol analysis）、实地观察、认知走查 | 采集专家执行时的即时言语报告（Cooke 1999 引用传统） |
| **分析族** | 认知任务分析 CTA/ACTA、任务分解、概念图 concept mapping、卡片分类、Repertory Grid（凯利方格） | SAGE 2024 综述：CTA 是"在情境中严谨萃取复杂专家认知"的方法论核心 |
| **集体族** | After Action Review（AAR，美军 1970s 中期起源，随国家训练中心制度化，现行条令 TC 7-0.1）、复盘、Delphi、实践社区 CoP | 从集体经验中萃取（组织级） |
| **技术族（AI 时代）** | LLM 辅助访谈、AI 引导本体学习、知识图谱自动构建 | 详见源流六 |

### 源流四：组织级经典实践

- **美军 AAR**：1970s 中期美军为集体训练反馈而创设的结构化事后回顾（四问：预期发生什么/实际发生什么/为什么有差异/我们将如何改进），后经海湾战争传播，成为全球企业复盘的原型；**Before Action Review（BAR）**为其前馈变体。反例警示：HMS Glorious（1940 沉没）调查报告封存数十年——**知识捕获失败的组织学标本**。
- **Xerox Eureka**：施乐维修工程师的贴士库（源自 Julian Orr 的民族志研究），Wenger《Communities of Practice》（1998）理论化的实践社区三要素（领域/社区/实践）之工业原型——**自下而上的知识萃取生态**，与自上而下的访谈萃取形成互补。
- **华为训战**：面向过去的**经验萃取**＋面向未来的**项目复盘（AAR）**双轮，"训战结合"（以战领训）模式；中文圈方法论概括——四步经验萃取、MEB 三步法（自我挖掘+访谈技巧+萃取技巧）、三层知识萃取模型（场景-概念-实体的知识元模型）。

### 源流五：ML 时代之辨（Kerrigan 2021）

Kerrigan 等《A Survey of Domain Knowledge Elicitation in Applied Machine Learning》（MDPI 2021，被引 67）：**专家知识萃取可嵌入 ML 全流程**——从任务定义/特征工程/标签质量到模型评估，而不只是构建知识库的前置步骤；瑞典 2023 硕士论文等延续该方向。

### 源流六：LLM 前沿（2025）

- **AI-led 访谈实证**（Semantic Web Journal, 2025-05）：AI 主持的知识萃取访谈**比人类访谈更省时、更结构化**——人机验证仍不可少；这是"知识获取瓶颈"五十年来第一次出现实质缓解信号。
- **LLM 驱动本体学习**：LLMs4OL@ISWC 2025 第二届挑战赛（年度基准）；半自动领域本体构建的共识工作流为**迭代式人机回环（LLM 作助手、专家把关）**；**领域术语幻觉**是首要挑战（OntoKGen 管线、Manchester 本体增强 KG 补全等）。
- AAAI 秋季研讨会"LLM for Knowledge Graph and Ontology Engineering"为该方向学术阵地。

## TRIZ 深度解构

### 中心物理矛盾与四分离解法

**物理矛盾**：专家知识**既要保持隐性形态**（其价值恰在不可言传的直觉/模式识别）**又要转为显性形态**（不显性化则无法规模化复用）——Polanyi 悖论的 TRIZ 表述。

四分离原则在经典方法中的对应（无一冲突，全部已被实践独立发明——TRIZ 的收敛性佐证）：

| 分离原则 | 知识萃取中的体现 | 代表方法 |
|---|---|---|
| **空间分离** | 知识在"现场"萃取（跟岗观察/情境还原），在"后台"形式化 | 情境化访谈、实地观察（Orr 民族志） |
| **时间分离** | 在行动**当下**捕获（出声思考），而非事后追忆（记忆失真） | 协议分析；AAR 的"趁热"原则；BAR 前馈 |
| **条件分离** | 按风险/复杂度分流：高风险决策深挖（CDM 关键决策点），常规操作浅采 | ACTA 的任务分层；CIT 只采关键事件 |
| **系统/层级分离** | 隐性知识不必全部显性化——部分以"实践社区"形态在人际间流转（社会化模式绕过外化） | Wenger CoP、师徒制、华为训战的"战"本身 |

**技术矛盾矩阵视角**（改善"知识可复用性" vs 恶化"萃取成本/专家时间"）：历史解法收敛于两条路——①**中介物原则**（用工具替代专家时间：Eureka 数据库让贴士自流通；2025 年 LLM 访谈员替代人类访谈员）；②**自服务原则**（让知识在使用点自动沉淀：AAR 制度化、点击流/工作台任务日志的副产品式采集——与薄语义中枢报告的"终态回流接口④"同构）。

### 九屏幕：知识萃取的三波演化

| | 过去 | 现在 | 未来 |
|---|---|---|---|
| **超系统** | 冷战军事训练体系（AAR 摇篮）/制造业维修体系（Eureka） | 企业数字化转型/知识经济 | AI 原生组织（组织记忆系统） |
| **系统** | 专家系统知识工程（瓶颈受挫） | 知识管理（SECI/CoP/复盘制度化） | **人机协同萃取**（LLM 访谈员+专家把关） |
| **子系统** | 规则库/知识库 | 文档库/案例库/实践社区 | 事理本体/知识图谱/Skill/评测集 |

**演化规律判读**：萃取单元从"规则"（专家系统）到"案例/文档"（知识管理）再到"本体三元组/技能/评测集"（AI 时代）——**萃取产物越来越接近机器可执行形态**；萃取主体从"知识工程师"到"业务专家+引导者"再到"LLM 访谈员+专家把关者"——**专家时间占用单调下降**（这正是理想度提升的方向）。

### IFR（最终理想解）表述

理想的知识萃取 = **专家无感知、零额外时间投入**，知识在正常工作过程中被自动捕获、结构化、验证并进入可复用资产——工作本身即萃取（AAR 制度化与工作台终态回流是该方向的现有逼近；完全形态尚不存在，Polanyi 之墙仍部分矗立）。

## 与百丽研究线的连接（本课题的落点）

知识萃取在既有体系中的位置——**它是 G1 事理本体库瓶颈（R9：291 锚建模完成数≈0）的解法上游**：

| 萃取产物 | 百丽载体 | 萃取路径建议 |
|---|---|---|
| 29 句话（业务规则陈述） | 事理 L1 | LLM 辅助结构化访谈（AI-led 访谈 2025 已实证省时）×双域试点专家 |
| 领域本体三元组 | 事理 L2 / GraphRAG | 迭代人机回环本体学习（LLM 起草+专家把关+幻觉校验），衔接本体管道⑤阶段 |
| 判断案例与决策点 | 推理资产/评测集 | CDM 关键决策法深挖补货/选品等高价值决策；失败案例自动入评测集（人机协同档案：评测集从工作台失败案例自动积累） |
| 维修/导购/买手感性经验 | 知识库/Skill | Eureka 式实践社区（三群之"业务流群"）+ 时点触发登记 |
| 复盘教训 | AAR 制度化 | 华为式双轮（经验萃取+项目复盘）纳入 P2 双域试点流程 |

**核心建议**：百丽批次一试点（P1/P2）可直接引入"**LLM 访谈员萃取 29 句话**"工作流——每次专家访谈由 AI 主持（省时+结构化），产出经专家确认后进事理 L1 母本登记（接口③a），同步产出评测集素材——一举缓解 G1 瓶颈与评测集缺口两件事。

## 速查 Q&A

**Q1：知识萃取的定义与核心难题？**
从人类专家提取并形式化知识（Elicitation）；核心难题是 Polanyi 悖论（1966）："我们知道的远多于我们能说出的"——知识获取瓶颈曾击倒专家系统时代。

**Q2：与知识蒸馏的区别？**
蒸馏是模型→模型（Hinton 2015，软标签压缩，无人类）；萃取是人→机器。一字之差，方向相反。

**Q3：SECI 四模式？**
社会化（隐→隐）/外化（隐→显，萃取主战场）/组合化（显→显）/内化（显→隐）——Nonaka & Takeuchi 1995。

**Q4：五族方法各适合什么？**
访谈族（CDM/CIT 深挖关键决策）、观察族（出声思考采即时认知）、分析族（CTA/概念图系统化）、集体族（AAR/复盘/CoP 组织级）、技术族（LLM 访谈与本体学习）。

**Q5：2025 年最重要的进展？**
Semantic Web Journal 实证：AI 主持萃取访谈比人类访谈更省时更结构化；LLM 本体学习共识=迭代人机回环，首要挑战是领域术语幻觉。

**Q6：TRIZ 四分离如何对应？**
空间分离=现场萃取后台形式化；时间分离=当下捕获（出声思考/AAR 趁热）；条件分离=按风险分流深浅；系统分离=CoP 让部分隐性知识以社会化形态流转而不强行显性化。

**Q7：对百丽的直接动作？**
批次一引入"LLM 访谈员萃取 29 句话"工作流（AI 访谈+专家确认+母本登记+评测集副产品），一举缓解 G1 本体瓶颈与评测集缺口。

## 来源清单（外部权威资料）

**理论与历史**
- [A Critical Analysis of Nonaka's Model of Knowledge (EJKM)](https://academic-publishing.org/index.php/ejkm/article/view/901/864) ｜ [What is the SECI Model (Intellobics)](https://intellobics.com/knowledge-base/what-is-the-seci-model-socialization-externalization-combination-internalization) ｜ [BINUS: Nonaka-Takeuchi Model](https://sis.binus.ac.id/2018/02/05/introduction-to-the-nonaka-and-takeuchi-knowledge-management-model)
- [Polanyi's Paradox: Why We Know More Than We Can Tell (Bill Parker, 2025)](https://www.billparker.ai/2025/05/polanyis-paradox-why-we-know-more-than.html) ｜ [Why AI might finally break Polanyi's Paradox (Exponential View, 2024)](https://www.exponentialview.co/p/ai-polanyi-paradox) ｜ [Polanyi's Revenge (Medium)](https://medium.com/@bughinjacquesrenejean-polanyis-revenge-why-artificial-intelligence-makes-human-expertise-more-valuable-ebfec0c70c8f) ｜ [Autor 2014 命名考 (David Xu notes)](https://davidlxu.github.io/posts/2026/04/michael-polanyi-tacit-knowledge-ai) ｜ [Built In: tacit knowledge as AI limit](https://builtin.com/artificial-intelligence/ai-limits-tacit-knowledge)
- [Stanford: Edward A. Feigenbaum papers 1950-2007](https://exhibits.stanford.edu/cs/catalog.html?f%5Bcollection_titles_ssim%5D%5B%5D=Edward+A.+Feigenbaum+papers%2C+1950-2007+%28inclusive%29) ｜ [Ontologies and the knowledge acquisition bottleneck (ResearchGate)](https://www.researchgate.net/publication/228549124_Ontologies_and_the_knowledge_acquisition_bottleneck)

**方法族谱**
- [Cognitive Task Analysis: Eliciting Expert Cognition in Context (SAGE, 2024)](https://journals.sagepub.com/doi/10.1177/10944281241271216) ｜ [What is CTA (Global Cognition)](https://www.globalcognition.org/cognitive-task-analysis) ｜ [Cooke 1994: Varieties of Knowledge Elicitation Techniques (ScienceDirect)](https://www.sciencedirectirect.com/science/article/abs/pii/S1071581984710834) ｜ [IHMC: Protocols for Cognitive Task Analysis (Hoffman et al.)](https://www.ihmc.us/wp-content/uploads/2025/06/Protocols-for-Cognitive-Task-Analysis.pdf) ｜ [CMU: Expertise in CTA Interviews](https://oli.cmu.edu/repository/webcontent/326896fc0a0001dc7f7868cc3f488593/_u3/_m7/webcontent/Koh_.pdf) ｜ [CTA Using Clean Questions (NDM)](https://naturalisticdecisionmaking.org/wp-content/uploads/2024/02/Small1.pdf) ｜ [BPS: Methods—Accessing Expert Cognition](https://www.bps.org.uk/psychologist/methods-accessing-expert-cognition) ｜ [CTA-Based Training Meta-Analysis (USU)](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=1346&context=itls_facpub)

**组织实践**
- [Conversational Leadership: AAR 起源](https://conversational-leadership.net/after-action-reviews) ｜ [From Battlefield to Boardroom: AAR/BAR (2025)](https://www.tbgbp.com/p/from-battlefield-to-boardroom-the) ｜ [AAR 有效性元分析 (Safety Insights, 2024)](https://safetyinsights.org/2024/06/06/a-meta-analysis-of-the-effectiveness-of-the-after-action-review-or-debrief-and-factors-that-influence-its-effectiveness) ｜ [DTIC: Army Lessons Learned 分析 (1993)](https://dtic.minsky.ai/index/ADA288991) ｜ [HMS Glorious 争议史 (History Today)](https://www.historytoday.com/hms-glorious-history-controversy)
- [Communal Knowledge Sharing: The Eureka Story (Whalen & Bobrow)](https://www.scribd.com/document/258783850/Communal-Knowledge-Sharing-The-Eureka-Story-Whalen-and-Bobrow) ｜ [Reproducing Knowledge: Xerox and KM (ResearchGate)](https://www.researchgate.net/publication/304984024_Reproducing_Knowledge_Xerox_and_the_Story_of_Knowledge_Management) ｜ [Wenger-Trayner: CoPs and Learning Systems](https://wenger-trayner.com/cops-and-learning-systems)
- [华为训战（庞涛）笔记](https://www.processon.com/view/6747d0f4dfbe55125f6d17d6) ｜ [华为训战结合深层逻辑 (2025)](https://www.sinostrong.com/article/2911.html) ｜ [知乎：华为训战](https://zhuanlan.zhihu.com/p/342729347) ｜ [隐性/显性知识与萃取关系 (搜狐)](https://www.sohu.com/a/423579508_256428) ｜ [四步经验萃取 (搜狐)](https://www.sohu.com/a/351957752_120047358) ｜ [MEB 三步法 (搜狐)](https://www.sohu.com/a/284564736_256428) ｜ [企业内部知识萃取 (知乎)](https://zhuanlan.zhihu.com/p/626974929) ｜ [三层知识萃取模型 (腾讯云)](https://cloud.tencent.com/developer/article/2740481) ｜ [隐性知识挖掘 30 策略](https://www.zhishi-shu.com/detail/1930191110422716416)

**ML 与 LLM 前沿**
- [Kerrigan et al. 2021: Domain Knowledge Elicitation in Applied ML (MDPI)](https://www.mdpi.com/2414-4088/5/12/73) ｜ [Hoffman et al. 1995: Eliciting Knowledge from Experts (ScienceDirect)](https://www.sciencedirect.com/science/article/abs/pii/S0749597885710394) ｜ [Svensson 2023: Expert Knowledge Elicitation for ML (DiVA)](https://www.diva-portal.org/smash/get/diva2:1787608/FULLTEXT01.pdf) ｜ [Hinton 蒸馏论文解读](https://hackmd.io/@johnnyasd12/ryhhmfvim)
- [Investigating Knowledge Elicitation Automation with LLMs (Semantic Web Journal, 2025)](https://www.semantic-web-journal.net/content/investigating-knowledge-elicitation-automation-large-language-models) ｜ [Semi-Automatic Domain Ontology Construction (Scitepress, 2025)](https://www.scitepress.org/PublishedPapers/2025/137180) ｜ [Ontology-Enhanced KG Completion using LLMs (Manchester)](https://research.manchester.ac.uk/en/publications/ontology-enhanced-knowledge-graph-completion-using-large-language) ｜ [KG and LLM Co-learning (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12998269) ｜ [LLM 支持本体学习实验 (BIM-Connected, 2025)](https://www.bim-connected.com/en/large-language-models-llms-to-support-ontology-learning) ｜ [AAAI Fall Symp: LLMs for KG & Ontology Engineering](https://kastle-lab.github.io/llms-and-kg-engineering/program.html)
