# research_R2：业界"任务（Task）作为AI/Agent时代编目与管理单元"论证素材

> 研究Agent-R2 · 2026-10-18 · 服务于百丽AI数据资产目录L3（AI任务锚点）深度论证
> 检索工具：WebSearch / WebFetch / webReader，中英文多轮。所有引文均注明来源URL；厂商营销与学术论述已分别标注。

---

## 0. 检索概览与总裁定

| 提取问题 | 总裁定 |
|---|---|
| 1. 业界是否已有"以任务为中心编目AI资产"的实践/提法？ | **部分有，但停在"用例（Use Case）"层，未上升到"任务（Task）"层**。Collibra已把"AI Use Case"作为一等受治理资产（强佐证）；Atlan/DataHub/Aloudata/AWS均以"Agent/工具/语义"为编目对象，**无一以"任务"为编目记录类型**（AWS Agent Registry明确只有Agent/Skill/MCP/Custom四类记录）→ 百丽L3"任务锚点"处于业界空白带，有先行空间 |
| 2. AI规划领域对"任务"的经典定义 | **强佐证**。HTN规划：任务网络=任务+约束集合；任务分primitive/compound/goal三类（对应初始/中间/目标状态）；解=通过分解compound任务得到的可执行primitive序列。与百丽"伞形下探"结构同构 |
| 3. JTBD/行动理论的任务观 | **强佐证**。Christensen：用户"雇佣（hire）"产品去完成生活中出现的"任务（job）"；且"Jobs are stable over time – even as solutions change"（任务稳定、方案更替）——可直接平移为"业务雇佣AI完成任务，Agent可换、任务长存" |
| 4. 哲学视角支持"任务比Agent稳定" | **可组装但无现成单句**。可用：JTBD稳定性论断＋Forrester"business meaning stable as platforms change"＋Collibra"一个Agent资产会表现得像好几个"（Agent身份不稳定）＋SaaStr"Agent大流失（churn）将来临"＋Dennett意向立场（"Agent"是预测策略而非稳定本体范畴）。**[未找到] "agents are ephemeral, tasks are durable" 这一精确表述** |
| 5. "task-as-a-first-class-citizen"（任务一等公民）论述 | **[未找到] 目录/治理语境下的精确短语**。最近似证据链：①CrewAI框架把Task列为五大原语之一（agents/tools/**tasks**/processes/crews）；②OpenAI Agents API以task为提交单元；③Basedash称现代目录"treat AI assets as first-class citizens"（说的是AI资产，不是任务）；④Futurice成熟度模型L3把"共享流程与任务分类学（task taxonomy）"列为企业Agentic成熟度门槛 |

---

## 方向一：AI数据目录业界——AI消费单元如何被论述

### 1.1 Atlan："目录为Agent而建，不只为人"（厂商论述，但其对照文本有分析价值）

来源：[Data Catalog for AI: Built for Agents, Not Just People](https://atlan.com/know/data-catalog-for-ai)（Atlan, 2026-03）；[Atlan Context Lakehouse](https://atlan.com/context-lakehouse)；创始人Prukalka在Re:Govern 2025提出"built for agents, not humans / Context is king for AI"（[LinkedIn](https://www.linkedin.com/posts/prukalpa_regovern-2025-the-largest-data-ai-governance-activity-7384735569232404480-I7b-)）

关键发现：
- Atlan把"AI时代的目录"定义为：受治理的元数据层，使数据"discoverable, understandable, and trustworthy enough for an AI agent to act on, not just for a person to read"（可被发现、可被理解、可被信任到**Agent可据此行动**，而非仅够人阅读）。
- 消费方式从"浏览"变为"调用"："Metadata that serves agents, not just people"；元数据"Built for machine consumption first"，通过"a governed, typed interface at the moment it reasons, not a page a person browses later"（在Agent推理的当下经治理的类型化接口送达，而不是人事后浏览的页面）。
- **关键缺口（对百丽L3极重要）**：经核对该文全文，Atlan把AI消费单元定位在"单次提问/查询/工具调用"（"moment of reasoning"、以"每周实际会问的十个问题"为就绪度量），**通篇不使用"task"或"use case"词**——即业界头部厂商的"AI消费单元"仍停留在问答/调用粒度，未抽象到任务粒度。

可直接引用金句（英文原文+中译）：
> "Metadata that serves agents, not just people." —— 元数据服务Agent，而不仅服务人。
> "Agents also call typed functions, not pages, which is why delivery mechanisms like MCP exist." —— Agent调用的是类型化函数而非页面，这正是MCP这类交付机制存在的原因。
> "A confident wrong answer is worse than no answer." —— 一个自信的错误答案比没有答案更糟。
> "Coverage was always a proxy. Answers are the actual thing being measured." —— 覆盖率从来只是代理指标，答案才是真正被度量的东西。

### 1.2 Aloudata（大应科技）："Agent不会阅读目录"（中文厂商论述，国内语义派代表）

来源：[主动元数据平台 vs 被动数据目录：谁更适合Agent时代的数据](https://aloudata.com/resources/compare/metadata-governance/active-metadata-platform-vs-passive-data-catalog)（2026-06）；[Aloudata Agent产品页](https://aloudata.com/products/agent)；[指标语义层×AI Agent升级预览](https://aloudata.com/videos/aloudata-agent-upgrade-metrics-semantic-layer-ai-agent)

关键发现：
- 核心论点：传统"目录思维"（文档式元数据）不适合Agent时代，Agent消费的是**结构化关系网络**（元数据图谱），其推理底座是血缘+语义+质量状态。
- 任务在Aloudata体系中的位置：**任务（调度任务）是被采集的元数据对象**（"持续采集任务、SQL、表结构、权限、质量和访问行为变化"）与Agent推理的输入（回答指标为何变化需要"来源系统、上游任务、指标关系、数据质量状态、业务对象依赖"）——即任务是其血缘图谱的节点，但**未被提升为编目/治理的锚点单元**。
- 语义层路线：Aloudata Agent基于"NL2MQL2SQL"路径（自然语言→指标查询语言→SQL），依托指标语义层保证可信（[Aloudata Agent升级博客](https://aloudata.com/blogs/aloudata-agent-upgrade-ai-analysis-partner)、[知乎：如何构建可信智能Data Agent](https://zhuanlan.zhihu.com/p/1971984294667875904)）。

可直接引用金句（中文原文）：
> "Agent 并不会像人一样阅读目录页面，它需要的是结构化关系网络。"
> "如果企业仍然停留在目录思维，AI 最终只能看到表和字段，而无法理解业务世界。"
> "Agent 消费的是元数据图谱，而不是元数据文档。"
> "主动元数据平台正在从治理工具升级为 Agent 基础设施。"
> "对于 Agent 来说，使用过期元数据和使用错误知识几乎没有区别。"
> "这种理解能力的来源，不是大模型，而是元数据。"

### 1.3 Collibra：**"AI Use Case"已是一等受治理资产**（本方向最强佐证）

来源：[Collibra AI Governance官方文档](https://productresources.collibra.com/docs/collibra/latest/Content/AIGovernance/co_about-ai-governance.htm)；[AI model catalog vs. AI model inventory—and where agents fit](https://www.collibra.com/blog/ai-model-catalog-vs-ai-model-inventory-what-s-the-difference-and-where-agents-fit)（2026-06）；[AI Command Center](https://www.collibra.com/products/ai-command-center)；[Govern every AI agent across its full lifecycle](https://www.collibra.com/blog/govern-every-ai-agent-across-its-full-lifecycle)（2026-06，提出"AI agents as first-class governed assets"）

关键发现：
- Collibra AI Governance管理的三类一等实体：**AI Use Case（业务资产域）、AI Model、AI Agent（技术资产域）**。工作流"从AI用例发起"：业务管家注册用例 → 用例资产创建 → 评估（业务背景/数据与模型/法律与伦理/风险与保障四模板）→ AI模型与Agent**自动挂接到用例**。
- 结构性表述："The AI agents and AI models at the center of the AI use case"（AI Agent与AI模型处于AI用例的中心）——**用例是中心节点，Agent/模型是挂在它上面的实现**。这正是百丽L3"任务锚点、资产下挂"结构的业界镜像。
- 目录vs清单的方法论区分："a catalog is built for findability, an inventory is built for accountability"（目录为可找性而建，清单为可问责而建）；"a unified registry where every model, use case and agent is captured once"（每个模型、用例与Agent只登记一次的统一注册表）。
- Agent身份不稳定的自供表述："Agents also call tools and spawn other agents, so an asset listed once can behave like several."（Agent会调用工具、会派生其他Agent，因此登记一次的资产可能表现得像好几个）——**厂商自己承认以Agent为编目单元会遭遇身份漂移**。
- Agent进入清单侧的理由："agents are 'the highest-priority record, because they take actions rather than predictions'"（Agent是最高优先级记录，因为它们执行动作而非仅做预测）。

可直接引用金句（英文原文+中译）：
> "allows you to create a centralized repository for AI agents, AI models, and AI use cases" —— 允许你为AI Agent、AI模型与AI用例创建集中式仓库。
> "The process starts with an AI use case." —— 流程从AI用例开始。
> "The asset pages are intended to be a single source of truth." —— 资产页面旨在成为唯一事实源。
> "a catalog is built for findability, an inventory is built for accountability" —— 目录为可发现而建，清单为可问责而建。
> "Agents belong in both."（目录与清单都需要Agent）／"One record, two views."（一份记录，两种视图）。
> "Agents also call tools and spawn other agents, so an asset listed once can behave like several." —— Agent会调用工具并派生其他Agent，登记一次的资产可能表现得像好几个。

### 1.4 DataHub / Databricks / 三大云：AI资产与数据资产同目录治理

来源：[What Is an AI Data Catalog | DataHub](https://datahub.com/blog/ai-assisted-data-catalogs-an-llm-powered-by-knowledge-graphs-for-metadata-discovery)；[Context Platform vs. Data Catalog](https://datahub.com/blog/context-platform-vs-data-catalog)（2026-04）；[Databricks Unity Catalog](https://www.databricks.com/product/unity-catalog)；[Best Data Catalog Tools Compared 2026 | Basedash](https://www.basedash.com/blog/best-data-catalog-tools-compared-2026)；[Monte Carlo: Top Data Catalog Tools](https://montecarlo.ai/blog-data-catalog-tools)

关键发现：
- DataHub把AI资产（ML模型、特征、向量库、notebook、LLM pipeline）与传统数据资产同图谱编目，单一血缘图贯通"原始数据→AI产出"；并把自身从"数据目录"重新定位为"上下文平台（Context Platform）"。
- Databricks Unity Catalog："One catalog for all data and AI assets (models, agents, MCPs) across any cloud"——编目对象仍是**资产（模型/Agent/MCP）**，不是任务。
- Basedash行业综述："modern catalogs treat AI assets as first-class citizens"（现代目录把AI资产当一等公民）——注意：业界"一等公民"给到的是**AI资产**，任务尚未获此地位（百丽L3的论证空间）。
- 治理逻辑："Because AI assets are governed alongside data, model and agent access is subject to the same policies and audit history as underlying tables."（AI资产与数据同治，模型与Agent的访问同表一样受策略与审计约束）。

### 1.5 AWS / Microsoft / Google：Agent Registry成为治理原语（但均无"任务"记录类型）

来源：[Manage agents, tools and skills at scale with AWS Agent Registry](https://aws.amazon.com/blogs/machine-learning/manage-agents-tools-and-skills-at-scale-with-aws-agent-registry)（GA公告）；[Microsoft 365 Agent Registry](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-registry?view=o365-worldwide)；[Google Cloud Agent Registry](https://docs.cloud.google.com/agent-registry/register-endpoints)；[IAB Tech Lab Agent Registry](https://iabtechlab.com/introducing-the-iab-tech-lab-agent-registry)；AWS CEO Matt Garman "Registry paradigm"（[LinkedIn](https://www.linkedin.com/posts/mattgarman_were-seeing-the-same-pattern-across-customers-activity-7448061415103377408-feBI)）；Christian Posta设计辨析（[LinkedIn](https://www.linkedin.com/posts/ceposta_is-an-mcpagent-registry-just-the-re-invention-activity-7401414424177340416-NN_2)）

关键发现（AWS Agent Registry，经原文核对）：
- 四类记录：**MCP（服务器及其tools/resources/prompts）、Agent（A2A Agent Card）、Skill（技能定义）、Custom（自定义JSON）**——**没有Task记录类型**；任务仅出现在消费侧语境（资源服务于"multi-agent collaboration and complex task and workflow completion"）。
- 问题定义（与百丽目录痛点同构）："Teams build in isolation, with no shared record of what exists, who owns it, or whether it's been reviewed."（团队孤立建设，没有共享记录说明什么存在、谁拥有、是否评审过）；"The problem has moved from building agents and tools to discovering and governing them."（问题已从建设Agent/工具转移到发现与治理它们）。
- 治理机制：生命周期状态（draft → pending approval → approved/rejected/deprecated）+ CloudTrail全量审计轨迹；客户证言（PepsiCo/Syngenta/Southwest）集中于"publish once, discover and reuse"。
- 判定：三大云的Agent Registry证明"**注册表范式**"成立（编目AI能力是刚需），但其编目单元=能力（Agent/工具/技能），**能力与业务任务之间缺一层映射**——正是百丽L3的切入点。

### 1.6 分析师侧：Forrester与（间接的）Gartner

来源：[Build Meaning Before Machines: Why Semantics, Ontologies, and Knowledge Graphs Matter for Agentic AI](https://www.forrester.com/blogs/build-meaning-before-machines-why-semantics-ontologies-and-knowledge-graphs-matter-for-agentic-ai)（Forrester，Boris Evelson等四位VP/首席分析师，2026-06）

Forrester关键论断（英文原文+中译）：
> "Data without meaning is unusable for autonomous systems." —— 没有含义的数据对自主系统不可用。
> "Agents don't just retrieve data — they interpret, decide, and act." —— Agent不只是检索数据——它们解释、决策并行动。
> "Without explicit context, they guess." —— 没有显式上下文，它们就只能瞎猜。
> 语义平台使"business meaning stable as platforms change"（业务含义在平台更替中保持稳定）——**稳定性论证的分析师版本**。
> 知识图谱是"a form of digital twin that enables agentic AI to reason and act across the enterprise"（一种数字孪生形式，使Agentic AI能跨企业推理与行动）——**数字孪生哲学视角的出处**。
> 缺上下文的失败样态："they get joins wrong, misinterpret metrics, and act on flawed assumptions"（连接搞错、指标误读、基于错误假设行动）。
> 注：该文未把任务/用例作为工作单元讨论（与Atlan同样的空白）。

Gartner：**[未找到]** 针对Gartner.com的直接出版物（如"AI use case tracker"）未在检索中出现；间接佐证为政府与治理厂商侧——美国DOJ等机构的公开AI Inventory（[justice.gov AI Use Case Inventory](https://www.justice.gov/si/ai-inventory)）；Credo AI："Every AI use case is triaged by risk level"（每个AI用例按风险分级分诊，[credo.ai](https://www.credo.ai/lp/ai-governance-platform-services-test)）；Adaptive Security："You cannot govern what you cannot see. Map every AI system operating across the organization."（看不见就治不了，把组织内每个AI系统画出来，[adaptivesecurity.com](https://www.adaptivesecurity.com/blog/ai-governance-best-practices-a-complete-guide-for-enterprise-leaders)）。**"AI用例清单（AI Use-Case Inventory）"在英文治理圈已是通用名词，主要指合规清点，尚非业务任务语义层。**

---

## 方向二：Agentic AI任务建模——任务作为一等公民的证据链

### 2.1 学术综述：领域正名"从问答到任务完成"

来源：Guo, Hao et al., [From Question Answering to Task Completion: A Survey on Agent System and Harness Design](https://arxiv.org/abs/2606.20683)（arXiv:2606.20683，13次引用；配套仓库 [Awesome-Agent-Engineering](https://github.com/ggjy/Awesome-Agent-Engineering)）

关键论断（摘要原文+中译）：
> 领域演进是"from passive question answering to active task completion"（从被动问答到主动任务完成）；Agent"perceive environments, invoke tools, maintain state, and act over extended horizons"（感知环境、调用工具、维持状态、在长周期上行动）。
> 质量"emerges from the interaction between model capability, runtime infrastructure, **task structure**, and evaluation design"（涌现自模型能力、运行时基础设施、**任务结构**与评估设计的交互）——**任务结构是Agent系统质量的四大构成要素之一**。
> 综述方法："map[s] task properties and domain pressures to harness configurations"（把任务属性与领域压力映射到 Harness 配置）——**按任务属性分类系统**（task taxonomy as harness configuration）。
> 用途：本文可作为"任务是Agentic AI的分析单元"的学术锚点引用。

### 2.2 框架层：CrewAI等把Task列为原语

来源：[CrewAI架构解析（Mastra）](https://mastra.ai/articles/crewai)："everything in CrewAI is built from five primitives: **agents, tools, tasks**, processes, and crews"；[CrewAI独特特性技术评审（vadim.blog）](https://vadim.blog/crewai-unique-features)："two orchestration layers as first-class concepts: Crews…You define agents and **tasks**"；[CrewAI GitHub](https://github.com/crewaiinc/crewai)

判定：在主流多Agent框架中，**Task是与Agent并列的一等编排原语**（定义description/expected_output/agent/context）。这是"任务一等公民"在工程界的最接近落地。**但[未找到]** 任何厂商在"数据/资产目录"语境下使用"task as a first-class citizen"精确短语。

### 2.3 API层：OpenAI以task为提交单元

来源：[Introducing the Agents API](https://openai.com/index/introducing-the-agents-api)（2026-09）："An application sends **tasks** to the Agents API and receives events and output"（应用向Agents API发送任务并接收事件与输出）；[Sandbox Agents指南](https://developers.openai.com/api/docs/guides/agents/sandboxes)："the task needs a directory of documents, not a single prompt"（任务需要的是文档目录而非单条提示）；[从Claude Agent SDK迁移](https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme)："If one Claude agent handled **a single task end to end**, that often maps to one OpenAI Agent."（若一个Claude Agent端到端处理单一任务，通常映射为一个OpenAI Agent）——**任务/Agent的换算以任务为基准**。

### 2.4 企业成熟度与运营层：任务分类学是门槛

- Futurice [The Agentic Enterprise成熟度自评](https://explore.futurice.com)：Level 3 "Formalizing"的定义是"**A shared process and task taxonomy exists**, mapped to value streams and workflow stages…used in planning and resourcing"（存在共享的流程与任务分类学，映射到价值流与工作流阶段，并用于规划与资源分配）——**把任务分类学列为企业Agentic成熟度的第三级门槛**。
- Salesforce [Applied AI: Building Agents Playbook](https://www.salesforce.com/news/stories/applied-ai-building-agents-playbook)：每个Agent动作按主题分类并"mapped to a task taxonomy from earlier phases"（映射到前序阶段的任务分类学）；确定性任务走代码动作、其余走LLM——**任务类型决定实现路由**。
- Salesforce架构指南（中文版）[代理企业：AI支持的未来IT架构](https://architect.salesforce.com/docs/architect/zh-cn/fundamentals/guide/agentic-enterprise-it-architecture.html)：Agent团队"感知环境、推理数据、自主决策、执行任务"。
- ServiceNow：Forrester于2024-Q4设立"**Task-Centric Automation Software**"评测品类并把ServiceNow评为Leader（[ServiceNow新闻稿](https://newsroom.servicenow.com/press-releases/details/2024/ServiceNow-named-a-Leader-in-Task-Centric-Automation-Software-by-independent-research-firm-12-10-2024-traffic/default.aspx)）；ServiceNow自身蓝图提出"Task-centric rather than operations-centric"（任务中心而非运营中心，[Blueprint for Agentic Business PDF](https://www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/brief/servicenow-blueprint-for-agentic-business-the-technical-foundation.pdf)）。**"任务中心"已是分析师认可的软件品类名。**
- IBM企业级通用Agent案例（[OpenReview](https://openreview.net/attachment?id=c2FK6zSKBC&name=pdf)）：内含TaskDecompositionAgent，"decomposes complex tasks into smaller, manageable sub-tasks and assigns each to a specialized agent"（把复杂任务分解为可管理的子任务并分派给专职Agent）。
- Codex实证研究（[arXiv:2606.26959](https://arxiv.org/html/2606.26959v1)）：为度量用户向Agent委托了什么，构造"fixed two-level task taxonomy"（固定两级任务分类学）对请求分类——**任务分类学已是Agent行为实证研究的度量框架**。

### 2.5 持久化层：Agent易逝、任务（运行记录）长存

来源：[Temporal: What is Durable Execution](https://temporal.io/blog/what-is-durable-execution)；[Durable Execution for Agents That Outlive a Web Request](https://vishal.life/blog/durable-execution-for-long-running-ai-agents)；[Durable Execution for AI Agents对比](https://hackernoon.com/durable-execution-for-ai-agents-langgraph-dbos-inngest-and-temporal-compared)；[SaaStr: The Wave of AI Agent Churn To Come](https://www.saastr.com/the-wave-of-ai-agent-churn-to-come-prompts-are-portable)

关键论断：
- Durable execution社区共识：Agent的进展须写入"replayable history"（可重放历史），使"crashes, deploys, or long approval waits can't lose the run or duplicate work"（崩溃、发布、长审批都不会丢失运行或重复工作）——**Agent实例按需重建，任务状态外置持久**。
- SaaStr（投资视角）："prompts are portable"（提示词可迁移），预言"AI Agent大流失（wave of AI agent churn）"——**商业层同样认定Agent层易变**。
- **[未找到]** "agents are ephemeral, tasks are durable"这一精确表述（多轮变体检索无果）；上述两源可作组合论证。

### 2.6 劳动力/技能本体：任务连接人与数字员工

来源：[Pearson Talent Planning（Foundational Ontology）](https://www.pearson.com/en-us/work/talent-solutions/talent-planning)——"a **connected model of occupations, skills, tasks, and technologies**"（职业、技能、任务、技术的连接模型）；[Gloat Skills Ontology Framework](https://gloat.com/blog/skills-ontology-framework)——技能本体是"establishing relationships between **skills, roles, and tasks**"（建立技能、角色与任务之间的关系）；[Salesforce Agentic Enterprise](https://architect.salesforce.com/docs/architect/fundamentals/guide/agentic-enterprise-it-architecture.html)把数字员工视为与人类员工并存的劳动力。

判定：人力资源侧的本体早已把"任务"作为连接工种与技能的稳定中间层——**当Agent作为"数字员工"入职，沿用"岗位-任务-技能"本体是自然延伸**。

### 2.7 国内生态补充（中文检索）

- 爱分析 [2026 Data+AI厂商全景报告](https://ifenxi.com/research/content/6834)：AI时代企业需"将数据资产进一步转化为**可被模型、Agent调用的数据能力**"。
- 腾讯云 [Data+AI重构数据管理新范式](https://brands.cnblogs.com/tencentcloud/p/27100)："将**数据任务分解为多个子任务**，通过AI完成SQL编写、资产匹配、代码校验"，人机协同于"需求确认、逻辑对齐、结果验收"。
- IDC博客 [告别数据管道：Data Agent重构数据厂商核心价值]：Data Agent"并非仅指Agent工具本身，而是在广泛数据场景中嵌入Agent能力"。
- 阿里云DataWorks [数据治理Agent](https://help.aliyun.com/zh/dataworks/user-guide/data-governance-agent)：自动打标、自动扫描等"对话式治理"——编目工作本身正在Agent化。
- 行业实践观察（[EventHouse AI-Ready数据底座](https://rocketmq-learning.com/learning/)）：数据消费从"人写SQL"走向"Agent自主调用"。
- **[未找到]** 国内厂商明确提出"以任务为编目单元"的方法论文本（Databricks中国、阿里云、火山引擎等检索均无命中）——中文生态同样空白。

---

## 方向三：哲学/理论基础

### 3.1 AI规划领域的任务本体：STRIPS/HTN

来源：[Hierarchical task network — Wikipedia](https://en.wikipedia.org/wiki/Hierarchical_task_network)；Georgievski & Aielli, [HTN planning: Overview, comparison, and beyond](https://www.sciencedirect.com/science/article/pii/S0004370215000247)（*Artificial Intelligence*期刊，被引305+；[arXiv版](https://arxiv.org/abs/1403.7426)）；[Probabilistic Contingent Planning Based on HTN（MDPI Algorithms 2025）](https://www.mdpi.com/1999-4893/18/4/214)

经典定义（可直接引用）：
- 任务网络："a **set of tasks and constraints among them**"（一组任务及任务间约束）；任务网络可作为另一复合任务或目标任务可行的前置条件。
- 任务三分类（Wikipedia，源自HTN形式化传统）：**primitive tasks**（初始状态，可直接执行，即STRIPS式算子——带前置条件与效果）、**compound tasks**（中间状态，需分解）、**goal tasks**（目标状态）。——**任务自带"初始态-中间态-目标态"的完整本体结构**。
- HTN的解："an executable sequence of primitive tasks that can be obtained…by **decomposing** compound tasks into their set of simpler tasks"（通过对复合任务**分解**得到的可执行原始任务序列）。
- 判定：HTN的"compound task经methods分解为primitive tasks"与百丽L3→L4/L5的"伞形下探"结构同构——**任务锚点+逐层分解**是AI规划四十年的正统范式（HTN自1970s Sacerdoti的NOAH起）。
- STRIPS（1971）传统：动作=前置条件+效果（add/delete lists），规划=初始状态到目标状态的动作序列——"任务=目标+前置+动作序列"的经典出处。

### 3.2 丹尼特"意向立场"（Intentional Stance）：Agent是一种解释策略

来源：[Intentional stance — Wikipedia](https://en.wikipedia.org/wiki/Intentional_stance)；[grasp.study教学定义](https://paths.grasp.study/modules/12cc1594-b061-4bf6-b19b-9bafbd18cae4/lessons/e2595841-6632-4a47-9763-9dcb7db14f65)；[The Intentional Stance, LLMs Edition（EA Forum）](https://forum.effectivealtruism.org/posts/mTpdEmHhDbPqY2dGD/the-intentional-stance-llms-edition)；[Mentalistic stances towards AI systems（CIFMA 2023）](https://cifma.github.io/Papers-2023/CIFMA_2023_paper_Datteri.pdf)；[Grokking the Intentional Stance（Alignment Forum）](https://www.alignmentforum.org/posts/jHSi6BwDKTLt5dmsG/grokking-the-intentional-stance)；Springer [A Pragmatic Approach to the Intentional Stance Semantic](https://link.springer.com/article/10.1007/s11023-021-09567-6)

关键内容：
- 定义（grasp.study）："a strategy for **predicting a system's behavior by treating it as a rational agent with beliefs and desires**"（通过把系统当作拥有信念与欲望的理性Agent来预测其行为的策略）。
- 三种立场（Wikipedia）：物理立场、设计立场、意向立场——意向立场是当前两者预测失效时采用的**抽象层级**。
- 对L3的论证价值（组装式）：**"Agent"不是系统的内在属性，而是观察者采用的解释策略**。既然Agent性（agency）是归因出来的，那么以Agent为编目锚点就是以"解释策略"为锚点——不稳定；意向立场归因的真正落点是**信念与欲望（即目标/任务）**，故任务才是意向解释中可稳定指称的实体。Wikipedia亦指出该立场"unavoidable with regard to oneself and one's fellow intelligent agents"（对自身与同类智能体不可避免）——人们必将对AI系统采取意向立场，问题只在把立场锚在哪里。
- **[未找到]** Dennett原书（*The Intentional Stance* 1987）逐字引文页面；上述引用均为百科/论坛/学术二手可靠转述，正式行文建议引Wikipedia与grasp.study表述。

### 3.3 JTBD（待办任务理论）：用户雇佣产品完成任务

来源：[Christensen Institute — Jobs to Be Done Theory](https://www.christenseninstitute.org/theory/jobs-to-be-done/)（官方）；[HBS Online: JTBD框架与实例](https://online.hbs.edu/blog/post/jobs-to-be-done-examples)；稳定性引文：[Reveal Growth](https://revealgrowth.com/why-strategy-keeps-missing-the-mark-and-how-jobs-to-be-done-fixes-it)与[Kaizenko](https://www.kaizenko.com/jobs-to-be-done-framework-the-product-manager-s-guide-to-building-products-customers-actually-want)（转引*Competing Against Luck*, 2016）

可直接引用金句（英文原文+中译）：
> "just as people hire contractors to help them build houses or lawyers to build a case, people 'hire' products or services when 'jobs' arise in their lives." —— 正如人们雇佣承包商盖房、雇佣律师筑案，当生活中出现"任务"时，人们会"雇佣"产品或服务。（Christensen Institute官方）
> "Everyone has Jobs to Be Done in their lives—the progress they're trying to make as they strive toward a goal or aspiration." —— 每个人生活中都有待办任务——那是他们在特定情境下朝目标或愿望前进时想要取得的进步。
> "People don't simply buy or pick products or services; they pull them into their lives to make progress." —— 人们不只是购买产品或服务；他们把产品拉进生活是为了取得进步。
> "Jobs are stable over time – even as solutions change." —— 任务随时间保持稳定——即使解决方案在变。（归于Christensen, *Competing Against Luck*；注意：Christensen Institute官网页面本身未作此表述，正式引用建议注明转引）
> "People don't want to buy a quarter-inch drill. They want a quarter-inch hole."（用户要买的不是1/4英寸的钻头，而是1/4英寸的孔——Levitt经典表述，JTBD思想源头之一，见于各框架对比文，如[GoPractice](https://gopractice.io/product/jobs-to-be-done-the-theory-and-the-frameworks)）

平移论证：**用户雇佣产品完成任务 → 业务雇佣AI（Agent/模型/数据）完成业务任务**。钻头会换代（模型会升级、Agent会重构），孔的需求（业务任务）长存——JTBD天然是"任务锚点比工具锚点稳定"的商业理论版本。

### 3.4 可供性（Affordance）理论：能力是关系，不在物内

来源：Gibson生态心理学传统（[Gibson Affordances综述](https://www.academia.edu/6982425/Gibson_Affordances)）；Baker, [Understanding Agent Complexity Through Affordances](https://link.springer.com/article/10.1007/s11023-025-09748-7)（Springer 2025，"perception…aimed at discerning affordances"）；[Affordances for Robots: A Brief Survey](https://avant.edu.pl/wp-content/uploads/THACRA-Affordances-for-robots.pdf)（110+引）；[Human-AI in Affordance Perspective: ChatGPT实证（Frontiers 2025）](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2025.1623029/full)

论证价值：可供性=环境属性与Agent能力的**关系**（action possibilities），不单独存在于任一侧；Frontiers实证进一步表明AI的可供性"not solely embedded in AI systems"（并非仅嵌入AI系统之中）而是随用户意图与情境涌现。**推论：若"能力"本质是关系，则编目"Agent有什么能力"注定不完整；编目"什么任务可被完成"（关系的事半功倍锚点）才与能力真相对应。**

### 3.5 数字孪生视角（分析师侧）

来源：Forrester（同1.6）：知识图谱构成"the foundation of an enterprise digital twin"，是"a form of digital twin that enables agentic AI to reason and act across the enterprise"。

论证价值：数字孪生的要义是**孪生体比被孪生的实例活得久**。企业孪生中稳定的骨架是流程与任务结构，而非执行任务的某个Agent实例——为"任务为经、Agent为纬"提供隐喻支撑。

### 3.6 [未找到] 项汇总（方向三）

- Dennett原书逐字引文（见3.2标注）。
- "task ontology"作为独立词条的哲学文献（检索到的task ontology均为AI规划/信息系统技术文献）。
- 专门论述"任务比Agent更稳定"的哲学论文——现有证据需由JTBD+意向立场+可供性+数字孪生**组合论证**。

---

## 4. 五个提取问题的直接回答

1. **业界是否已有"以任务为中心编目AI资产"的实践？** 半步之遥：Collibra把"AI Use Case"做成一等受治理资产且以用例为中心挂接模型与Agent（最接近）；AWS/微软/谷歌的Agent Registry、Atlan Context Lakehouse、DataHub上下文平台均以"能力（Agent/工具/技能/语义）"为编目单元；**无一家以"任务"为编目记录类型**。百丽L3若立"任务锚点"，是在Collibra"用例治理"与三大云"能力注册"之间的空白带上落子——既可引Collibra佐证"用例中心制"合法，又可指出"任务粒度+下探结构"为业界未竞。
2. **AI规划对"任务"的经典定义**：HTN——任务网络=任务+约束；任务分primitive（初始态，STRIPS算子：前置+效果）/compound（中间态，可分解）/goal（目标态）；解=分解所得primitive序列。与"伞形下探"同构。
3. **JTBD/行动理论**：用户"雇佣"产品完成生活中出现的任务；任务稳定、方案更替；平移为"业务雇佣AI完成任务"。
4. **哲学视角支持"任务比Agent稳定"**：意向立场（Agent是归因策略，目标/任务才是归因落点）+ JTBD稳定性 + Forrester"业务含义随平台更替保持稳定" + Collibra"一个Agent资产表现得像好几个" + SaaStr Agent churn + 数字孪生（骨架长存、实例更替）。精确单句[未找到]，需组合论证。
5. **"任务一等公民"论述**：编目语境精确短语[未找到]；工程语境强证据：CrewAI五原语含Task、OpenAI Agents API以task为提交单元、Claude→OpenAI迁移以"端到端单任务"为Agent换算基准、Futurice把task taxonomy列为成熟度L3门槛、Forrester设"Task-Centric Automation"品类、arXiv综述以task completion为领域正名。

---

## 5. L3哲学论证素材清单

### 本体论层（任务是什么；为何任务比Agent更"实在"、更宜作锚点）

| # | 论据 | 来源与用法 |
|---|---|---|
| O1 | HTN任务本体：任务自带primitive/compound/goal三态结构，compound经分解为primitive——**任务天然是层级结构，锚点+下探有四十年正统性** | Wikipedia HTN条目；Georgievski & Aielli 2015（AI期刊，学术） |
| O2 | Collibra实证：AI用例是中心实体，"AI Agent与AI模型处于AI用例的中心"——**实现挂在任务上，任务先于实现存在** | Collibra AI Governance官方文档（厂商产品文档，非营销） |
| O3 | JTBD本体论：任务（job）先于产品存在且"stable over time – even as solutions change"——**任务长存，方案更替** | Christensen Institute官方+《Competing Against Luck》转引 |
| O4 | Agent本体不稳定（厂商自供）："登记一次的Agent资产可能表现得像好几个"（会调工具、会派生Agent）；SaaStr预言Agent大流失、prompts可迁移 | Collibra博客；SaaStr（厂商/投资分析） |
| O5 | 可供性理论：能力是Agent×环境的关系属性，不在Agent内部——**编目"Agent能力"不如编目"可完成的任务"** | Gibson传统；Frontiers 2025实证（学术） |
| O6 | 数字孪生：知识图谱=企业数字孪生底座；孪生骨架（流程/任务）长存于实例更替之上 | Forrester（分析师） |

### 认识论层（我们如何知道/度量AI资产在做什么、做得如何）

| # | 论据 | 来源与用法 |
|---|---|---|
| E1 | "Agent消费的是元数据图谱，而不是元数据文档"——AI的认识方式是关系网络，目录必须图谱化才能被AI"认识" | Aloudata（厂商方法论文，国内语义派代表） |
| E2 | "Without explicit context, they guess."／"Data without meaning is unusable for autonomous systems."——无语义则Agent只能瞎猜，语义=AI认识论的前提 | Forrester（分析师） |
| E3 | "A confident wrong answer is worse than no answer."／"Answers are the actual thing being measured."——AI就绪的度量单元应从覆盖率转向答案/任务完成质量 | Atlan（厂商，但其就绪度评测方法论可引） |
| E4 | arXiv综述：质量=模型能力×运行时×**任务结构**×评估设计的交互——**任务结构是质量的本体构成，不是外部标签** | arXiv:2606.20683（学术） |
| E5 | 意向立场：把系统当Agent是一种预测策略而非本体断言——对AI系统的知识锚定在目标/任务上才可预测、可复核；Agent身份是归因变量 | Dennett传统（Wikipedia/Alignment Forum/Springer转述） |
| E6 | "使用过期元数据和使用错误知识几乎没有区别"——AI认识论对元数据时效的敏感性要求任务锚点上有活性治理 | Aloudata |

### 方法论层（如何编、如何治、如何下探）

| # | 论据 | 来源与用法 |
|---|---|---|
| M1 | Futurice成熟度L3"Formalizing"：存在映射到价值流的共享流程与任务分类学——**任务分类学是企业Agentic成熟度的门槛性标志** | Futurice（咨询商框架） |
| M2 | Collibra"目录为可找性、清单为可问责"与"One record, two views"——L3任务锚点可同时充当发现目录与问责清单的双视图支点 | Collibra（厂商方法论） |
| M3 | AWS Agent Registry生命周期（draft→pending→approved→deprecated）+审计轨迹——任务锚点可复用此治理闭环；但其**无Task记录类型**=百丽差异点 | AWS官方博客（厂商） |
| M4 | "Every AI use case is triaged by risk level"＋"You cannot govern what you cannot see. Map every AI system"——AI用例清单已是英文治理圈通用实践（合规驱动） | Credo AI；Adaptive Security；DOJ AI Inventory（政府） |
| M5 | CrewAI五原语（agents/tools/**tasks**/processes/crews）＋OpenAI以task为提交单元＋"一个端到端任务≈一个Agent"——工程界事实上已按任务组织Agent | CrewAI/OpenAI官方文档（工程事实） |
| M6 | Forrester"Task-Centric Automation"品类＋ServiceNow"Task-centric rather than operations-centric"——"任务中心"已是被分析师命名的软件品类 | Forrester Wave 2024-Q4；ServiceNow蓝图 |
| M7 | HTN分解方法（methods：compound→primitive）——L3任务锚点"伞形下探"L4/L5的形式化模板与学术出处 | HTN文献（学术） |
| M8 | Durable execution：Agent进展写入可重放历史、实例可丢弃——**运行时把任务状态外置为持久层，反证任务（运行）比Agent实例更宜作为治理对象** | Temporal及durable execution社区（工程实践） |
| M9 | 语义层路线（NL2SQL经指标语义层、MCP类型化函数调用："Agents also call typed functions, not pages"）——L3任务锚点向下对接语义层/工具层的接口事实标准 | Aloudata/Atlan/dbt/Kyvos（厂商共识） |
| M10 | Salesforce Playbook"动作映射到任务分类学，确定性任务走代码、其余走LLM"＋Pearson"职业-技能-任务-技术"连接模型——任务类型学同时服务实现路由与数字员工编排 | Salesforce；Pearson（厂商/机构方法） |

### 引用纪律提醒（供W系列撰写使用）

- 厂商营销页（Atlan/DataHub/Collibra/AWS产品页）引用时注明"厂商论述"；学术（arXiv/AI期刊/Springer/Frontiers）与分析师（Forrester）单独标注。
- "Jobs are stable over time"在Christensen Institute官网未出现，正式行文写"（转引自*Competing Against Luck*，2016）"。
- Dennett意向立场引Wikipedia/grasp.study表述，勿虚构原书页码。
- "Gartner关于AI用例目录的直接出版物"与"task-as-a-first-class-citizen（目录语境）"两处[未找到]，行文勿写成"业界已有共识"，应写"业界最接近的实践是Collibra的AI Use Case与三大云的Agent Registry，任务粒度锚点为空白"。

---

## 6. 全部来源URL索引

**方向一**
- https://atlan.com/know/data-catalog-for-ai
- https://atlan.com/context-lakehouse
- https://www.linkedin.com/posts/prukalpa_regovern-2025-the-largest-data-ai-governance-activity-7384735569232404480-I7b-
- https://aloudata.com/resources/compare/metadata-governance/active-metadata-platform-vs-passive-data-catalog
- https://aloudata.com/products/agent
- https://aloudata.com/blogs/aloudata-agent-upgrade-ai-analysis-partner
- https://zhuanlan.zhihu.com/p/1971984294667875904
- https://productresources.collibra.com/docs/collibra/latest/Content/AIGovernance/co_about-ai-governance.htm
- https://www.collibra.com/blog/ai-model-catalog-vs-ai-model-inventory-what-s-the-difference-and-where-agents-fit
- https://www.collibra.com/products/ai-command-center
- https://www.collibra.com/blog/govern-every-ai-agent-across-its-full-lifecycle
- https://www.collibra.com/resources/how-to-govern-ai-agents-at-scale
- https://datahub.com/blog/ai-assisted-data-catalogs-an-llm-powered-by-knowledge-graphs-for-metadata-discovery
- https://datahub.com/blog/context-platform-vs-data-catalog
- https://www.databricks.com/product/unity-catalog
- https://www.basedash.com/blog/best-data-catalog-tools-compared-2026
- https://montecarlo.ai/blog-data-catalog-tools
- https://aws.amazon.com/blogs/machine-learning/manage-agents-tools-and-skills-at-scale-with-aws-agent-registry
- https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-registry?view=o365-worldwide
- https://docs.cloud.google.com/agent-registry/register-endpoints
- https://iabtechlab.com/introducing-the-iab-tech-lab-agent-registry
- https://www.linkedin.com/posts/mattgarman_were-seeing-the-same-pattern-across-customers-activity-7448061415103377408-feBI
- https://www.linkedin.com/posts/ceposta_is-an-mcpagent-registry-just-the-re-invention-activity-7401414424177340416-NN_2
- https://www.forrester.com/blogs/build-meaning-before-machines-why-semantics-ontologies-and-knowledge-graphs-matter-for-agentic-ai
- https://www.justice.gov/si/ai-inventory
- https://www.credo.ai/lp/ai-governance-platform-services-test
- https://www.adaptivesecurity.com/blog/ai-governance-best-practices-a-complete-guide-for-enterprise-leaders
- https://www.ovaledge.com/blog/ai-ready-data-catalog
- https://www.kyvosinsights.com/ai/semantic-layer-for-ai-agents
- https://roundup.getdbt.com/p/semantic-layer-as-the-data-interface
- https://www.atscale.com/blog/why-ai-redefined-the-semantic-layer
- https://medium.com/neo4j/six-dimensions-of-the-semantic-layer-in-agentic-ai-world-6699978ca4af

**方向二**
- https://arxiv.org/abs/2606.20683 （From QA to Task Completion综述）
- https://github.com/ggjy/Awesome-Agent-Engineering
- https://mastra.ai/articles/crewai
- https://vadim.blog/crewai-unique-features
- https://github.com/crewaiinc/crewai
- https://openai.com/index/introducing-the-agents-api
- https://developers.openai.com/api/docs/guides/agents/sandboxes
- https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme
- https://explore.futurice.com （Agentic Enterprise成熟度自评）
- https://www.salesforce.com/news/stories/applied-ai-building-agents-playbook
- https://architect.salesforce.com/docs/architect/zh-cn/fundamentals/guide/agentic-enterprise-it-architecture.html
- https://newsroom.servicenow.com/press-releases/details/2024/ServiceNow-named-a-Leader-in-Task-Centric-Automation-Software-by-independent-research-firm-12-10-2024-traffic/default.aspx
- https://www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/brief/servicenow-blueprint-for-agentic-business-the-technical-foundation.pdf
- https://openreview.net/attachment?id=c2FK6zSKBC&name=pdf （IBM Generalist Agent）
- https://arxiv.org/html/2606.26959v1 （Codex委托行为实证，两级任务分类学）
- https://temporal.io/blog/what-is-durable-execution
- https://vishal.life/blog/durable-execution-for-long-running-ai-agents
- https://hackernoon.com/durable-execution-for-ai-agents-langgraph-dbos-inngest-and-temporal-compared
- https://www.saastr.com/the-wave-of-ai-agent-churn-to-come-prompts-are-portable
- https://www.pearson.com/en-us/work/talent-solutions/talent-planning
- https://gloat.com/blog/skills-ontology-framework
- https://ifenxi.com/research/content/6834
- https://brands.cnblogs.com/tencentcloud/p/27100
- https://help.aliyun.com/zh/dataworks/user-guide/data-governance-agent
- https://simonwillison.net/2025/Sep/18/agents/ （"An LLM agent runs tools in a loop to achieve a goal."）

**方向三**
- https://en.wikipedia.org/wiki/Hierarchical_task_network
- https://www.sciencedirect.com/science/article/pii/S0004370215000247 （Georgievski & Aielli, AI期刊）
- https://arxiv.org/abs/1403.7426
- https://www.mdpi.com/1999-4893/18/4/214
- https://en.wikipedia.org/wiki/Intentional_stance
- https://paths.grasp.study/modules/12cc1594-b061-4bf6-b19b-9bafbd18cae4/lessons/e2595841-6632-4a47-9763-9dcb7db14f65
- https://forum.effectivealtruism.org/posts/mTpdEmHhDbPqY2dGD/the-intentional-stance-llms-edition
- https://cifma.github.io/Papers-2023/CIFMA_2023_paper_Datteri.pdf
- https://www.alignmentforum.org/posts/jHSi6BwDKTLt5dmsG/grokking-the-intentional-stance
- https://link.springer.com/article/10.1007/s11023-021-09567-6
- https://www.christenseninstitute.org/theory/jobs-to-be-done/
- https://online.hbs.edu/blog/post/jobs-to-be-done-examples
- https://revealgrowth.com/why-strategy-keeps-missing-the-mark-and-how-jobs-to-be-done-fixes-it
- https://www.kaizenko.com/jobs-to-be-done-framework-the-product-manager-s-guide-to-building-products-customers-actually-want
- https://gopractice.io/product/jobs-to-be-done-the-theory-and-the-frameworks
- https://www.academia.edu/6982425/Gibson_Affordances
- https://link.springer.com/article/10.1007/s11023-025-09748-7
- https://avant.edu.pl/wp-content/uploads/THACRA-Affordances-for-robots.pdf
- https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2025.1623029/full

（完）
