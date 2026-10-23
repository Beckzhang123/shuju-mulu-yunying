# 候选提取: 原则/清单/规则/公式/模板 — 《智能化数据管理知识体系指南》第 1-7 章

<!--
统计注释 (最终):
- 候选总数: 222 (id: p01-p222)
- 按章分布: 第1章 33 (p01-p033) | 第2章 42 (p34-p075) | 第3章 38 (p76-p113) | 第4章 23 (p114-p136) | 第5章 25 (p137-p161) | 第6章 31 (p162-p192) | 第7章 30 (p193-p222)
- 按类型分布: principle 48 | checklist 52 | rule 70 | calculation 26 | template 26
- 覆盖 task_ids: I-T0, I-T2, I-T3, I-T4, I-T5, I-T6, I-T7, I-TX (跨章通用)
- 计算类均补记 inputs/formula/units/output/missing_conditions
- 图示辅助: 1次 (图7-4 生成式数据增强六步流程, p233.png 图像解析补全OCR缺失步骤名)
- 疑点: 见文末"疑点记录"
-->

## 第1章 体系总览 (I-T0)

```yaml
- id: p01
  title: 数据即资产原则
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "数据应被视为与人力、财务、实物资产具有同等重要地位的战略资源，并应将其纳入组织资产管理体系，明确其所有权、责任主体以及价值衡量机制。"(PDF p029)
  summary: |
    数据须按战略资产管理: 明确所有权、责任主体、价值衡量机制。智能化实践的前提是在数据资产盘点基础上构建统一目录、价值评估模型与成本核算体系。适用于数据治理立项、资产化运营场景。
  tags: [principle, data-as-asset, governance]
  task_ids: "[I-T0]"

- id: p02
  title: 数据质量优先原则
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "数据管理的核心在于数据质量管理。高质量的数据是开展可信分析与智能决策的必要前提。……可通过构建P(Plan)、D(Do)、C(Check)、A(Act)问题解决模型，实现数据质量的可持续管理。"(PDF p029)
  summary: |
    质量是数据价值实现的核心，质量维度涵盖完备性、唯一性、及时性、有效性、准确性、一致性；用PDCA循环实现可持续管理。落地抓手是PDCA四步闭环。
  tags: [principle, data-quality, PDCA]
  task_ids: "[I-T0]"

- id: p03
  title: 以用户为中心原则
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "从用户视角出发，对数据的采集、处理、共享及服务模式进行重新设计，使数据切实'为人所用'，而非'为系统所存'。"(PDF p029)
  summary: |
    数据管理终极目标是服务业务与用户; 智能化更需强化该理念——借助智能技术提供自然语言查询、数据资产智能推荐、分析模型自动匹配等个性化、场景化服务，降低用数门槛。
  tags: [principle, user-centric, data-service]
  task_ids: "[I-T0]"

- id: p04
  title: 合规与安全底线原则（安全红线）
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "数据合规与安全应融入数据管理的制度、流程、方法、工具、度量指标等各个层面。……智能化数据管理必须坚守数据合规与安全的底线，确保数据集及人工智能输出结果符合安全标准。"(PDF p029-030)
  summary: |
    安全红线: 合规与安全须融入制度/流程/方法/工具/度量五层面; 智能化场景下 additionally 要确保AI输出结果本身符合安全标准。依据《数据安全法》《个人信息保护法》。
  tags: [principle, security, compliance, red-line]
  task_ids: "[I-T0]"

- id: p05
  title: 标准化与共享性原则
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "数据标准作为数据的通用语言，是促使数据从资源转化为资产，进而由资产转变为资本的必要条件。……数据管理智能化必须以标准化的数据为依托。"(PDF p030)
  summary: |
    统一数据标准（命名规范、编码规则、数据接口）是系统互联、共享与智能分析的根基; 对元数据和主数据标准化可构建高质量数据集，支撑大模型训练并形成人机交互有效语言。
  tags: [principle, data-standard, foundation]
  task_ids: "[I-T0]"

- id: p06
  title: 持续改进与价值闭环原则
  type: principle
  source_chapter: 第1章 体系总览 · 1.1.2 数据管理核心原则再审视
  source_quote: |
    "借助度量指标评估目标达成状况与效果实现情况，进而实现各领域的闭环管理。……智能化数据管理亦需在各章节内部及整体体系内部实现价值闭环。"(PDF p030)
  summary: |
    数据管理是持续迭代的系统工程: 需清晰实施路径，用度量指标评估目标达成形成闭环; 数仓BI、大数据与数据科学、成熟度评估三者构成体系级价值闭环。
  tags: [principle, continuous-improvement, value-loop]
  task_ids: "[I-T0]"

- id: p07
  title: 目标导向原则——针对合适的场景使用AI
  type: principle
  source_chapter: 第1章 体系总览 · 1.6.1 智能化数据管理的原则
  source_quote: |
    "智能化数据管理并非以追求技术先进为目的，其根本在于以业务目标为牵引，在恰当的场景下解决特定问题。我们应摒弃'为AI而AI'的盲目投入。"(PDF p046)
  summary: |
    五原则之一。AI价值在于处理海量多维数据发现深层规律，或自动化替代高度重复、复杂的认知工作; 警惕业务脱节与技术资源浪费。
  tags: [principle, ai-application, goal-oriented, five-principles]
  task_ids: "[I-T0]"

- id: p08
  title: 赋能增效原则——AI并非替代而是提升效率
  type: principle
  source_chapter: 第1章 体系总览 · 1.6.2 智能化数据管理的原则
  source_quote: |
    "AI的终极角色是'增强人类智能'……它能够处理人脑难以实时计算的海量数据，但最终的判断、决策和责任依然需要相关工作责任人承担。"(PDF p046)
  summary: |
    五原则之二。AI是专家的"得力助手"与"能力放大器"，把人员从烦琐重复处理中解放出来聚焦战略思考、业务解读与复杂决策; 责任归属仍在人。
  tags: [principle, augmentation, human-AI, five-principles]
  task_ids: "[I-T0]"

- id: p09
  title: 流程内嵌原则——将AI能力注入数据管理全生命周期
  type: principle
  source_chapter: 第1章 体系总览 · 1.6.3 智能化数据管理的原则
  source_quote: |
    "应该嵌入数据采集、存储、处理、应用、归档等全生命周期各项活动中，将AI作为一种普惠的、标准化的服务。……这种内嵌并非简单的工具叠加，而是对流程本质的优化与重塑。"(PDF p047)
  summary: |
    五原则之三。对传统流程做"AI化"再造，使数据架构、模型设计、盘点、元数据、质量、安全分级、分析应用等关键节点都具备AI能力，形成自动化流水线。
  tags: [principle, embedded-ai, lifecycle, five-principles]
  task_ids: "[I-T0]"

- id: p10
  title: 协同作战原则——AI人才与数据管理专家协同工作
  type: principle
  source_chapter: 第1章 体系总览 · 1.6.4 智能化数据管理的原则
  source_quote: |
    "成功的智能化数据管理项目，绝非仅靠数据科学家或AI工程师就能独立完成……企业需要一支由AI专家、数据管理领域专家以及业务专家共同构成的专业团队。"(PDF p047)
  summary: |
    五原则之四。呼应DAMA"数据管理是跨职能的"原则; AI专家懂算法不懂业务约束，领域专家懂业务不懂AI边界，双方紧密协作才能做出技术可行且业务适用的方案。
  tags: [principle, collaboration, team, five-principles]
  task_ids: "[I-T0]"

- id: p11
  title: 质量筑基原则——AI应用需保障数据质量
  type: principle
  source_chapter: 第1章 体系总览 · 1.6.5 智能化数据管理的原则
  source_quote: |
    "高质量数据集是训练出可靠、可信、可解释AI模型的'优质原料'……须将数据质量管理的关口前移，建立覆盖数据全链路的、适应AI需求的质量保障体系。"(PDF p047)
  summary: |
    五原则之五。高质量数据集=持续稳定满足业务目标与AI训练推理需求，不仅是"没有错误"，还要上下文有意义、分布合理、可被机器高效利用; 质量关口前移。
  tags: [principle, data-quality, ai-foundation, five-principles]
  task_ids: "[I-T0]"

- id: p12
  title: AI应用场景三筛选条件
  type: checklist
  source_chapter: 第1章 体系总览 · 1.6.1 智能化数据管理的原则
  source_quote: |
    "第一，须基于企业的实际业务痛点与数据价值，聚焦于能够显著提升业务决策质量、优化运营效率或创造新价值的关键环节; 第二，须筛选'重复性高、有数据积累、耗费大量时间'等场景; 第三，须选择投入产出比高的场景。"(PDF p046)
  summary: |
    场景入选三条件: ①痛点与价值聚焦（决策质量/运营效率/新价值）②重复性高+有数据积累+耗时多 ③投入产出比高。用于AI应用立项筛选。
  tags: [checklist, scenario-selection, roi]
  task_ids: "[I-T0]"

- id: p13
  title: 禁止"为AI而AI"式技术主导立项
  type: rule
  source_chapter: 第1章 体系总览 · 1.7.1 企业数据管理活动规划
  source_quote: |
    "避免为了上大数据平台而上大数据平台、为了AI而AI、为了大模型而大模型等技术主导的误区，聚焦业务问题开展工作，也是对企业经营与投资的最佳回报。"(PDF p048)
  summary: |
    规划落脚点必须是具体业务需求与痛点; 技术主导型立项是反模式。规划输入包括外部政策监管（数据安全法/个保法/可信数据空间）与上级战略规划。
  tags: [rule, anti-pattern, planning]
  task_ids: "[I-T0]"

- id: p14
  title: 数据管理活动优先级评估体系与阶段规划
  type: checklist
  source_chapter: 第1章 体系总览 · 1.7.1 企业数据管理活动规划
  source_quote: |
    "从政策与监管要求、业务问题紧迫性、战略规划匹配度、信息化程度、组织人才匹配度等方面构建评估体系……制定企业1至3年或1至5年的实施路径，将规划周期划分为三至四个阶段，为每个阶段设定明确的目标。"(PDF p048)
  summary: |
    五维评估排序定优先级; 实施路径1-3年或1-5年、分3-4个阶段; 每阶段定义任务项、范围、交付物、负责组织、起止时间; 任务须跨阶段连续。
  tags: [checklist, prioritization, roadmap]
  task_ids: "[I-T0]"

- id: p15
  title: 智能化场景识别四维评估与高优先级场景特征
  type: checklist
  source_chapter: 第1章 体系总览 · 1.7.2 智能化数据管理应用场景识别
  source_quote: |
    "从数据在线化程度、数据管理工作的紧迫性、智能化手段的投入产出比、行业经验的可借鉴性等方面，确定企业智能化数据管理的应用场景……高优先级场景通常具备基础好、技术可行、痛点突出、投入产出比高等特点。"(PDF p048-049)
  summary: |
    场景识别四维: 在线化程度/紧迫性/投入产出比/行业可借鉴性; 高优先级四特征: 基础好、技术可行、痛点突出、投入产出比高。典型优先场景: 智能数据质量监控、NLP智能数据目录、数据安全等级推荐。
  tags: [checklist, scenario-selection, prioritization]
  task_ids: "[I-T0]"

- id: p16
  title: 元数据工作是数据准备的核心
  type: principle
  source_chapter: 第1章 体系总览 · 1.7.3 数据管理智能化模型开发
  source_quote: |
    "数据准备不仅仅是数据采集工作的开展，更重要的是元数据工作——对数据含义的解释、数据特征的理解、数据逻辑的呈现、数据链路的追踪等，这些因素决定了智能化模型的准确度及应用效果。"(PDF p049)
  summary: |
    模型开发流程中，元数据质量（含义解释/特征理解/逻辑呈现/链路追踪）直接决定模型准确度与应用效果，优先于单纯采集数据。特征工程示例: 空值率、值域分布、异常值标注。
  tags: [principle, metadata, feature-engineering]
  task_ids: "[I-T0]"

- id: p17
  title: 模型集成部署"无缝嵌入+流程变革同步输出"规则
  type: rule
  source_chapter: 第1章 体系总览 · 1.7.4 模型集成部署与应用
  source_quote: |
    "集成部署的关键在于无缝嵌入……相关团队应同步输出业务流程的变革点、数据流程的变革点，并给出相应的解决方案，进而推动固化形成某方面工作的智能化应用规范。"(PDF p049-050)
  summary: |
    模型须集成进现有平台（API对接）释放价值; 部署同时必须: ①配套标准化操作流程 ②输出业务/数据流程变革点及方案 ③开展针对性培训宣贯，否则智能化不产生流程价值。
  tags: [rule, deployment, process-change]
  task_ids: "[I-T0]"

- id: p18
  title: 智能化应用效果评价四维度
  type: checklist
  source_chapter: 第1章 体系总览 · 1.7.5 应用效果评价与验证
  source_quote: |
    "评价工作应围绕初始目标，从效率、成本、收益、模式等方面开展。效率方面……量化记录前后人工耗时、难易程度等……最终，形成《XX数据管理工作智能化应用综合评价报告》。"(PDF p050)
  summary: |
    四维评价: ①效率（问题发现时间缩短%、查找耗时降低%）②成本（节约人力/时间成本、报表响应周期、专员投入节省%）③收益（收入间接贡献、合规风险避免损失）④工作模式（从手工操作转向高价值分析）。产出综合评价报告。
  tags: [checklist, evaluation, metrics]
  task_ids: "[I-T0]"

- id: p19
  title: 智能化活动控制机制建立规则
  type: rule
  source_chapter: 第1章 体系总览 · 1.7.6 控制机制建立
  source_quote: |
    "企业需建立符合自身实际情况的智能化活动相关规范及流程……包括业务层面、技术层面、管理层面分别提出的要求，以及智能技术应用应遵循的伦理边界与合规要求。"(PDF p050)
  summary: |
    三层面控制（业务/技术/管理）+伦理边界与合规要求; 规范可并入现有制度或单独立文; 价值须在业务经营会议汇报; 总结复盘与领导反馈须融入数据战略调整（修订治理框架/技术路线图/人才培养）。
  tags: [rule, control, ethics]
  task_ids: "[I-T0]"

- id: p20
  title: 模型效果波动根因四来源
  type: checklist
  source_chapter: 第1章 体系总览 · 1.7.7 优化与改进
  source_quote: |
    "进行根因分析，探索效果波动的根源，常见原因包括数据漂移（生产数据分布变化）、概念漂移（业务逻辑改变）、发现模型未覆盖的新场景，以及模型幻觉等。"(PDF p051)
  summary: |
    效果退化排查清单: ①数据漂移 ②概念漂移 ③未覆盖新场景 ④模型幻觉。对应措施: 新数据重训、增加特征、调参、重新开发。度量指标（技术/业务两类）建议采用相对定量描述。
  tags: [checklist, root-cause, model-ops]
  task_ids: "[I-T0]"

- id: p21
  title: 智能体与模型的组织级统一管理规则
  type: rule
  source_chapter: 第1章 体系总览 · 1.7.7 优化与改进
  source_quote: |
    "一次改进活动完成后，应将根因分析与解决方案沉淀形成企业知识库，并对企业级数据管理工作中的各类智能体及模型进行统一管理（包括版本、性能、依赖关系等）。"(PDF p051)
  summary: |
    改进知识沉淀入企业知识库; 智能体/模型按版本、性能、依赖关系统一管理，将分散智能体能力转化为可管控、可协同、可持续进化的组织级智能资产。
  tags: [rule, agent-governance, knowledge-base]
  task_ids: "[I-T0]"

- id: p22
  title: 数据管理效率与效率提升率公式
  type: calculation
  source_chapter: 第1章 体系总览 · 1.9.1 数据管理效率提升
  source_quote: |
    "数据管理效率=完成的数据管理工作量/工作时间×100%；智能化数据管理效率=完成的数据管理工作量/工作时间×100%；效率提升率=智能化数据管理效率-数据管理效率"(PDF p055)
  summary: |
    通用度量指标之一（效率提升）。智能化前后同口径对比，效率提升率为差值。
  inputs: "[完成的数据管理工作量, 工作时间]"
  formula: "数据管理效率=完成的数据管理工作量/工作时间×100%；效率提升率=智能化数据管理效率-数据管理效率"
  units: 百分比(%)
  output: 效率提升率
  missing_conditions: |
    假设忽略额外增加的硬件资源（如GPU）投入；"工作量"计量单位未定义，需各域实例化。
  tags: [calculation, efficiency, metrics, I-TX通用指标]
  task_ids: "[I-T0, I-TX]"

- id: p23
  title: 周期压缩度量口径与基准周期
  type: calculation
  source_chapter: 第1章 体系总览 · 1.9.2 周期压缩
  source_quote: |
    "周期压缩应包括两层含义: 其一，在数据管理效率公式中，分母（工作时间）变小、分子（完成的数据管理工作量）不变……其二，效果显现周期变短。"(PDF p056)
  summary: |
    通用度量指标之二。两层口径: ①工作时间缩短而工作量不减 ②见效周期缩短（如50套系统20万字段标准化从两年压缩至一年; 监管报送关键数据质量问题解决周期两年→一年）。
  inputs: "[工作时间, 完成的数据管理工作量, 效果显现周期]"
  formula: "口径1: 分母(工作时间)变小、分子(工作量)不变→效率提升; 口径2: 效果显现周期缩短(前后对比)"
  units: 时间(年/月)
  output: 周期压缩幅度
  missing_conditions: |
    未给出统一显式公式; 基准参考值: 数据标准初见成效至少2-3年、数据质量至少2年、元数据纳管推广3-5年（大量项目实践统计）。
  tags: [calculation, cycle-time, metrics]
  task_ids: "[I-T0, I-TX]"

- id: p24
  title: 人员数量减少公式
  type: calculation
  source_chapter: 第1章 体系总览 · 1.9.3 人员依赖减少
  source_quote: |
    "人员数量减少=原有人员数量-智能化数据管理人员数量"(PDF p056)
  summary: |
    通用度量指标之三（人员依赖减少）的变量一。前提: 工作量、时间不变且确保最终结果质量; 减少越多价值越大。
  inputs: "[原有人员数量, 智能化数据管理人员数量]"
  formula: "人员数量减少=原有人员数量-智能化数据管理人员数量"
  units: 人
  output: 人员数量减少值
  missing_conditions: 前提条件为工作量、时间不变且最终结果质量有保障; 未考虑招聘/培训周期差。
  tags: [calculation, staffing, metrics]
  task_ids: "[I-T0, I-TX]"

- id: p25
  title: 专业程度要求降低公式
  type: calculation
  source_chapter: 第1章 体系总览 · 1.9.3 人员依赖减少
  source_quote: |
    "专业程度要求降低=原有人员平均工作年限-智能化数据管理人员平均工作年限"(PDF p056)
  summary: |
    人员依赖减少的变量二: 用平均工作年限差衡量专业度要求降幅; 数值越大说明对人员专业度/经验要求越低。中级工程师培养至少3-5年、高级7-10年。
  inputs: "[原有人员平均工作年限, 智能化数据管理人员平均工作年限]"
  formula: "专业程度要求降低=原有人员平均工作年限-智能化数据管理人员平均工作年限"
  units: 年
  output: 专业程度要求降低值
  missing_conditions: 前提为工作量、工作复杂性、时间不变且结果质量有保障; 以工作年限代理专业度。
  tags: [calculation, expertise, metrics]
  task_ids: "[I-T0, I-TX]"

- id: p26
  title: 人员减少的成本降低公式
  type: calculation
  source_chapter: 第1章 体系总览 · 1.9.3 人员依赖减少
  source_quote: |
    "成本降低情况=人员数量减少×平均每人每年全部成本+专业程度要求降低×平均培养每人每年全部成本"(PDF p056)
  summary: |
    人员依赖减少折算为成本: 在职人力成本节约+培养成本节约两部分之和。
  inputs: "[人员数量减少, 平均每人每年全部成本, 专业程度要求降低, 平均培养每人每年全部成本]"
  formula: "成本降低情况=人员数量减少×平均每人每年全部成本+专业程度要求降低×平均培养每人每年全部成本"
  units: 元/年
  output: 成本降低情况
  missing_conditions: 平均培养每人每年全部成本的统计口径原文未定义。
  tags: [calculation, cost, metrics]
  task_ids: "[I-T0, I-TX]"

- id: p27
  title: 度量指标在PCDO三阶段的使用规则
  type: rule
  source_chapter: 第1章 体系总览 · 1.9 智能化数据管理成果度量指标
  source_quote: |
    "度量指标分别在规划(P)、控制(C)、运营(O)三个阶段分别需要被使用。在规划阶段，需以度量指标所要求的程度为目标开展各项规划工作……在运营阶段，需以度量指标作为判断……效果达成情况的依据。"(PDF p055)
  summary: |
    规划阶段设目标、控制阶段做基准度量、运营阶段判断达成; 度量指标是智能化工作开展的指向标。各章通用指标须实例化，可扩展域特有指标。
  tags: [rule, metrics, PCDO]
  task_ids: "[I-T0, I-TX]"

- id: p28
  title: DAMA六边形图"1目标+6要素"检查表
  type: checklist
  source_chapter: 第1章 体系总览 · 1.3.1 六边形图
  source_quote: |
    "每个知识领域均须具备目标和原则、角色和职责、组织和文化、活动、交付物、工具、方法等1个目标加6个要素，方可确保其成功。"(PDF p032)
  summary: |
    环境要素检查表，七问: 目标为何/由谁负责/在何种组织文化下推进/需要执行哪些活动/产出何种交付物/使用何种工具/采用哪些技术方法。任何数据管理领域立项与审计可用。
  tags: [checklist, hexagon, DAMA]
  task_ids: "[I-T0]"

- id: p29
  title: 车轮图实施规则——治理为核、十域可选
  type: rule
  source_chapter: 第1章 体系总览 · 1.3.1 车轮图
  source_quote: |
    "数据治理的地位极为关键且不可或缺……其余10个知识领域可依据实际情形进行选择性实施，其存在与否虽对车轮基本功能的影响相对较小，但会对车轮的稳定性造成影响。"(PDF p031)
  summary: |
    数据治理是唯一核心（制定战略、政策、标准及度量方式），不可缺席; 其余十大领域按组织关键问题选择性实施，但每缺一个领域都会降低整体稳定性。
  tags: [rule, wheel-diagram, governance]
  task_ids: "[I-T0]"

- id: p30
  title: 治理是架构的内置能力而非附加项
  type: principle
  source_chapter: 第1章 体系总览 · 1.5.2 业务导向的智能数据架构设计
  source_quote: |
    "治理不是架构的'附加项'，而是'内置能力'，通过自动化闭环让治理成本最小化、效果最大化。"(PDF p042)
  summary: |
    智能数据架构设计第三步（全链路智能治理嵌入式落地）的核心断言: 标准自动贯标、质量智能管控、安全合规自适应构成自动化闭环，嵌入架构全流程。
  tags: [principle, governance, architecture]
  task_ids: "[I-T0]"

- id: p31
  title: 智能化实施"三步走"路径
  type: principle
  source_chapter: 第1章 体系总览 · 1.5.5 实践路径导向的未来趋势演进
  source_quote: |
    "智能化数据管理的实践需遵循'试点验证—标准复制—持续优化'的三步走路径。试点验证阶段聚焦高价值场景的快速突破……持续优化则依赖数据漂移检测、模型反馈机制等工具。"(PDF p045)
  summary: |
    演进路径规则: 试点验证（小范围验证模型效果并标准化为可复用治理模板）→标准复制（统一技术规范与流程框架横向扩展）→持续优化（漂移检测、模型反馈）。本质是"小步快跑"降低变革阻力。
  tags: [principle, rollout-path, evolution]
  task_ids: "[I-T0, I-TX]"

- id: p32
  title: AI训练数据采集须系统规划代表性
  type: rule
  source_chapter: 第1章 体系总览 · 1.6.5 质量筑基
  source_quote: |
    "如果用于训练模型的图片数据缺乏在特定光照、角度或产品型号下的缺陷样本，模型在实际应用中就会对这类'未知'缺陷视而不见……在数据采集阶段必须系统性地规划，确保数据能充分代表各种可能的生产工况和缺陷类型。"(PDF p048)
  summary: |
    AI数据质量覆盖准确性、完整性、一致性、时效性、可解释性，且含非结构化数据; 采集阶段必须规划样本代表性，防止分布缺口导致漏检。
  tags: [rule, training-data, representativeness]
  task_ids: "[I-T0, I-T7]"

- id: p33
  title: 智能工具交付物须人工确认完善
  type: rule
  source_chapter: 第1章 体系总览 · 1.8 智能化数据管理框架简介
  source_quote: |
    "智能工具完成的有效成果需要各职能部门进行确认和完善，随着智能化程度越来越高……需要各职能部门介入确认和完善的比例也会逐渐减少。"(PDF p053)
  summary: |
    人机协同交付规则: 智能工具产出的交付物一律经职能部门确认完善; 确认比例随智能化程度递减; 重要交付物可跨部门协作或多Agent协同完成。
  tags: [rule, human-in-the-loop, deliverables]
  task_ids: "[I-T0, I-TX]"
```

## 第2章 建章立制智能化 (I-T2)

```yaml
- id: p34
  title: 建章立制智能化五大核心目标
  type: checklist
  source_chapter: 第2章 建章立制 · 2.2.1 核心目标
  source_quote: |
    "通过明确'合规、适配、提效、闭环、赋能'五大核心目标，构建制度全生命周期管理的智能升级路径。"(PDF p058)
  summary: |
    ①合规精准落地（不触碰监管红线、同步记录合规依据）②业务深度适配（明确谁来做/做什么/怎么做，杜绝制度空转）③效率显著提升（自动生成草案、智能比对差异）④全生命周期可控（规划-建设-运营"管建养"闭环）⑤知识高效赋能（制度知识库+智能检索/场景推送/问答）。
  tags: [checklist, goals, policy-lifecycle]
  task_ids: "[I-T2]"

- id: p35
  title: 合规优先原则——AI生成制度须可追溯标注依据
  type: principle
  source_chapter: 第2章 建章立制 · 2.2.2 实施原则
  source_quote: |
    "所有AI驱动的制度生成、优化与执行监控，均需以合法合规为首要标准，AI模型的训练数据、决策逻辑必须可追溯，生成的制度条款应标注对应的合规依据，便于人工审核与监管核查。"(PDF p059)
  summary: |
    合规是智能化基础和前提; 反技术黑箱: 训练数据、决策逻辑可追溯，条款标注合规依据。
  tags: [principle, compliance, traceability, red-line]
  task_ids: "[I-T2]"

- id: p36
  title: 业务驱动原则——智能化服务管理需求
  type: principle
  source_chapter: 第2章 建章立制 · 2.2.2 实施原则
  source_quote: |
    "建章立制智能化不能盲目依赖AI，而应以结合业务部门实际数据使用需求、解决数据治理痛点、服务数据治理工作为导向，确保AI辅助生成的制度与流程贴合业务实际。"(PDF p059)
  summary: |
    制度智能化的导向是业务需求与治理痛点，而非AI能力本身。
  tags: [principle, business-driven]
  task_ids: "[I-T2]"

- id: p37
  title: 人机协同原则——AI辅助而非替代人工决策
  type: principle
  source_chapter: 第2章 建章立制 · 2.2.2 实施原则
  source_quote: |
    "由人工主导制度的规划与建设，让AI利用语言处理能力辅助起草制度、合规校验、信息检索等重复性工作，而非完全委托AI开展相关工作。"(PDF p060)
  summary: |
    人工主导规划与建设，AI承接重复性环节; 防止过度依赖导致制度条款偏离战略目标、职责设置不合理。
  tags: [principle, human-AI, delegation]
  task_ids: "[I-T2, I-TX]"

- id: p38
  title: 安全可控红线——严禁核心信息上传公共云端大模型
  type: rule
  source_chapter: 第2章 建章立制 · 2.2.2 实施原则
  source_quote: |
    "如需向AI提供制度参考文档、组织信息，应采取数据脱敏加密、匿名化处理等措施，严禁将公司核心信息上传至公共云端大模型或智能体，以免发生泄密。"(PDF p060)
  summary: |
    安全红线: 向AI提供资料前必须脱敏加密/匿名化; 核心信息禁入公共云端大模型与智能体。
  tags: [rule, security, red-line, desensitization]
  task_ids: "[I-T2, I-TX]"

- id: p39
  title: 制度模板八要素（表2-1）
  type: template
  source_chapter: 第2章 建章立制 · 2.4.1 标准文档模板
  source_quote: |
    "典型制度模板见表2-1: 1.目的 2.适用范围 3.术语 4.管理职责 5.管理内容 6.发布与执行 7.相关文件 8.相关附件"(PDF p061-062)
  summary: |
    制度模板章节结构: 目的（标准表述"为规范/明确XX……依据XX，特制定本制度"）/适用范围（适用对象+业务范围列示）/术语（术语名称+解释）/管理职责（专业职责、执行职责、监控职能三类）/管理内容（管理原则、业务要求"谁来做做什么怎么做标准与限制"、关键活动、核心权责依RACI）/发布与执行（生效时间、废止声明、解释权）/相关文件（上层文件、引用文件）/相关附件。结构化属性: 文件编码、版本、编制人、批准人、生效日期、适用范围。
  tags: [template, policy-document, structure]
  task_ids: "[I-T2]"

- id: p40
  title: 流程模板十要素（表2-2）
  type: template
  source_chapter: 第2章 建章立制 · 2.4.1 标准文档模板
  source_quote: |
    "典型流程模板见表2-2: 目的/概述/术语/角色与职责/流程图/裁剪指南/流程绩效指标/支持文件/流程接口描述/修订记录。"(PDF p062)
  summary: |
    流程文件十节结构; 流程图须含活动编码、活动名称、活动内容、角色、输入及输出; 活动名称用动宾词组（动词+名词）表示且应具体唯一（如"评审数据模型"）。配套五类文件: 流程说明文件、规范性文件、操作指导书、模板、检查表。
  tags: [template, process-document, structure]
  task_ids: "[I-T2]"

- id: p41
  title: 制度建设内容输入清单（内部8项+外部3项）
  type: checklist
  source_chapter: 第2章 建章立制 · 2.4.2 内容输入
  source_quote: |
    "内部信息: 战略及数据管理相关目标/制度要求、框架及标准/组织架构、岗位角色及职责/既有制度（含正文、流程、表单）/数据管理及行政相关流程/业务及数据管理术语/数据管理能力成熟度评估结果/日志或其他审计数据。外部信息: 监管要求/行业最佳实践/数据管理专业知识。"(PDF p063)
  summary: |
    智能体"投喂"素材清单: 内部8项+外部3项（DMBOK、DCMM等专业知识）。
  tags: [checklist, inputs, knowledge-feed]
  task_ids: "[I-T2]"

- id: p42
  title: 制度流程规划四视角交叉审视规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.5.1.3 拟定制度流程规划
  source_quote: |
    "通过制度流程层级、数据全生命周期、数据管理专业、数据分类四个视角交叉审视，确定待建设的制度流程，确定优先级，提供最佳建设规划路线（路线图）。"(PDF p064)
  summary: |
    规划完备性检查: 四视角（层级/生命周期/专业域/数据分类）交叉审视防遗漏; 命名严格遵循"管理事项/专业领域+后缀"，制度管全局、办法管执行、流程管操作; 规划完成后明确责任人、优先级、计划发布时间、培训宣贯计划。
  tags: [rule, planning, four-views]
  task_ids: "[I-T2]"

- id: p43
  title: 制度-办法-流程三级体系模板（表2-3）
  type: template
  source_chapter: 第2章 建章立制 · 2.5.1.3 制度流程层级视角
  source_quote: |
    "战略层'定方向'，管理层'定方法'，执行层'定步骤'，分别对应: 制度、办法、流程。"(PDF p064)
  summary: |
    三级体系: 制度(Policy)=企业"宪法"，规定根本原则权责边界，战略层/管理层; 办法(Measure)=针对具体场景的"操作手册"，管理层/执行层，具体性、可操作性、时效性、问题导向; 流程(Process)=完成特定任务的"路径图"，执行层，顺序性、细节性、标准化、可重复。示例: 数据治理管理制度/数据质量管理办法/数据标准发布流程。
  tags: [template, three-tier, policy-system]
  task_ids: "[I-T2]"

- id: p44
  title: 数据生命周期7阶段覆盖审视表（表2-4）
  type: template
  source_chapter: 第2章 建章立制 · 2.5.1.3 数据全生命周期视角
  source_quote: |
    "根据数据管理的全生命周期所包括的7个阶段，审视制度流程规划是否完整覆盖，可借助大模型判定已规划制度流程所属生命周期阶段。"(PDF p064)
  summary: |
    七阶段: 数据规划（KPI设定、风险合规评估、资源预算）/数据采集（授权来源、访问控制与审计、验证分类）/数据存储（热温冷分层、加密备份灾备）/数据处理（清洗、标准化、质量检查、主数据管理）/数据使用与共享（角色访问控制、描述-诊断-预测分析）/数据归档与保留/数据销毁（不可逆移除）。用于制度完备性对账。
  tags: [template, lifecycle, coverage-check]
  task_ids: "[I-T2]"

- id: p45
  title: 制度规划数据分类审视表（表2-6）
  type: template
  source_chapter: 第2章 建章立制 · 2.5.1.3 数据类型视角
  source_quote: |
    "根据数据分类视角，审视制度流程规划对各种数据类型的管理是否完整覆盖，可借助大模型判定已规划制度流程所属的数据分类。"(PDF p066)
  summary: |
    四维分类: 按权属（内部数据/外部数据）、按存储特性（参考数据/主数据/事务数据/报告数据/观测数据/规则数据）、按描述手段（元数据/数据字典）、按结构形态（结构化/半结构化/非结构化）。每类带定义特征（如主数据=核心业务数据、跨流程系统重复使用、高业务价值）。
  tags: [template, data-classification, coverage-check]
  task_ids: "[I-T2]"

- id: p46
  title: 提示词四要素
  type: checklist
  source_chapter: 第2章 建章立制 · 2.5.2.2 提示词设计与内容生成
  source_quote: |
    "(1)明确'任务目标'……(2)提供'约束条件'……(3)给出'参考信息'……(4)规定'输出格式'。优秀的提示词必须清晰、具体、结构化，便于AI理解人类意图。"(PDF p067-068)
  summary: |
    提示词通用结构: ①任务目标（要做什么）②约束条件（按什么标准做: 合规要求、业务边界、禁忌规则）③参考信息（脱敏后的参考材料）④输出格式（结构、格式与篇幅）。
  tags: [checklist, prompt-engineering]
  task_ids: "[I-T2, I-TX]"

- id: p47
  title: 制度生成提示词模板（表2-7）
  type: template
  source_chapter: 第2章 建章立制 · 2.5.2.2 提示词设计与内容生成
  source_quote: |
    "【制度名称】……【编制目的】解决[企业实际问题]，需符合[监管要求]……【核心要求】1.条款需覆盖[关键环节]……【参考材料】[可附上脱敏的历史制度片段、行业参考资料等]"(PDF p068)
  summary: |
    制度生成提示词字段: 制度名称/编制目的（企业实际问题+监管要求）/适用范围（部门/业务场景）/核心要求（覆盖关键环节、引用现有制度、组织职责对齐、避免与现有流程冲突）/参考材料（脱敏片段）。
  tags: [template, prompt, policy-generation]
  task_ids: "[I-T2]"

- id: p48
  title: 提示词工程人机分工原则
  type: principle
  source_chapter: 第2章 建章立制 · 2.5.2.2 提示词设计与内容生成
  source_quote: |
    "提示词设计需要充分体现人机智能协同，应由人工主导编写，智能体精准执行……提示词工程不是控制AI，而是基于AI的能力边界进行合理引导。"(PDF p067)
  summary: |
    提示词由人工主导编写、智能体执行; 定位是基于AI能力边界的合理引导而非控制。
  tags: [principle, prompt-engineering, human-AI]
  task_ids: "[I-T2, I-TX]"

- id: p49
  title: 制度编制人机分工规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.5.2.2 提示词设计与内容生成
  source_quote: |
    "参与制度编制的专业人员要聚焦核心决策环节，从业务适配性维度校验制度条款是否贴合实际数据管理场景; 从流程可行性维度评估制度落地的操作路径是否顺畅……语言精细化打磨、跨流程冲突检查、合规条款映射等重复性、规则性工作，可交由大模型完成。"(PDF p068)
  summary: |
    人: 业务适配性+流程可行性校验（核心决策）; 机: 语言打磨、冲突检查、合规映射（重复规则性工作）。
  tags: [rule, division-of-labor, human-AI]
  task_ids: "[I-T2]"

- id: p50
  title: 制度意见征集与评审流程规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.5.2.3 多轮验证与评审
  source_quote: |
    "意见征集与评审工作应以数据治理办公室为组织主体……同步提供标准化的意见反馈表，并明确反馈截止时限; 由制度牵头部门对收集的反馈意见逐一研判，对合理建议予以全部或部分采纳，对暂不适用的意见需作出详细说明与回应。"(PDF p068)
  summary: |
    流程: 牵头部门征求意见稿→邮件/专题会分发+标准化反馈表+截止时限→逐一研判（采纳/说明回应）→数据治理办公室组织评审会→试运行版或正式版。大模型辅助: 意见结构化分类、合理意见生成修改方案、不采纳意见关联编制依据生成解释。
  tags: [rule, review-process, feedback]
  task_ids: "[I-T2]"

- id: p51
  title: 制度发布规则——委员会审议+红头文件+配套材料
  type: rule
  source_chapter: 第2章 建章立制 · 2.5.2.4 制度流程发布及培训
  source_quote: |
    "需提交数据治理委员会审议确认后，以红头文件形式正式发布。此举一方面明确制度生效日期、适用范围、解释权限等核心要素，另一方面确立制度的法定效力与执行刚性。"(PDF p069)
  summary: |
    发布要件: 数据治理委员会审议→红头文件发布→明确生效日期/适用范围/解释权限; 大模型同步生成发布通知、《编制说明》、常见问题解答; 宣贯培训由治理委员会统筹、牵头部门实施（文化上墙/投屏轮播/专题培训+考核）。
  tags: [rule, publication, training]
  task_ids: "[I-T2]"

- id: p52
  title: 制度运营三层会议机制
  type: checklist
  source_chapter: 第2章 建章立制 · 2.5.3 制度流程运营
  source_quote: |
    "月度数据治理联席会: 由数据治理办公室(DGO)主持……季度数据战略研讨会: 由数据治理委员会牵头……临时专项会议: 针对数据安全事件、合规审计等突发问题，快速组建专项小组。"(PDF p069)
  summary: |
    月度联席会（DGO主持，数据/业务/技术/合规部门参与，通报制度遵从情况）、季度战略研讨会（委员会牵头，调整建设与落地优先级）、临时专项会议（安全事件、合规审计）。
  tags: [checklist, operating-rhythm, meetings]
  task_ids: "[I-T2]"

- id: p53
  title: 数据治理报告体系节奏（月/季/年）
  type: rule
  source_chapter: 第2章 建章立制 · 2.5.3 制度流程运营
  source_quote: |
    "数据质量报告: 按月发布数据完整性、准确性、一致性指标，识别问题数据源与责任部门。数据安全报告: 按季度分析数据访问日志、安全事件趋势……数据价值报告: 按年评估数据资源对业务增长的贡献。"(PDF p069-070)
  summary: |
    常态化报告节奏: 质量月报（完整性/准确性/一致性+问题源与责任部门）、安全季报（访问日志、事件趋势、加密脱敏效果）、价值年报（营销转化率提升、成本降低等贡献）。
  tags: [rule, reporting-cadence, governance-value]
  task_ids: "[I-T2]"

- id: p54
  title: 数据治理激励三件套
  type: checklist
  source_chapter: 第2章 建章立制 · 2.5.3 制度流程运营
  source_quote: |
    "数据治理KPI考核: 将数据质量、安全合规等制度流程的指标纳入部门与个人绩效考核。数据治理创新奖……数据治理培训认证: 要求关键岗位人员通过CDMP或CDGA、CDGP、CDAM等。"(PDF p070)
  summary: |
    激励机制: KPI考核（质量、安全合规指标入绩效）、创新奖（标准制定、工具开发突出贡献）、培训认证（关键岗位持CDMP/CDGA/CDGP/CDAM）。
  tags: [checklist, incentive, certification]
  task_ids: "[I-T2]"

- id: p55
  title: 数据管理角色参考清单（表2-8）
  type: template
  source_chapter: 第2章 建章立制 · 2.6.2 角色参考清单
  source_quote: |
    "通过建章立制明确数据管理中各类角色和组织的职责，表2-8列出了可参考的主要角色名称和核心职责。"(PDF p070)
  summary: |
    约30个角色及核心职责: CDO（数据战略、文化变革、资产价值监督）、数据架构师、数据管家（资产目录、供需协调、使用监控）、数据Owner（使用规则定义、访问审批、使用监督）、数据治理委员会、数据评审小组、数据质量工程师、数据安全工程师、数据隐私官(DPO)、数据伦理官、AI工程师、数据科学家、数据产品经理、数据资产评估师、数据战略规划师、数据中台架构师等。用于组织岗位职责设计对账。
  tags: [template, roles, raci]
  task_ids: "[I-T2]"

- id: p56
  title: 建章立制制度流程参考清单（表2-9）
  type: template
  source_chapter: 第2章 建章立制 · 2.6.3 制度流程参考清单
  source_quote: |
    "通过建章立制交付规划、建设和运营的制度流程清单，建章立制制度流程参考清单见表2-9。"(PDF p071)
  summary: |
    30余项制度流程按"所属知识域/生命周期阶段/数据分类/层级"四列映射: 战略层（数据生命周期管理制度、数据战略规划制度、数据治理制度）; 管理层（数据标准、元数据、数据质量、数据安全、数据资产评估、数据资源目录、成熟度评估、数据服务、模型与算法管理制度等）; 执行层（外部数据管理办法、非结构化数据管理办法、隐私保护/脱敏办法、数据标准发布流程、数据血缘追踪流程、主数据管理流程、数据入湖流程、数据销毁流程、数据API管理流程、数据备份与恢复流程等）。制度体系盘点直接套用。
  tags: [template, policy-inventory, reference-list]
  task_ids: "[I-T2]"

- id: p57
  title: 智能体"人设"提示词模板（表2-10）
  type: template
  source_chapter: 第2章 建章立制 · 2.6.5 提示词模板
  source_quote: |
    "#角色定义 你是组织内的[身份角色]……#任务定义……#回复逻辑 1.需求澄清……4.交互规范: 语言: 严谨专业，避免'可能''大概'等模糊表述，必须引用具体参考框架。"(PDF p073)
  summary: |
    人设提示词结构: 角色定义（身份+经验技能+职责）/任务定义（数据职能活动+制度工作内容）/回复逻辑（需求澄清——未明确概念时请用户澄清; 数据专业分析思路——按DMBOK活动步骤输出; 建章立制分析思路——制度规划→编写→培训运营; 交互规范——语言严谨禁模糊词、敏感数据脱敏格式（手机号138****5678）、兜底话术（超范围问题转介角色））。
  tags: [template, prompt, agent-persona]
  task_ids: "[I-T2, I-TX]"

- id: p58
  title: 工作流系统提示词模板（含安全合规管控，表2-11）
  type: template
  source_chapter: 第2章 建章立制 · 2.6.5 提示词模板
  source_quote: |
    "#任务范围和依据……#工具调用规则……#安全与合规管控 1.敏感信息脱敏……所有脱敏数据需标注'[已脱敏]'，禁止输出完整敏感信息。2.风险拦截机制: 若用户要求[违规行为]，立即终止响应……拦截后需自动记录'请求内容、请求时间、拦截原因'至工作流日志。"(PDF p074-075)
  summary: |
    系统提示词五段结构: ①任务范围和依据（核心任务与边界、合规依据、类型限制）②核心执行规则（如质量五维评估、同步时效核查、权限合规、制度落地规则）③工具调用规则（必须调用工具取数、数据不完整禁止主观推断、失败时输出工具名/原因/建议）④安全与合规管控（脱敏规则+标注、风险拦截+日志留痕、输出约束如整改建议须含责任部门/时限/验收标准/关联条款）⑤异常处理（信息不完整话术补全、重大风险【重大风险提示】标注并优先列紧急措施）。
  tags: [template, prompt, system-prompt, security, red-line]
  task_ids: "[I-T2, I-TX]"

- id: p59
  title: 工作流用户提示词模板（表2-12）
  type: template
  source_chapter: 第2章 建章立制 · 2.6.5 提示词模板
  source_quote: |
    "#执行要求概述……#具体要求……#交付物要求……#补充要求"(PDF p075-076)
  summary: |
    用户提示词四段: 执行要求概述（任务一句话）/具体要求（培训目标、内容重点、高频场景合规指引、常见违规案例）/交付物要求（培训大纲按时长拆分、配套资料清单、10道课后测试题含答案及制度依据）/补充要求（针对历史薄弱点强化）。
  tags: [template, prompt, user-prompt]
  task_ids: "[I-T2]"

- id: p60
  title: 大模型制度场景分场景训练方案
  type: checklist
  source_chapter: 第2章 建章立制 · 2.6.6 训练后的大模型
  source_quote: |
    "先通过'合规数据+内部数据'让模型理解组织的'规矩'，再针对规划、编号、培训、执行的不同需求设计训练方向，最后通过人工审核、反馈闭环确保输出落地。"(PDF p076)
  summary: |
    四场景训练: ①辅助制度规划（需求归因Few-Shot"痛点+制度需求"、合规对标"法规条款+制度映射"、优先级排序"[模块+影响范围+实施难度+合规紧急性]"评分样本）②辅助制度编写（指令微调掌握标准结构、"违规场景+制度条款"负样本防漏洞、"业务场景+条款调整"去通用模板、"模糊表述+规范表述"对照去歧义）③辅助制度培训（"复杂条文+通俗解读"降维、"岗位+内容"定制、问答库Chat Tuning）④辅助执行跟进（"工作流数据+违规标签"违规识别、"执行数据+报告片段"报告自动化、时序数据风险预警）。
  tags: [checklist, model-training, scenario]
  task_ids: "[I-T2]"

- id: p61
  title: 大模型应用六大注意事项
  type: checklist
  source_chapter: 第2章 建章立制 · 2.6.6 核心注意事项
  source_quote: |
    "(1)训练数据要合规、准确、脱敏且与领域匹配; (2)选用大模型时，适用性比通用性更重要; (3)智能工具只是辅助而非替代，重要环节仍需人工审核; (4)模型输出内容需具有可解释性……(6)模型持续迭代，跟随内外部环境变化。"(PDF p077)
  summary: |
    防"数据安全风险、模型输出失控、脱离业务实际"三大风险的6条检查项; 守住"数据安全、合规可控、可解释"三大底线。
  tags: [checklist, llm-governance, risk-control]
  task_ids: "[I-T2, I-TX]"

- id: p62
  title: 通用大模型两大风险及垂直模型选型规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.8.1 大模型
  source_quote: |
    "一是保密管理风险……可能存在数据外泄、被模型记忆与复用的隐患。二是大模型的幻觉风险……可能会生成虚构的法规条款等看似合理但与事实不符的内容，若直接采纳，将导致制度内容失真。"(PDF p079)
  summary: |
    通用大模型（GPT/Claude/豆包/文心/通义）用于制度须管控保密与幻觉风险，输出需二次调优; 垂直领域大模型私密性强（私有数据训练）、场景适配度高、幻觉率低，但造价高、需算力与标注能力，适合有规模化制度管理需求的企业。
  tags: [rule, llm-selection, hallucination, confidentiality]
  task_ids: "[I-T2]"

- id: p63
  title: RPA适用边界与安全规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.8.4 RPA
  source_quote: |
    "RPA只适合处理'规则明确、流程稳定'的工作……当制度条款存在模糊表述（如'时间较长'）时，应先梳理并明确制度条款规则，再利用RPA。"(PDF p083)
  summary: |
    RPA前置条件: 规则明确+流程稳定; 模糊条款先明晰化再RPA化; 涉敏感数据须预设读写权限并定期审计RPA操作日志，防泄露与误操作。
  tags: [rule, RPA, applicability]
  task_ids: "[I-T2]"

- id: p64
  title: 制度流程建设平均周期公式
  type: calculation
  source_chapter: 第2章 建章立制 · 2.9.1 效率提升
  source_quote: |
    "制度流程建设平均周期=Σ每个制度（发布日期-起草开始日期）/已发布制度流程总个数"(PDF p083)
  summary: |
    建章立制效率类指标: 端到端建设周期均值，用于智能化前后对比。
  inputs: "[每个制度的发布日期, 起草开始日期, 已发布制度流程总个数]"
  formula: "制度流程建设平均周期=Σ(发布日期-起草开始日期)/已发布制度流程总个数"
  units: 天(日期差)
  output: 制度流程建设平均周期
  missing_conditions: 未明确是否剔除废止制度、试运行期是否计入。
  tags: [calculation, efficiency, policy-metrics]
  task_ids: "[I-T2]"

- id: p65
  title: 制度引用次数与流程线上化数量指标
  type: calculation
  source_chapter: 第2章 建章立制 · 2.9.2 制度流程质量提升
  source_quote: |
    "被上下游制度引用次数=Σ当前制度被其他制度流程引用的次数; 流程线上化数量=Σ流程被IT落地的个数等"(PDF p083)
  summary: |
    制度质量类指标: 引用次数衡量制度复用价值; 线上化数量衡量流程IT落地程度。
  inputs: "[当前制度被其他制度流程引用的次数, 流程被IT落地个数]"
  formula: "被上下游制度引用次数=Σ当前制度被其他制度流程引用的次数; 流程线上化数量=Σ流程被IT落地的个数"
  units: 次/个
  output: 制度复用度与流程线上化程度
  missing_conditions: 引用计数是否含版本迭代重复引用未定义。
  tags: [calculation, quality, policy-metrics]
  task_ids: "[I-T2]"

- id: p66
  title: 流程运营成本公式
  type: calculation
  source_chapter: 第2章 建章立制 · 2.9.3 成本降低
  source_quote: |
    "流程运营成本=Σ(单个流程指标加工周期)×单位时间成本"(PDF p083)
  summary: |
    成本类指标: 各流程指标加工周期之和乘以单位时间成本，突出人员替代程度。
  inputs: "[单个流程指标加工周期, 单位时间成本]"
  formula: "流程运营成本=Σ(单个流程指标加工周期)×单位时间成本"
  units: 元(周期×单位时间成本)
  output: 流程运营成本
  missing_conditions: 单位时间成本的口径（人力/算力/许可）原文未细分; OCR原文疑有噪声。
  tags: [calculation, cost, policy-metrics]
  task_ids: "[I-T2]"

- id: p67
  title: 智能体制度评审评分模型（权重+评分带）
  type: calculation
  source_chapter: 第2章 建章立制 · 2.10.3 基于智能体的制度流程评审
  source_quote: |
    "权重分配: 合规性40%（致命缺陷一票否决）、可执行性30%、动态更新性15%、业务适配性15%。评分规则（满分100分）: 完全符合（90-100分）……部分符合（60-89分）……不符合（0-59分）。"(PDF p086)
  summary: |
    制度评审量化模型: 四维权重（合规40+可执行30+更新15+适配15），合规致命缺陷一票否决; 三档评分带: 90-100可直接落地、60-89核心达标缺操作细则、0-59遗漏关键条款或与法规冲突。输出结构化报告=总体得分+缺陷清单（关联数据生命周期、知识图谱展示缺陷与法规关联）+整改建议（含修订示例）。
  inputs: "[合规性得分, 可执行性得分, 动态更新性得分, 业务适配性得分]"
  formula: "总分=合规性×40%+可执行性×30%+动态更新性×15%+业务适配性×15%; 合规致命缺陷一票否决"
  units: 分(满分100)
  output: 制度评审总分与等级（完全符合/部分符合/不符合）
  missing_conditions: 各维度子项打分标准原文未给出，需结合评审要点表; 可接入行业违规案例库半监督迭代评分维度。
  tags: [calculation, scoring-model, review]
  task_ids: "[I-T2]"

- id: p68
  title: 智能体开发四步法
  type: checklist
  source_chapter: 第2章 建章立制 · 2.8.2 智能体
  source_quote: |
    "(1)场景拆分: 明确'要解决什么问题'……(2)能力配置: 明确'用什么工具做什么'……(3)流程编排: 明确'怎么做'……(4)迭代优化: 明确'怎么做得更好'。"(PDF p080-081)
  summary: |
    智能体开发通用四步: 场景拆分（拆解可落地子任务）→能力配置（每子任务匹配大模型/插件，避免能力冗余或缺失）→流程编排（顺序逻辑、触发条件、规则定义、人机协同点四要素）→迭代优化（漏检率高补数据库、流转卡顿调触发条件、操作复杂优化交互提示）。
  tags: [checklist, agent-development]
  task_ids: "[I-T2, I-TX]"

- id: p69
  title: SIPOC流程梳理七步法
  type: checklist
  source_chapter: 第2章 建章立制 · 2.7.1 SIPOC模型
  source_quote: |
    "(1)识别流程的客户……(2)识别流程目的……(3)识别业务边界……(4)识别关键业务活动、评审点及决策点。(5)识别业务关键规则和模板。(6)识别流程绩效指标。(7)识别支撑流程/制度、支撑组织和支撑IT。"(PDF p078)
  summary: |
    供应商-输入-流程-输出-客户五要素展开为七步梳理法; 用于制度流程规划与改进的标准化入手路径。
  tags: [checklist, SIPOC, process]
  task_ids: "[I-T2, I-TX]"

- id: p70
  title: 文档生命周期五阶段管理要点
  type: checklist
  source_chapter: 第2章 建章立制 · 2.7.2 文档生命周期管理
  source_quote: |
    "包含文档的生成、流转、存储、利用、销毁五个阶段。制度作为文档的一类，需参照文档生命周期的管理方法，为每个阶段设定明确的管理目标、关键动作和技术支撑。"(PDF p078-079)
  summary: |
    生成（无遗漏收集纸质/电子原件）→流转（分类体系+元数据+标签规范化加工）→存储（按分类逻辑定位存放防无序堆放）→利用（智能检索与智能推送）→销毁（废止及超期自动进入销毁流程并记录归档）。
  tags: [checklist, document-lifecycle]
  task_ids: "[I-T2]"

- id: p71
  title: 制度与知识评价三维度体系
  type: checklist
  source_chapter: 第2章 建章立制 · 2.8.3 制度和知识评价体系
  source_quote: |
    "制度与知识评价体系需围绕合规性、适用性、完整性三大核心维度构建评价逻辑，形成全场景覆盖的评估机制。"(PDF p082)
  summary: |
    合规性（法规变化时核查匹配度、偏差标记风险等级提示更新）、适用性（查询频次、执行反馈、满意度→识别沉睡制度、问题条款、断档流程）、完整性（对照DCMM/DMBOK检查核心场景覆盖、生成补充建议，确保无管理盲区）。
  tags: [checklist, evaluation, policy-quality]
  task_ids: "[I-T2]"

- id: p72
  title: 制度增删改运营触发条件
  type: checklist
  source_chapter: 第2章 建章立制 · 2.6.7 制度运营方案
  source_quote: |
    "(1)新增制度或流程: 当外部法律法规或监管要求增加全新要求时……当内部因监管要求或业务变化，新增数据管理战略、战术……(2)更新制度或流程。(3)废止制度或流程。(4)业务流程指标运营。"(PDF p077-078)
  summary: |
    运营触发: 新增（外部新规/内部新战略战术或新管理领域）、更新、废止; 业务流程指标运营示例: 数据模型发布流程的物理模型落标率、指标标准发布流程的定义规范程度与审批时效。
  tags: [checklist, policy-operations, triggers]
  task_ids: "[I-T2]"

- id: p73
  title: 智能推荐试点选择与"AI预警+人工复核"闭环
  type: rule
  source_chapter: 第2章 建章立制 · 2.10.2 制度流程智能化推荐
  source_quote: |
    "优先选择数据量大、合规风险高的场景试行（如个人信息保护相关），通过'智能推荐—人工评价—模型迭代'循环优化精准度，同步建立异议申诉通道……采用'AI预警+人工复核'模式，避免因智能自动优化引发合规风险。"(PDF p085-086)
  summary: |
    智能化制度推荐落地规则: 试点选数据量大+合规风险高场景; 运行靠"智能推荐-人工评价-模型迭代"循环+异议申诉通道; 安全兜底为AI预警+人工复核，推荐引擎数据须脱敏并嵌入操作日志审计。
  tags: [rule, pilot, human-in-the-loop]
  task_ids: "[I-T2, I-TX]"

- id: p74
  title: 审批与迭代节点区块链存证规则
  type: rule
  source_chapter: 第2章 建章立制 · 2.10.1/2.10.2
  source_quote: |
    "采用区块链技术存证审批记录，确保不可改、易追溯。……为保证制度修改可追溯、符合审计要求，使用区块链技术存证迭代节点。"(PDF p084-085)
  summary: |
    制度审批记录与修订迭代节点用区块链存证，满足不可篡改与审计追溯要求。
  tags: [rule, blockchain, audit-trail]
  task_ids: "[I-T2]"

- id: p75
  title: 建章立制智能体职责边界
  type: rule
  source_chapter: 第2章 建章立制 · 2.6.1 建章立制智能体
  source_quote: |
    "它并非替代人工决策，而是通过自动化处理重复性工作、智能化分析复杂信息、场景化生成制度内容，提升数据制度建设……是建章立制智能化的技术载体。"(PDF p070)
  summary: |
    智能体定位: 替代起草、合规校验、信息检索等重复性工作+生成培训材料/考核试卷+智能问答降门槛; 决策权保留于人。
  tags: [rule, agent-scope, human-AI]
  task_ids: "[I-T2]"
```

## 第3章 数据标准智能化 (I-T3)

```yaml
- id: p76
  title: 数据标准三属性定义框架
  type: template
  source_chapter: 第3章 数据标准 · 3.2.1 数据标准定义与核心构成
  source_quote: |
    "本章节的数据标准是从元数据管理视角制定的标准，具体可细化为业务属性、技术属性和管理属性三个维度。"(PDF p089)
  summary: |
    标准条目强制三维度: 业务属性（业务定义、业务规则、值域/代码集，如客户状态取值{潜在,活跃,沉默,流失}）、技术属性（数据类型、格式、长度精度，如CHAR(11)、YYYY-MM-DD）、管理属性（标准版本、制定者、状态、生效日期）。标准分类: 基础类（数据元标准、参考数据标准、业务术语）与指标类（指标数据标准: 指标编号、名称、分类、主题）。
  tags: [template, data-standard, three-attributes]
  task_ids: "[I-T3]"

- id: p77
  title: 数据标准-数据质量-元数据"规范-度量-描述"三角关系
  type: principle
  source_chapter: 第3章 数据标准 · 3.2.2 数据标准、数据质量与元数据的关系
  source_quote: |
    "数据标准是'规范': 定义了数据'应该是什么样'……数据质量是'度量': 用以衡量数据'是否符合标准'……元数据是'描述': 是关于数据的数据。"(PDF p090)
  summary: |
    三者关系定式: 标准=规范（如性别值域{男,女,未知}）、质量=度量（依标准制定校验规则并执行得结果，如检查"M""F"非标值算合规率）、元数据=描述（标准本身及落标率都是管理型元数据）。用于避免概念混淆、界定管理职责。
  tags: [principle, concept-relation, standard-quality-metadata]
  task_ids: "[I-T3]"

- id: p78
  title: 业务驱动原则（数据标准）
  type: principle
  source_chapter: 第3章 数据标准 · 3.4.2 原则
  source_quote: |
    "智能化建设应服务于业务需求，优先解决影响业务效率、数据质量和合规风险的关键标准问题……避免'为智能化而智能化'。"(PDF p093)
  summary: |
    标准设计、优先级排序和成效评估均以业务价值为导向。
  tags: [principle, business-driven, data-standard]
  task_ids: "[I-T3]"

- id: p79
  title: 智能引导原则——从人工查找到智能推荐
  type: principle
  source_chapter: 第3章 数据标准 · 3.4.2 原则
  source_quote: |
    "利用智能化技术为标准制定、推荐、校验、监控等环节提供主动引导与辅助决策，降低标准管理的专业门槛，使标准管理从'人工查找'转向'智能推荐'，从'事后检查'转向'事前提示'。"(PDF p093)
  summary: |
    两个转向: 人工查找→智能推荐、事后检查→事前提示，是数据标准智能化的核心姿态。
  tags: [principle, intelligent-guidance, shift]
  task_ids: "[I-T3]"

- id: p80
  title: 人机协同原则（数据标准）——机器执行、人工决策
  type: principle
  source_chapter: 第3章 数据标准 · 3.4.2 原则
  source_quote: |
    "构建'机器辅助执行、人工聚焦决策'的协同模式。机器负责重复性、规则明确的任务（如格式校验、差异扫描），人工负责复杂判断、例外处理和策略制定，确保标准的权威性与灵活性。"(PDF p093)
  summary: |
    人机分工边界: 机器=重复+规则明确; 人=复杂判断+例外处理+策略制定。
  tags: [principle, human-AI, division-of-labor]
  task_ids: "[I-T3]"

- id: p81
  title: 闭环持续优化原则——标准全生命周期闭环
  type: principle
  source_chapter: 第3章 数据标准 · 3.4.2 原则
  source_quote: |
    "建立'制定—发布—应用—监控—反馈—修订'的闭环机制。通过常态化监控标准落标情况，结合业务变化和用户反馈，持续迭代标准内容、推荐模型及校验规则。"(PDF p093)
  summary: |
    六环节闭环: 制定→发布→应用→监控→反馈→修订; 迭代对象含标准内容、推荐模型、校验规则三者。
  tags: [principle, closed-loop, continuous-improvement]
  task_ids: "[I-T3]"

- id: p82
  title: 数据标准智能化输入材料分类清单
  type: checklist
  source_chapter: 第3章 数据标准 · 3.5 输入
  source_quote: |
    "输入来源涵盖外部标准、内部资产等。"(PDF p094)
  summary: |
    外部: ①国家/行业/国际标准（骨架，结构化解析入知识库）②同业参考标准库（监管合规要求如数据安全法/GDPR/BCBS 239、领先组织实践、开放数据模型如金融IBM BDW、电信SID）。内部: ①现有系统设计文件（数据字典、DDL/ERwin/PowerDesigner模型、逻辑模型、物理模型）②内部规章制度（治理总纲、专项制度、历史标准文档、业务合规流程）③元数据三类（业务/技术/操作元数据）④标准组件与构词逻辑（业务术语表、命名规则、标准代码集如ISO 3166/GB/T 2261.1/ISO 4217、数据元标准）。
  tags: [checklist, inputs, data-standard]
  task_ids: "[I-T3]"

- id: p83
  title: 输入材料质量管理三机制
  type: rule
  source_chapter: 第3章 数据标准 · 3.5.3 管理要点
  source_quote: |
    "质量保障。所有输入材料需经过质量检核，确保其准确性、完整性与时效性……版本控制……跨部门协同。业务、技术、合规等多方共同参与输入材料的收集与确认。"(PDF p096)
  summary: |
    输入治理三机制: 质量保障（定质量标准+验收流程）、版本控制（变更历史可追溯）、跨部门协同（多方参与收集确认）。
  tags: [rule, input-quality, governance]
  task_ids: "[I-T3]"

- id: p84
  title: 可衡量阶段性目标设定规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.1 现状评估与规划制定
  source_quote: |
    "设定数据标准智能化项目的总体目标与可衡量的阶段性目标，如'在6个月内，完成核心客户、产品、订单主数据的标准统一，落标率达到90%'。"(PDF p097)
  summary: |
    目标须可衡量: 期限+范围（核心实体）+量化指标（落标率90%）; 目标源于内部现状与外部要求、业务需求的差距分析。
  tags: [rule, goal-setting, measurable]
  task_ids: "[I-T3]"

- id: p85
  title: 数据标准文档模板强制字段
  type: template
  source_chapter: 第3章 数据标准 · 3.6.1 设计数据标准框架
  source_quote: |
    "模板应强制包含业务属性、技术属性、管理属性、值域规则、示例、与外部标准的映射关系等结构化字段，确保标准内容完整、格式统一。"(PDF p097)
  summary: |
    标准化文档模板六强制字段: 业务属性、技术属性、管理属性、值域规则、示例、外部标准映射关系。
  tags: [template, standard-document, mandatory-fields]
  task_ids: "[I-T3]"

- id: p86
  title: "路线图原则: 急用先行、由点及面"
  type: principle
  source_chapter: 第3章 数据标准 · 3.6.1 制定实施路线图
  source_quote: |
    "总体路线图应遵循'急用先行、由点及面'的原则，合理界定项目初期试点验证的范围以快速显现价值。"(PDF p097)
  summary: |
    实施排序原则: 急用先行（高价值高痛点优先）、由点及面（试点域验证后横向复制）; 同时预设计反馈渠道、定期复审机制（如每季度回流复审）及变更触发条件。
  tags: [principle, roadmap, prioritization]
  task_ids: "[I-T3]"

- id: p87
  title: 同业标准引用与内化三步法
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.2 数据标准制定
  source_quote: |
    "可直接采纳: 基础通用标准，如国家代码、货币代码、日期格式等。可适配修改: 业务含义相同但命名或粒度略有差异的标准……需自主定义: 组织特有的业务数据。"(PDF p098)
  summary: |
    三步: ①明确外部可引用来源（多来源时择优; 均无则自定义并备案说明）②内化为组织标准（保留核心框架+融入组织逻辑）③三类处理: 直接采纳（基础通用）/适配修改（同义异名如CustomerID与CustNo统一）/自主定义（组织特有）。
  tags: [rule, standard-adoption, referencing]
  task_ids: "[I-T3]"

- id: p88
  title: 数据标准双维评审规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.2 数据标准评审与迭代确认
  source_quote: |
    "(1)业务适用性评审……确保标准'能用、好用'。(2)技术可行性评估……避免出现'技术悬空'标准。"(PDF p099)
  summary: |
    双维评审: 业务侧（Data Owner评业务定义、枚举值、计算口径的准确实用）+技术侧（架构师/开发负责人评技术栈可落地性）; 多轮"修订-再评审"循环至共识; 终审提交数据治理委员会赋予管理权威。
  tags: [rule, review, dual-dimension]
  task_ids: "[I-T3]"

- id: p89
  title: 数据标准发布生效管理规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.2 数据标准发布与生效管理
  source_quote: |
    "经终审批准的标准，在数据标准管理平台中固化为特定版本，设置其生效日期，并正式发布……需明确该标准在业务流程及系统开发生命周期中的强制执行点。"(PDF p099)
  summary: |
    发布四要件: 版本固化、生效日期设置、干系人公告通知、明确强制执行点（需求设计/开发/集成环节），使标准从"文档"转为"有效规则"。
  tags: [rule, publication, enforcement-points]
  task_ids: "[I-T3]"

- id: p90
  title: 标准冲突修复分层处理策略
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.7 标准冲突检测与自动修复
  source_quote: |
    "对规则明确、逻辑简单的冲突（如格式转换）执行自动修复; 对复杂冲突（如语义歧义）提供修复建议，由专家确认后执行; 对特殊历史遗留问题，建立例外审批流程。"(PDF p102)
  summary: |
    三层修复: 自动修复（规则明确）/建议+专家确认（复杂如语义歧义）/例外审批（历史遗留）。修复后须业务+技术双验证并制定历史数据迁移方案。
  tags: [rule, conflict-resolution, tiered-handling]
  task_ids: "[I-T3]"

- id: p91
  title: 增量数据标准刚性管控——不合规阻断发布
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.8 增量数据标准管控
  source_quote: |
    "在CICD流水线中嵌入标准校验插件对SQL脚本、数据管道进行自动校验，不合规则阻断发布; 在数据集成流程中设置标准校验规则，对流入数据平台的数据进行实时质量把关。"(PDF p102)
  summary: |
    刚性落地规则: 标准校验点嵌入需求→设计→开发→上线全流程; IDE/建模工具实时提示; CI/CD校验不合规即阻断发布; 数据集成入口实时把关。"设计即合规"左移管控。
  tags: [rule, enforcement, CI/CD, quality-gate]
  task_ids: "[I-T3]"

- id: p92
  title: 数据标准知识图谱构建规范
  type: rule
  source_chapter: 第3章 数据标准 · 3.6.5 构建组织级数据标准知识库和知识图谱
  source_quote: |
    "定义'数据标准''业务术语''系统''字段'等核心实体类型及其关系（如'遵循''属于''来源自'）……并利用图数据库进行存储与计算。"(PDF p101)
  summary: |
    图谱规范: 核心实体（标准/术语/系统/字段/责任部门）+关系（遵循/属于/来源自/负责）三元组; 必须与元数据知识图谱（第6章）、数据资产目录（第12章）关联融合为企业统一"数据语义网络"，支撑确权、语义对齐、影响分析。
  tags: [rule, knowledge-graph, semantic-network]
  task_ids: "[I-T3, I-TX]"

- id: p93
  title: 标准智能模型服务化集成四途径
  type: checklist
  source_chapter: 第3章 数据标准 · 3.6.6 训练数据标准智能模型
  source_quote: |
    "集成至数据建模工具……集成至数据开发平台或CICD流水线……集成至数据资产门户或办公协同软件……作为元数据管理的增强引擎。"(PDF p101)
  summary: |
    模型封装为API/插件接入四场景: ①建模工具（新建表/字段时上下文推荐标准）②开发平台/CI-CD（提交时校验命名格式规范）③资产门户/协同软件（自然语言标准问答）④元数据管理（智能补全与语义标签推荐）。实现"人找标准"→"标准找人"。
  tags: [checklist, model-integration, service]
  task_ids: "[I-T3]"

- id: p94
  title: 标准制定平均周期与时间效率提升率公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.1 数据标准制定效率提升程度
  source_quote: |
    "标准制定平均周期=Σ(单个标准发布日期-单个标准需求提出日期)/评估期间发布的标准总数; 提升率=（应用前平均制定周期-应用后平均制定周期）/应用前平均制定周期×100%"(PDF p109)
  summary: |
    时间效率指标: 从需求提出到发布的平均天数及智能化前后提升率; 数据来源为标准管理系统需求提报记录、评审节点日志、发布时间戳。
  inputs: "[单个标准发布日期, 单个标准需求提出日期, 评估期间发布的标准总数]"
  formula: "标准制定平均周期=Σ(发布日期-需求提出日期)/发布的标准总数; 制定时间效率提升率=(应用前平均制定周期-应用后平均制定周期)/应用前平均制定周期×100%"
  units: 天; 提升率%
  output: 标准制定平均周期、时间效率提升率
  missing_conditions: 需组织提供标准管理系统或历史流程台账; 未定义剔除异常值规则。
  tags: [calculation, efficiency, standard-metrics]
  task_ids: "[I-T3]"

- id: p95
  title: 标准修订时效与提升率公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.1 数据标准制定效率提升程度
  source_quote: |
    "平均修订时效=Σ(修订版发布日期-修订版需求提出日期)/评估期间修订的标准总数"(PDF p109)
  summary: |
    从修订需求提出到修订版发布的平均时间，反映标准对业务变化的适应性; 适用于监管政策调整、业务模式创新场景; 提升率同前后对比公式。
  inputs: "[修订版发布日期, 修订版需求提出日期, 评估期间修订的标准总数]"
  formula: "平均修订时效=Σ(修订版发布日期-修订版需求提出日期)/评估期间修订的标准总数; 提升率=(前-后)/前×100%"
  units: 天; %
  output: 标准修订时效、修订效率提升率
  missing_conditions: 同p94。
  tags: [calculation, efficiency, revision]
  task_ids: "[I-T3]"

- id: p96
  title: 标准制定资源效能公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.1 资源效能指标
  source_quote: |
    "资源效能=评估期间制定的标准总数/(内外部人力成本+工具费用+咨询费)……内外部人力成本=内部人力总工时×内部人均工时成本+外部人力总工时×外部人均工时成本"(PDF p110)
  summary: |
    投入产出比: 每万元资源产出的标准数量。
  inputs: "[标准总数, 内部人力总工时, 内部人均工时成本, 外部人力总工时, 外部人均工时成本, 工具费用, 咨询费]"
  formula: "资源效能=评估期间制定的标准总数/(内外部人力成本+工具费用+咨询费); 内外部人力成本=内部总工时×内部人均工时成本+外部总工时×外部人均工时成本"
  units: 条/万元
  output: 资源效能值
  missing_conditions: 工具费用是否摊销、咨询费口径未明确。
  tags: [calculation, resource-efficiency]
  task_ids: "[I-T3]"

- id: p97
  title: 数据标准一致性（跨系统符合率）公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.2 数据标准质量情况
  source_quote: |
    "符合率=符合标准的系统/涉及该标准的系统总数×100%; 提升率=（应用后标准符合率-应用前标准符合率）/应用前标准符合率×100%"(PDF p110)
  summary: |
    一致性=跨部门或系统使用同一标准的符合率（如客户ID编码规则遵从率）; 数据来源: 系统配置核查报告、标准遵从性检查工具。
  inputs: "[符合标准的系统数, 涉及该标准的系统总数]"
  formula: "标准一致性符合率=符合标准的系统/涉及该标准的系统总数×100%"
  units: "%"
  output: 标准一致性符合率及提升率
  missing_conditions: 符合判定的粒度（全量字段或关键字段）未定义。
  tags: [calculation, consistency]
  task_ids: "[I-T3]"

- id: p98
  title: 数据标准准确性与覆盖率口径
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.2 数据标准质量情况
  source_quote: |
    "准确性……无量化公式，以'符合/不符合'统计占比……覆盖率=覆盖'客户、账户、产品、交易'等核心数据域的标准数量/核心数据域应建标准总数×100%"(PDF p110)
  summary: |
    准确性=标准定义与业务实际的匹配度（评审100条吻合92条→92%）; 覆盖率=已发布标准覆盖核心数据域比例，数据来源为核心数据域清单、已发布标准台账。
  inputs: "[评审标准条数, 吻合条数, 覆盖核心数据域的标准数量, 核心数据域应建标准总数]"
  formula: "准确性=吻合条数/评审条数×100%（定性统计）; 覆盖率=覆盖核心数据域的标准数量/核心数据域应建标准总数×100%"
  units: "%"
  output: 标准准确性、标准覆盖率
  missing_conditions: 准确性无连续量化公式，依赖业务评审与监管合规校验确认。
  tags: [calculation, accuracy, coverage]
  task_ids: "[I-T3]"

- id: p99
  title: 存量数据标准化率与自动匹配率公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.3 数据标准化率提升情况
  source_quote: |
    "存量数据标准化率=符合已发布标准的存量数据记录数/存量数据总记录数×100%; 自动匹配率=智能化技术自动匹配成功的数据集记录数/需匹配数据标准的数据集总记录数×100%"(PDF p111)
  summary: |
    标准化率衡量存量适配程度; 自动匹配率衡量系统智能匹配能力（语义识别、规则匹配），适用于新增录入与存量清洗场景; 数据来源: 质量监控平台、ETL工具日志、标准化处理台账。
  inputs: "[符合标准的存量记录数, 存量总记录数, 自动匹配成功记录数, 需匹配总记录数]"
  formula: "存量数据标准化率=符合已发布标准的存量数据记录数/存量数据总记录数×100%; 自动匹配率=自动匹配成功记录数/需匹配总记录数×100%"
  units: "%"
  output: 存量标准化率、自动匹配率
  missing_conditions: 记录数与字段级合规的折算关系未定义。
  tags: [calculation, standardization-rate]
  task_ids: "[I-T3]"

- id: p100
  title: 冲突检测与冲突修复准确率公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.4 冲突检测与修复的准确率
  source_quote: |
    "冲突检测的准确率=正确检测的冲突数量/(正确检测的冲突数量+误检冲突数量)×100%……冲突修复的准确率=修复后符合数据标准要求的冲突数量/已采用智能化技术方案修复的冲突总数量×100%"(PDF p111)
  summary: |
    检测准确率排除误检（分母不含漏检，漏检需单独统计漏检率）; 修复准确率以修复后符合标准为判定; 数据来源: 冲突检测工具日志、人工复核记录、修复后校验报告。
  inputs: "[正确检测的冲突数量, 误检冲突数量, 修复后符合标准的冲突数量, 已修复冲突总数量]"
  formula: "检测准确率=正确检测/(正确检测+误检)×100%; 修复准确率=修复后符合标准数/已修复总数×100%"
  units: "%"
  output: 冲突检测准确率、冲突修复准确率
  missing_conditions: 漏检冲突单独统计冲突漏检率，本指标不含漏检——两指标口径需区分。
  tags: [calculation, conflict-accuracy]
  task_ids: "[I-T3]"

- id: p101
  title: 推荐结果采用率公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.5 推荐结果的采用率
  source_quote: |
    "推荐结果的采用率=采纳推荐结果的任务次数/输出推荐结果的总任务次数×100%。例如，智能化工具为50项标准制定提供参考模板推荐，其中38项被采纳，则采用率为76%。"(PDF p112)
  summary: |
    衡量智能推荐实用价值; 审批记录须标注"是否采纳智能推荐结果"。
  inputs: "[采纳推荐结果的任务次数, 输出推荐结果的总任务次数]"
  formula: "采用率=采纳推荐结果的任务次数/输出推荐结果的总任务次数×100%"
  units: "%"
  output: 推荐结果采用率
  missing_conditions: 部分采纳如何计数未定义。
  tags: [calculation, adoption-rate]
  task_ids: "[I-T3]"

- id: p102
  title: 人工依赖程度下降比例公式
  type: calculation
  source_chapter: 第3章 数据标准 · 3.10.6 人工依赖程度下降比例
  source_quote: |
    "人工依赖程度下降比例=（智能化技术应用前平均人工工时-智能化技术应用后平均人工工时）/智能化技术应用前平均人工工时×100%。例如……应用前需80人时，应用后需32人时，则下降比例=60%。"(PDF p112)
  summary: |
    同等工作量下人工工时降幅; 数据来源: 人力资源工时统计系统、任务分配记录; 评估降本增效目标实现程度。
  inputs: "[应用前平均人工工时, 应用后平均人工工时]"
  formula: "下降比例=(应用前平均人工工时-应用后平均人工工时)/应用前平均人工工时×100%"
  units: "%"
  output: 人工依赖下降比例
  missing_conditions: 须为同等工作量口径（如每月100项对齐任务）。
  tags: [calculation, labor-reduction]
  task_ids: "[I-T3]"

- id: p103
  title: 数据标准智能化四阶段实施路径与交付物
  type: template
  source_chapter: "第3章 数据标准 · 3.11.1 实施路径: 四阶段演进路线"
  source_quote: |
    "建议组织采用'评估规划、试点验证、全面推广、持续运营'的四阶段模型。该模型遵循'价值驱动、统筹规划、分步实施、持续演进'的原则。"(PDF p113)
  summary: |
    四阶段及判定标准: ①准备与评估——现状诊断、锚定2-3个高价值场景、蓝图设计、跨部门项目组; 交付《现状评估与需求分析报告》《蓝图与实施路线图》《项目章程》②试点验证——平台选型部署、知识库雏形、关键活动验证、价值初步度量; 交付《试点成果(含知识库)》《平台验证与选型报告》《价值度量报告》③全面推广——横向复制到其他数据域、纵向嵌入数据价值链"设计即合规"、运营制度化(发布《数据标准管理办法》)、纳入绩效考核; 交付组织级知识库与图谱、智能管理平台、管理办法④持续运营——监控闭环、模型与知识库迭代、每半年/年度体系审计; 交付季度/年度运营报告、模型迭代记录、年度评审报告。
  tags: [template, four-stage, implementation-path]
  task_ids: "[I-T3, I-TX]"

- id: p104
  title: 数据标准智能化组织三层保障
  type: template
  source_chapter: 第3章 数据标准 · 3.11.2 组织保障与协同机制
  source_quote: |
    "(1)决策层(数据治理委员会): 负责审批数据标准战略、蓝图及重大投资，仲裁跨部门争议。(2)管理层(数据管理办公室/首席数据官办公室)……(3)执行层……"(PDF p115)
  summary: |
    决策层: 治理委员会（审批战略蓝图投资、仲裁争议）; 管理层: 数据标准负责人（体系规划运营）+数据架构师（框架设计与系统集成）; 执行层: 数据管家（业务所有者，定义术语、确认规则、验收质量）+标准管理员（平台运营发布推广培训）+算法工程师/数据科学家（模型训练微调）+开发运维（落地标准）。
  tags: [template, organization, roles]
  task_ids: "[I-T3]"

- id: p105
  title: 技术实施关键考量清单
  type: checklist
  source_chapter: 第3章 数据标准 · 3.11.3 技术实施关键考量
  source_quote: |
    "避免工具孤岛……云原生与开放性……'大模型+知识图谱'双引擎……分阶段构建知识库: 先聚焦核心数据域构建高质量、结构化的'小知识库'，再逐步扩展，避免一开始就追求大而全导致质量失控。"(PDF p115-116)
  summary: |
    六考量: ①选型优先与现有数据目录/元数据/质量/建模工具集成（防工具孤岛）②云原生+开放API③大模型+知识图谱双引擎④高质量输入是智能模型学习前提⑤知识库先小而精再扩展⑥人机边界明确+AI输出必须有人工确认/驳回流程且反馈作训练数据。
  tags: [checklist, technical-considerations]
  task_ids: "[I-T3, I-TX]"

- id: p106
  title: 变革管理与文化推广四措施
  type: checklist
  source_chapter: 第3章 数据标准 · 3.11.4 变革管理与文化推广
  source_quote: |
    "1.沟通与宣贯……2.培训与赋能: 开展分层培训……3.激励与考核: 将数据标准遵循情况纳入相关团队和个人的绩效考核，并与数据质量考核、项目上线门槛等挂钩。4.树立标杆。"(PDF p116)
  summary: |
    四措施: 分受众沟通价值（业务"找数更准"、开发"减少重复沟通"）、分层培训（管理者概念价值/专员技能）、激励考核（遵循情况入绩效+上线门槛挂钩）、树立标杆（宣传试点成功故事）。
  tags: [checklist, change-management]
  task_ids: "[I-T3, I-TX]"

- id: p107
  title: 数据标准智能化关键成功要素
  type: checklist
  source_chapter: 第3章 数据标准 · 3.11.6 关键成功要素
  source_quote: |
    "1.高层支持与资源保障……2.业务深度参与: 必须建立业务部门深度参与的机制，避免'IT主导、业务旁观'的误区。3.技术与管理融合……实现'治理即服务'。4.持续运营与迭代。"(PDF p117)
  summary: |
    四要素: 高层支持+预算人力保障并纳入数字化战略、业务深度参与（防IT主导业务旁观）、技术嵌入制度流程（治理即服务，工具不替代管理流程）、常态化监控反馈优化（非一次性项目）。
  tags: [checklist, success-factors]
  task_ids: "[I-T3]"

- id: p108
  title: PDCA在数据标准域的应用
  type: checklist
  source_chapter: 第3章 数据标准 · 3.9.1 PDCA方法
  source_quote: |
    "规划(Plan): 基于业务需求与现有标准体系的评估结果，制定年度数据标准优化计划……执行(Do)……检查(Check)……改进(Act): 针对检查发现的问题，分析根本原因……将改进成果固化到知识库和规则库中。"(PDF p108)
  summary: |
    P: 年度优化计划，优先对业务影响大、质量问题突出的数据域; D: 制定/存量标准化/增量管控，保留人工确认决策节点; C: 定期采集覆盖率、落标率、冲突修复率对比目标; A: 根因分析→改进固化到知识库与规则库→下轮验证。适用: 标准体系常态化运营。
  tags: [checklist, PDCA, operations]
  task_ids: "[I-T3]"

- id: p109
  title: 标准分级管理办法
  type: rule
  source_chapter: 第3章 数据标准 · 3.9.2 标准分级管理办法
  source_quote: |
    "将数据标准分为不同层级（如组织级标准、域级标准、系统级标准）……组织级标准需经数据治理委员会审批，域级标准可由业务域负责人审批。"(PDF p108)
  summary: |
    分级: 组织级/域级/系统级; 分层制定（优先高价值高影响的核心标准如主数据、关键指标标准）; 差异化管控（核心标准严格变更控制+落标监控，辅助标准简化流程降成本）。适用: 标准规划与制定阶段。
  tags: [rule, tiered-management, standard-levels]
  task_ids: "[I-T3]"

- id: p110
  title: 落标率预警阈值与质量门禁规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.8.3 标准化应用监控与可视化工具
  source_quote: |
    "设定监控阈值（如'关键数据实体标准化率低于80%'），当指标跌破阈值时自动触发告警……在数据平台的新项目上线前，将标准化监控作为质量门禁之一。"(PDF p107)
  summary: |
    阈值示例: 关键数据实体标准化率<80%触发告警推送数据管家/责任人; 新项目上线前标准化监控作为质量门禁; 治理委员会按月/季查看整体落标率决定资源投入优先级。
  tags: [rule, alerting, quality-gate]
  task_ids: "[I-T3]"

- id: p111
  title: 三类工具协同"骨架-肌肉-感官"
  type: principle
  source_chapter: 第3章 数据标准 · 3.8.3
  source_quote: |
    "核心管理平台是标准体系的'骨架'，智能化辅助工具是'肌肉'，监控可视化工具则是'感官'，三者缺一不可。"(PDF p107)
  summary: |
    工具体系分工隐喻: 管理平台（全生命周期流程）/智能辅助（推荐、图谱、映射）/监控可视化（落标率、预警、下钻）; 选型优先与现有治理平台集成度高的产品。
  tags: [principle, tool-architecture]
  task_ids: "[I-T3]"

- id: p112
  title: 业务术语-标准断点预警规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.7.2 业务术语清单
  source_quote: |
    "系统能自动检测并预警'有业务术语无对应标准'或'有标准无对应业务术语'的断点。"(PDF p104)
  summary: |
    术语与标准双向对账: 每个术语强制关联数据标准与技术字段; 断点自动检测预警，保证"语言词典"完整。
  tags: [rule, terminology, gap-detection]
  task_ids: "[I-T3]"

- id: p113
  title: 标准清单机器可读存储规则
  type: rule
  source_chapter: 第3章 数据标准 · 3.7.3 组织级数据标准清单
  source_quote: |
    "整个组织级数据标准清单需要以结构化、机器可读的形式（如JSON Schema、XSD）存储和管理。"(PDF p104)
  summary: |
    标准清单须结构化机器可读（JSON Schema/XSD）、支持版本追溯、可被规则引擎直接调用、与知识图谱关联查看引用关系和影响范围。
  tags: [rule, machine-readable, standard-inventory]
  task_ids: "[I-T3]"
```

## 第4章 数据架构智能化 (I-T4)

```yaml
- id: p114
  title: 数据架构选型"最适合"原则
  type: principle
  source_chapter: 第4章 数据架构 · 4.1.1 数据架构简史
  source_quote: |
    "没有一种架构是万能的。每一次演进都不是对过去的全盘否定，而是恰到好处地扬弃与融合。数据架构的选择，从不看技术是否最高深新颖，而看是否最适合。"(PDF p120)
  summary: |
    架构决策判据是适配性而非技术先进性; 配套"关键数据架构表"（单体数据库→主从复制→EDW→数据集市→Hadoop→数据湖→Lambda/Kappa→云数仓→湖仓一体→Data Mesh→Data Fabric→向量数据库）按"要解决的问题+关键思想"查阅。
  tags: [principle, architecture-selection, fitness]
  task_ids: "[I-T4]"

- id: p115
  title: 循序渐进原则——由点及面、迭代推进
  type: principle
  source_chapter: 第4章 数据架构 · 4.3.2 核心原则
  source_quote: |
    "数据架构智能化是一项系统工程，切忌盲目求大求全。企业应采取由点及面、迭代推进的策略。首先选择数据价值高、架构与项目的适配性高、业务需求明确的场景（如客户数据域或财务数据域）进行试点。"(PDF p123)
  summary: |
    试点场景三条件（数据价值高/适配性高/需求明确）; 参考信通院人工智能数据工程"三步走"（体系规划、工程建设、质量监测）; 每步设明确里程碑与可衡量成果。
  tags: [principle, incremental, pilot]
  task_ids: "[I-T4]"

- id: p116
  title: 人机协同原则（数据架构）
  type: principle
  source_chapter: 第4章 数据架构 · 4.3.2 核心原则
  source_quote: |
    "机器擅长处理海量数据、执行重复性规定和进行模式识别，人类则专注于战略决策、复杂问题处理和伦理判断……确保人类专家能对AI的输出进行有效监督和校正，避免过度依赖自动化导致的'模型幻觉'或决策偏差。"(PDF p123)
  summary: |
    人机职责划分+AI输出必须可被专家监督校正; 示例: 数据分类分级中AI打标、治理专家审核关键结果并制定策略。
  tags: [principle, human-AI, oversight]
  task_ids: "[I-T4, I-TX]"

- id: p117
  title: 标准先行原则
  type: principle
  source_chapter: 第4章 数据架构 · 4.3.2 核心原则
  source_quote: |
    "在启动数据架构智能化项目前，应建立企业级的数据标准体系，包括数据模型标准、元数据标准、数据质量标准和数据安全标准等……标准先行能确保自动化工具在处理数据时有一致的依据，避免形成新的'数据孤岛'。"(PDF p123)
  summary: |
    前置条件规则: 四类标准（模型/元数据/质量/安全）先于智能化项目建立; 标准须兼具规范性与灵活性。
  tags: [principle, standards-first, precondition]
  task_ids: "[I-T4]"

- id: p118
  title: 安全合规原则——数据最小化与权限最小化（红线）
  type: principle
  source_chapter: 第4章 数据架构 · 4.3.2 核心原则
  source_quote: |
    "必须将安全性和合规性要求内置到智能化流程的每一个环节。这包括采用国密算法（如SM4）对元数据进行加密存储……以及在设计数据流转方案时遵循'数据最小化'和'权限最小化'原则。安全合规不应是事后补救，而应是智能化架构的固有属性。"(PDF p124)
  summary: |
    安全红线: 合规内置于每环节; 国密SM4加密元数据; 数据流转设计遵循双最小化（数据最小化+权限最小化）; 动态关联《数据安全法》《个保法》。
  tags: [principle, security, red-line, minimization]
  task_ids: "[I-T4]"

- id: p119
  title: 持续优化原则——闭环迭代度量体系
  type: principle
  source_chapter: 第4章 数据架构 · 4.3.2 核心原则
  source_quote: |
    "建立一套涵盖数据架构性能、业务价值贡献和用户满意度的度量体系，定期评估，并基于评估结果进行调整和升级，确保数据架构始终与业务发展保持同步。"(PDF p124-125)
  summary: |
    度量三维度（性能/业务价值贡献/用户满意度）+定期评估驱动升级; 呼应潘云鹤院士"自动修改、闭环迭代的循环"论断。
  tags: [principle, continuous-optimization, metrics]
  task_ids: "[I-T4]"

- id: p120
  title: 数据架构智能化输入三清单
  type: checklist
  source_chapter: 第4章 数据架构 · 4.4 输入
  source_quote: |
    "4.4.1 企业数据架构现况……4.4.2 业务架构……4.4.3 业务需求"(PDF p125-126)
  summary: |
    ①架构现况: 数据基础设施（湖/仓/湖仓一体、部署方式、计算引擎）、技术栈现状（采集/ETL/API网关/可观测性）、数据治理成熟度（标准/质量/元数据/主数据）、痛点瓶颈（孤岛/时效/质量/运维/合规）②业务架构: 领域划分与优先级、端到端流程图谱（标注数据产生点消费点）、组织架构（治理委员会、权责矩阵）、数据流转关系③业务需求: 实时性（T+1、毫秒/秒/分钟级）、规模（总量日增、QPS）、精度（误差容忍、跨时区一致性）、安全合规（分级分类、脱敏加密、跨境）、非功能（SLA/SLO、RPO/RTO、弹性）。
  tags: [checklist, inputs, architecture]
  task_ids: "[I-T4]"

- id: p121
  title: 架构规范评估四步与"大模型规则匹配+人工复核"模式
  type: rule
  source_chapter: 第4章 数据架构 · 4.5 活动
  source_quote: |
    "采用'大模型规则匹配+人工复核'模式，动态地对现有规范的准确性、完整性以及详细程度进行评估，判断现有规范是否能够指导不断变化的业务架构及合规要求。"(PDF p126-127)
  summary: |
    四步: ①内部规范材料采集（OCR+大模型结构化）②外部监管合规文件收集（大模型自动提取"合规要求-架构映射点"）③建立架构规范知识库④动态评估（大模型规则匹配+人工复核）。
  tags: [rule, assessment, human-in-the-loop]
  task_ids: "[I-T4, I-TX]"

- id: p122
  title: 业务需求层级化建模规则
  type: rule
  source_chapter: 第4章 数据架构 · 4.5.2 制定路线图
  source_quote: |
    "依托大模型的知识建模能力，将整理后的需求知识按'战略层、战术层、执行层'自动分层，构建结构化业务需求图谱，清晰界定各需求的优先级与依赖关系。"(PDF p128)
  summary: |
    需求三步处理: 采集自动规整（过滤重复、补全模糊、形成可复用需求资产）→按战略/战术/执行分层建模→业务术语与数据概念语义映射（消除业务语言与数据语言鸿沟）。
  tags: [rule, requirements, layered-modeling]
  task_ids: "[I-T4]"

- id: p123
  title: 企业数据现状智能盘点三步
  type: checklist
  source_chapter: 第4章 数据架构 · 4.5.2 制定路线图
  source_quote: |
    "(1)企业数据源盘点……按'数据域'划分业务归属，按'数据层级'（原始数据、整合数据、消费数据）区分加工深度，按'数据来源'明确数据出处。(2)数据质量智能化诊断……(3)数据链路智能化诊断。"(PDF p128)
  summary: |
    ①数据源盘点（数据域/数据层级三段/数据来源三维分类→生成数据目录）②质量诊断（完整性、准确性、一致性、时效性、唯一性五维分布+根因→结构化问题报告）③链路诊断（血缘整合→"采集-整合-存储-消费"全链路架构图）。
  tags: [checklist, data-inventory, diagnosis]
  task_ids: "[I-T4]"

- id: p124
  title: 数据架构成熟度五维评估
  type: checklist
  source_chapter: 第4章 数据架构 · 4.5.2 制定路线图
  source_quote: |
    "参考DAMA数据管理成熟度模型，设定'模型标准化、质量管控、安全合规、技术适配、业务对齐'五大成熟度维度。通过大模型对比现有架构与目标架构成熟度的指标差距，定位短板根本原因。"(PDF p129)
  summary: |
    五维: 模型标准化/质量管控/安全合规/技术适配/业务对齐; 输出差距分析书面报告作为路线图阶段划分依据; 后接优先级排序与MVP规划、投资估算（人力/技术/外部合作成本）。
  tags: [checklist, maturity, five-dimensions]
  task_ids: "[I-T4]"

- id: p125
  title: 实体相似度三维匹配与复用规则
  type: rule
  source_chapter: 第4章 数据架构 · 4.5.3 管理项目内的企业需求
  source_quote: |
    "@高相似: 自动推送复用建议，触发架构复用审批流程，同步更新实体关联关系。@中相似: 建议基于现有实体扩展，避免重复建模。@低相似: 判定为新增实体，纳入架构设计评审流程。"(PDF p130)
  summary: |
    新设计实体与现有架构比对按"业务域一致性、字段重合度、关联逻辑相似度"三维度计算相似度; 三档处置: 高相似复用审批/中相似扩展/低相似新增评审。防架构碎片化。
  tags: [rule, similarity-matching, reuse]
  task_ids: "[I-T4]"

- id: p126
  title: 项目实施阶段架构管理三职责
  type: checklist
  source_chapter: 第4章 数据架构 · 4.5.3 实施阶段对企业需求的管理
  source_quote: |
    "(1)动态更新数据架构……(2)沉淀架构知识……(3)标准化存储部署……核心数据使用高性能存储并分区，非核心数据使用低成本存储。"(PDF p130-131)
  summary: |
    ①动态更新: 实体缺失/概念偏差按影响范围与实施难度分级——核心缺口优先迭代架构、非核心差异适配兼容，更新同步架构文档并通知团队②沉淀知识: 标准化记录模型层级/属性/存储形态、明确CRUD操作权限、模型流程规则归档知识库③存储部署: 核心数据高性能存储+分区、非核心低成本，统一接口格式+安全合规校验。
  tags: [checklist, implementation, architecture-assets]
  task_ids: "[I-T4]"

- id: p127
  title: 智能元数据分类分级四步法（含动态校准）
  type: template
  source_chapter: 第4章 数据架构 · 4.6.1 智能元数据分类分级方法
  source_quote: |
    "1.元数据采集与国密算法加密存储……2.多模态AI模型训练……3.分级结果动态校准……单一数据与聚合数据的分级可能不同。例如，单个手机号可能被定为'敏感数据'(L3)，但当十万个手机号聚合时……应动态升级为'核心机密数据'(L4)。"(PDF p132-133)
  summary: |
    四步: ①全域自动发现采集（技术+业务元数据），SM4加密存储+元数据质量监控②多模态模型训练（结构化=规则引擎+NLP识别证件/银行卡; 文本=分类模型识别合同条款/健康信息; 图像视频=CV+OCR识别人脸/车牌/证件照）③动态校准两维度（业务场景关联——聚合升级; 合规要求更新——触发重评）④落地映射DSMM全生命周期差异化安全策略。三大转变: 人工经验→机器规则、静态一次性→动态持续校准、孤立打标→全链路安全管控。
  tags: [template, classification-grading, four-steps]
  task_ids: "[I-T4, I-TX]"

- id: p128
  title: 敏感数据识别准确率目标与主动学习机制
  type: rule
  source_chapter: 第4章 数据架构 · 4.6.1.2 实施步骤
  source_quote: |
    "需采用主动学习机制，将人工审核确认的结果作为新的训练样本反馈给模型，不断优化其识别准确率与泛化能力，最终目标是使模型对常见敏感数据的识别准确率稳定在95%以上。"(PDF p133)
  summary: |
    质量目标: 常见敏感数据识别准确率≥95%; 实现机制: 主动学习——人工审核结果回流为训练样本。
  tags: [rule, accuracy-target, active-learning]
  task_ids: "[I-T4]"

- id: p129
  title: 分级结果DSMM落地安全规则（安全红线）
  type: rule
  source_chapter: 第4章 数据架构 · 4.6.1.2 落地要点
  source_quote: |
    "采集与传输: L3及以上数据在传输中需强制使用HTTPS、VPN或私有通道。存储: L3/L4数据需采用加密存储与备份冗余。使用与共享: L4数据可禁止直接下载，仅支持在线脱敏访问，数据共享时需根据接收方安全水平进行脱敏或强授权。"(PDF p133)
  summary: |
    分级→策略映射红线: 传输（L3+强制加密通道）、存储（L3/L4加密+冗余备份）、使用共享（L4禁直接下载、仅在线脱敏访问、按接收方安全水平脱敏或强授权）; 工具须"一处打标，处处生效"联动，信创背景优先国产化适配。
  tags: [rule, security, red-line, DSMM]
  task_ids: "[I-T4]"

- id: p130
  title: 架构优化建议生成的人机边界规则
  type: rule
  source_chapter: 第4章 数据架构 · 4.6.2 智能数据架构优化建议生成方法
  source_quote: |
    "明确AI建议与人工审批的边界。高风险操作（如修改核心模型）必须经过人工确认; 低风险、高频次优化（如索引建议）可设置自动执行策略。"(PDF p136)
  summary: |
    风险分级授权: 高风险=人工确认强制，低风险高频=可自动执行; 建立"建议-采纳-实施-效果"数据化反馈闭环，定期评估模型建议有效率（被采纳且产生正效果比例）。
  tags: [rule, human-AI, risk-based-authorization]
  task_ids: "[I-T4, I-TX]"

- id: p131
  title: 优化建议生成四上下文要素
  type: checklist
  source_chapter: 第4章 数据架构 · 4.6.2 实施步骤
  source_quote: |
    "架构规范与最佳实践……业务优先级……成本约束……变更风险: 评估建议操作（如创建索引、修改分区键）对线上业务可能带来的风险等级。"(PDF p135)
  summary: |
    建议引擎必备四要素: 架构规范与最佳实践、业务优先级（核心交易报表vs内部分析看板）、成本约束（方案成本与预期收益）、变更风险等级; 输出SQL重写/索引调整/模型重构/扩缩容/调度调整等可执行建议。
  tags: [checklist, optimization, context]
  task_ids: "[I-T4]"

- id: p132
  title: 架构智能化过程三指标（人机协同）
  type: calculation
  source_chapter: 第4章 数据架构 · 4.7.1 架构智能化过程指标
  source_quote: |
    "(1)人机协同场景覆盖率……(2)人机协同产出质量……(3)协同工具的人工依赖度: 因智能工具自身局限（如大模型'幻觉'等问题）需要人工额外介入操作的次数（不包括常规决策性操作），占总协同操作次数的比例。"(PDF p137)
  summary: |
    三指标: 场景覆盖率=机器自动处理+人工辅助决策场景数/全部场景数; 产出质量=智能输出经人工决策落地后符合业务需求或质量标准的比例; 人工依赖度=额外介入次数/总协同操作次数。
  inputs: "[人机协同场景数, 全部场景数, 落地符合需求数, 额外介入操作次数, 总协同操作次数]"
  formula: "覆盖率=协同场景数/全部场景数; 产出质量=落地符合标准数/协同场景数; 人工依赖度=额外介入次数/总协同操作次数"
  units: "%"
  output: 三项人机协同过程指标
  missing_conditions: 原文未给出显式分式，以上为口径描述转写; 场景计数粒度未定义。
  tags: [calculation, human-AI-metrics]
  task_ids: "[I-T4]"

- id: p133
  title: 数据架构指标体系五类清单
  type: checklist
  source_chapter: 第4章 数据架构 · 4.7.2-4.7.5
  source_quote: |
    "对其交付物的评估可从效率、质量、合规和成本四个维度展开。"(PDF p137)
  summary: |
    五类指标: ①输出结果（效率: 构建效率、变更响应速度; 质量: 稳定性、扩展性、接受度; 合规: 架构标准合规率; 成本: 架构引入难度=人员能力要求降低程度）②横向集成（架构一致性/协调性，防碎片化）③纵向项目约束（项目对架构遵从性; 架构对项目效率提升、质量提升）④业务价值（业务需求响应速度、数据服务SLA达成率、数据架构资产复用度、决策支持数据就绪度）。
  tags: [checklist, metrics-system, architecture]
  task_ids: "[I-T4]"

- id: p134
  title: 无明确业务需求时保持架构现状稳定
  type: rule
  source_chapter: 第4章 数据架构 · 4.8.1 实施原则
  source_quote: |
    "在没有明确业务需求的情况下，企业应保持数据架构现状的稳定，避免盲目投入导致资源浪费。"(PDF p139)
  summary: |
    实施原则"战略牵引、需求驱动"的具体红线: 需求不明确时不启动智能化改造; 结合企业现状分析确定可行改进方向。
  tags: [rule, anti-pattern, stability]
  task_ids: "[I-T4]"

- id: p135
  title: OLTP-OLAP协同共生原则
  type: principle
  source_chapter: 第4章 数据架构 · 4.8.1 实施原则
  source_quote: |
    "企业应注重OLAP（联机分析处理）侧和OLTP（联机业务处理）侧数据模型的协同设计，确保两者之间的无缝衔接。同时，OLTP侧应赋能OLAP侧……OLAP侧则应支撑OLTP侧……这种双向互动机制有助于形成数据的闭环流动。"(PDF p139)
  summary: |
    全局统一数据模型前提下，OLTP/OLAP双侧协同设计、双向赋能（OLTP供数、OLAP返哺决策），形成数据闭环流动; 保证全局统一的数据模型是数据架构智能化的基石。
  tags: [principle, OLTP-OLAP, closed-loop]
  task_ids: "[I-T4]"

- id: p136
  title: 数据架构实施建议五条与三维质量管控
  type: checklist
  source_chapter: 第4章 数据架构 · 4.8.2 实施建议
  source_quote: |
    "该体系包括技术维度（数据一致性检查）、业务维度（需求满足度评估）、合规维度（安全审计）三位一体的监控机制，并对数据架构进行定期评估、问题发现和督促调整等。"(PDF p141)
  summary: |
    五建议: 架构基线加固（先评估成熟度、继承已有成果）、盘点智能化需求（自动元数据/自动生成架构/自动调优建议）、全局规划逐步完善、智能支撑与改进机制（需求驱动改进、架构反哺业务）、质量管控体系（技术-业务-合规三维一体监控+定期评估督促调整）。
  tags: [checklist, implementation, quality-control]
  task_ids: "[I-T4]"
```

## 第5章 数据建模智能化 (I-T5)

```yaml
- id: p137
  title: 智能驱动原则（数据建模）
  type: principle
  source_chapter: 第5章 数据建模 · 5.4.2 智能化建模实施原则
  source_quote: |
    "以自然语言处理、机器学习及知识图谱技术为核心驱动力，重构建模全流程自动化，替代高度重复性工作。"(PDF p155)
  summary: |
    分阶段技术措施: 需求解析用BERT提取实体与约束; 设计阶段基于历史案例推荐最优架构（电商星型/风控雪花）; 质量校验用知识图谱检测实体冗余（语义重合度达阈值触发合并提示）。
  tags: [principle, ai-driven, modeling]
  task_ids: "[I-T5]"

- id: p138
  title: 业务协同原则（数据建模）
  type: principle
  source_chapter: 第5章 数据建模 · 5.4.2 智能化建模实施原则
  source_quote: |
    "业务层面支持使用自然语言描述需求或通过可视化拖拽操作完成初步设计，技术层面则聚焦于性能优化……协同层面通过构建统一的业务术语库与元数据平台，完成业务需求与技术实现的自动化映射。"(PDF p155)
  summary: |
    业务侧自然语言/拖拽建模、技术侧性能与复杂抽象、协同侧统一术语库+元数据平台自动映射，消除语义隔阂降低沟通成本。
  tags: [principle, business-it-collaboration]
  task_ids: "[I-T5]"

- id: p139
  title: 标准可控原则——静态规范+动态迭代
  type: principle
  source_chapter: 第5章 数据建模 · 5.4.2 智能化建模实施原则
  source_quote: |
    "构建'静态规范约束与动态迭代机制'相结合的体系。静态层面，内嵌行业通用范式（如数据库第三范式）及组织私有规则……动态层面，通过机器学习算法持续吸纳历史数据与业务反馈，优化模型推荐策略。"(PDF p155)
  summary: |
    标准双轨: 静态（行业范式+组织私有规则如客户ID生成逻辑、字段命名规范）+动态（ML吸纳反馈优化推荐策略）。
  tags: [principle, standards, dual-track]
  task_ids: "[I-T5]"

- id: p140
  title: 安全合规原则（数据建模）——设计期脱敏与变更核查
  type: principle
  source_chapter: 第5章 数据建模 · 5.4.2 智能化建模实施原则
  source_quote: |
    "在设计阶段，通过敏感数据分类器自动识别PII、地下管网数据等敏感字段并配置默认脱敏策略; 在变更阶段，由规则引擎核查修改内容，防止权限越界或违反最小必要原则; 在运维阶段，元数据管理系统记录全周期变更轨迹，支持审计追溯。"(PDF p155)
  summary: |
    合规内嵌三阶段: 设计（敏感分类器+默认脱敏）、变更（规则引擎核查防越界/最小必要）、运维（变更轨迹全记录可审计）。
  tags: [principle, security, compliance-by-design]
  task_ids: "[I-T5]"

- id: p141
  title: 建模人机协同三段式工作模式
  type: principle
  source_chapter: 第5章 数据建模 · 5.6 活动/5.9.4 人机协同方法
  source_quote: |
    "'人类主导创意与决策'，由数据架构师或业务专家定义目标、框架和业务规则; '机器负责执行与建议'……'人类最终审核与把控'，专业人员凭借其经验和洞察力对机器输出进行评判、调整和最终确认。"(PDF p158)
  summary: |
    全章反复出现的固定分工句式: 人类主导X，机器负责Y，人类最终审核——适用于目标确认、计划编制、标准化、评审、更新、优化各子活动; "智能化建模并非完全自动化，而是构建人机协同的工作模式"。
  tags: [principle, human-AI, three-phase]
  task_ids: "[I-T5, I-TX]"

- id: p142
  title: 数据建模基础输入七项
  type: checklist
  source_chapter: 第5章 数据建模 · 5.5.1 基础输入
  source_quote: |
    "基础输入是数据建模（包括传统建模和智能化建模）的前提支撑，涵盖数据建模的业务需求、规范要求和已有的数据资产。"(PDF p155)
  summary: |
    ①数据需求（初始+原始，含时效与更新频率）②数据集（提取筛选清洗后的直接原材料）③组织分类法（层级分类体系如"行业-产品-型号"）④数据标准（基础+指标标准，如身份证18位/金额两位小数/YYYY-MM-DD）⑤数据架构（蓝图/流转规范/分层定义/治理制度）⑥组织数据模型（核心实体统一视图，供复用与规范边界）⑦现有数据模型和数据库（可复用字段设计+历史样本数据）。
  tags: [checklist, inputs, modeling]
  task_ids: "[I-T5]"

- id: p143
  title: 智能化支撑输入四能力
  type: checklist
  source_chapter: 第5章 数据建模 · 5.5.2 智能化支撑输入
  source_quote: |
    "通过NLP技术自动解析数据需求、通过知识图谱自动匹配数据标准等智能化能力。"(PDF p155)
  summary: |
    ①NLP需求自动解析（BERT提取实体/属性/粒度/来源+历史模板补细节→结构化需求清单）②知识图谱标准自动匹配（"手机号/联系电话/移动电话"识别为同一语义实体，自动应用格式约束，相似字段推荐复用）③历史建模经验复用（过程日志支撑模板推荐/架构推荐/错误预警）④算法可执行业务规则库（过滤规则/特征工程规则/结果校验规则，自然语言→可执行逻辑）。
  tags: [checklist, intelligent-inputs, NLP, knowledge-graph]
  task_ids: "[I-T5]"

- id: p144
  title: 智能正向建模三步转化规则
  type: rule
  source_chapter: 第5章 数据建模 · 5.6.2.1 智能正向建模
  source_quote: |
    "通过NLP引擎解析需求中的业务实体、关系，自动生成概念数据模型; 其次，结合已有组织数据模型，通过智能字段推荐算法……生成逻辑数据模型; 最后，结合目标数据库类型，自动匹配历史建模日志中的物理数据模型模板，生成物理数据模型。"(PDF p159-160)
  summary: |
    正向链路: NLP解析→概念模型→智能字段推荐补标准化属性→逻辑模型→匹配历史物理模板→物理模型; 输入《智能化数据需求清单》+《建模边界划分说明书》。
  tags: [rule, forward-modeling, three-steps]
  task_ids: "[I-T5]"

- id: p145
  title: 智能逆向建模三步还原规则
  type: rule
  source_chapter: 第5章 数据建模 · 5.6.2.2 智能逆向建模
  source_quote: |
    "连接目标数据库，通过解析工具自动提取表结构，生成物理数据模型; 其次，调用历史逆向建模日志中'字段-实体'映射规则……映射为逻辑模型的实体、属性，并补全逻辑数据模型的业务含义; 最后……自动抽象生成概念数据模型，并完成业务域归类。"(PDF p160)
  summary: |
    逆向链路: 物理结构解析→字段-实体智能归类+业务含义补全→概念模型抽象+业务域归类; 实现现有数据资产模型化复用。
  tags: [rule, reverse-engineering, three-steps]
  task_ids: "[I-T5]"

- id: p146
  title: 多源模型智能融合三步规则
  type: rule
  source_chapter: 第5章 数据建模 · 5.6.2.3 多源数据智能融合
  source_quote: |
    "首先，输入多源模型，通过实体智能匹配引擎，识别异构冲突类型; 其次，以组织数据模型为基准，调用历史融合日志中的冲突解决规则，通过智能裁决算法自动解决冲突; 最后，对融合后的模型进行跨域关系补全。"(PDF p160)
  summary: |
    融合链路: 实体匹配识别冲突→以组织数据模型为基准智能裁决→跨域关系补全生成组织级/领域级统一模型。
  tags: [rule, model-fusion, conflict-resolution]
  task_ids: "[I-T5]"

- id: p147
  title: 模型属性智能标准化三步规则
  type: rule
  source_chapter: 第5章 数据建模 · 5.6.2.4 模型属性智能标准化
  source_quote: |
    "通过数据标准自动匹配引擎，将模型属性与数据标准库进行映射; 其次，通过属性合规性校验工具，自动检查属性是否符合标准，针对不合规属性自动修正; 最后，针对未匹配标准的属性……生成数据标准建议，经业务确认后补充至数据标准库。"(PDF p160-161)
  summary: |
    标准化链路: 标准库映射→合规校验+自动修正→未匹配属性生成标准建议经业务确认后回补标准库（标准与建模双向闭环）; 输出属性标准映射清单、校验结果、新增标准建议清单。
  tags: [rule, standardization, closed-loop]
  task_ids: "[I-T5]"

- id: p148
  title: 模型审核五维与分角色复核规则
  type: checklist
  source_chapter: 第5章 数据建模 · 5.6.3 审核数据模型
  source_quote: |
    "业务人员重点复核'业务合理性'的高风险项，数据人员重点复核'标准回归性'和'迭代合理性'的高风险项，技术人员重点复核'性能评估'的高风险项。"(PDF p162)
  summary: |
    审核五维: ①业务满足性（目标映射+匹配度评分+高风险缺失标注）②标准合规性（基础+指标标准校验）③迭代合理性（版本差异+变更影响分析）④性能风险评估（仿真预测+压测+预警建议）⑤智能辅助人工复核（结果按风险排序生成评审仪表盘+争议项推荐历史方案）。分角色复核: 业务/数据/技术各管其高风险项。
  tags: [checklist, model-review, role-based]
  task_ids: "[I-T5]"

- id: p149
  title: 数据模型维护四机制
  type: checklist
  source_chapter: 第5章 数据建模 · 5.6.4 维护数据模型
  source_quote: |
    "1.数据模型智能监控……2.模型智能更新……3.模型性能智能优化……4.模型智能归档与回溯……避免'变更失误后无法回滚'的风险。"(PDF p162-163)
  summary: |
    ①智能监控: 设监控维度频率，基于历史基线异常识别，按风险等级推送告警②智能更新: 关联分析判断变更影响→生成更新建议按影响范围与紧急程度排序→人工审核后自动执行③性能优化: 诊断+扫描→调历史优化日志生成建议→人工审核执行④归档回溯: 版本自动标记+输入版本标识一键恢复。
  tags: [checklist, model-maintenance, versioning]
  task_ids: "[I-T5]"

- id: p150
  title: 建模效率与质量四指标公式
  type: calculation
  source_chapter: 第5章 数据建模 · 5.10.1 效率与质量提升指标
  source_quote: |
    "建模周期缩短率=（传统建模平均周期-智能建模平均周期）/传统建模平均周期×100%; 人工操作占比=人工操作耗时/建模全流程总耗时×100%。"(PDF p171)
  summary: |
    四指标: 建模周期缩短率（需选相同场景相似复杂度样本）、人工操作占比（人工耗时/全流程总耗时，理想态仅高价值决策环节）、模型首次审核通过率=首次通过模型数/提交审核总数×100%（不含重大修改后二次提交，按月/季统计）、模型错误修复成本降低率=（传统-智能修复成本）/传统×100%（含人工时+工具+业务延误成本）。
  inputs: "[传统/智能建模平均周期, 人工操作耗时, 全流程总耗时, 首次审核通过模型数, 提交审核模型总数, 平均错误修复成本]"
  formula: "周期缩短率=(传统周期-智能周期)/传统周期×100%; 人工操作占比=人工耗时/总耗时×100%; 首审通过率=首次通过数/提交总数×100%; 修复成本降低率=(传统成本-智能成本)/传统成本×100%"
  units: "%"
  output: 效率与质量四项指标
  missing_conditions: 需同场景同复杂度样本对比; 首次通过不含二次提交。
  tags: [calculation, efficiency-quality, modeling-metrics]
  task_ids: "[I-T5]"

- id: p151
  title: 模型复用与扩展四指标公式
  type: calculation
  source_chapter: 第5章 数据建模 · 5.10.2 复用与扩展性指标
  source_quote: |
    "模型组件复用率=复用的历史组件数量/新模型总组件数量×100%……知识沉淀复用率=后续项目复用的知识条目数量/历史沉淀的知识总条目数量×100%。"(PDF p172-173)
  summary: |
    四指标: 组件复用率（组件=实体/属性/关系模板，复用须业务匹配、排除全新自定义组件）; 模型扩展耗时（变更提出到调整过审总耗时，小时/天，按同复杂度如"新增1实体+5属性"取样）; 版本兼容性达标率=无冲突对接版本组合/总版本组合×100%（无冲突=字段映射一致+关系逻辑无矛盾+业务规则兼容）; 知识沉淀复用率（知识条目=历史日志/优化建议/方法模板，复用须工具记录且有效）。
  inputs: "[复用历史组件数, 新模型总组件数, 扩展需求耗时, 无冲突版本组合数, 总版本组合数, 复用知识条目数, 知识总条目数]"
  formula: "组件复用率=复用组件数/新模型总组件数×100%; 版本兼容达标率=无冲突组合/总组合×100%; 知识沉淀复用率=复用条目/沉淀总条目×100%; 扩展耗时=变更提出→过审总耗时"
  units: "%; 小时/天"
  output: 复用与扩展四项指标
  missing_conditions: 复用判定需知识图谱/知识管理工具确认匹配度; 兼容组合的枚举范围需定义。
  tags: [calculation, reuse, modeling-metrics]
  task_ids: "[I-T5]"

- id: p152
  title: 合规与风险管控四指标公式（含处置时限）
  type: calculation
  source_chapter: 第5章 数据建模 · 5.10.3 合规与风险管控指标
  source_quote: |
    "风险处置及时率=在规定时间内处置的风险数量/智能工具识别的风险总数量×100%。'规定时间'需根据风险等级定义（如关键风险24小时、一般风险72小时）。"(PDF p173-174)
  summary: |
    四指标: 合规性达标率=合规检测通过模型数/提交检测总数×100%（检测覆盖命名规范、类型匹配、敏感标识）; 风险识别准确率=真实风险数/工具识别风险总数×100%（真实风险经人工复核+压测确认）; 风险处置及时率（关键风险≤24h、一般风险≤72h，处置后须二次检测无残留）; 敏感数据标识准确率=(正确标识数-误标识数)/实际敏感字段总数×100%（金融医疗须保持较高水平）。
  inputs: "[合规检测通过模型数, 提交检测总数, 真实风险数, 识别风险总数, 按时处置风险数, 正确/误标识敏感字段数, 实际敏感字段总数]"
  formula: "合规达标率=通过数/提交数×100%; 识别准确率=真实风险/识别风险×100%; 处置及时率=按时处置数/识别总数×100%; 敏感标识准确率=(正确-误标识)/实际敏感字段×100%"
  units: "%"
  output: 合规与风险四项指标
  missing_conditions: "风险等级与'规定时间'由组织自定义（示例: 关键24h/一般72h）; 敏感字段依据组织分类分级标准定义。"
  tags: [calculation, compliance-risk, modeling-metrics]
  task_ids: "[I-T5]"

- id: p153
  title: 数据建模智能化三阶段实施路线图
  type: template
  source_chapter: 第5章 数据建模 · 5.11.2 实施路线图
  source_quote: |
    "建议组织采取'试点突破、能力沉淀、全面覆盖'的三步走策略……第一阶段为试点验证期，即MVP阶段……第二阶段为全面推广期……第三阶段为自适应运营期。"(PDF p175-176)
  summary: |
    ①试点验证期（0-6月）: 选业务逻辑独立、数据标准基础好的核心域; 部署工具、导入历史资料训练字段推荐; 记录人工修正比例优化提示词②全面推广期（6-18月）: 智能逆向建模扫描存量补全业务含义构建组织级数据地图; 强制启用命名规范校验"设计即合规"; 实体对齐解决CRM/ERP"客户"定义不一致③自适应运营期（18月+）: 中台调用日志→建模工具闭环反馈（高频查询性能下降自动推送重构建议）; 低代码/自然语言建模，业务对话调模型、技术只审核与物理落地。阶段时长按实际判断，文中为通常预估。
  tags: [template, three-stage, roadmap]
  task_ids: "[I-T5, I-TX]"

- id: p154
  title: 建模知识库"语料投喂"机制
  type: rule
  source_chapter: 第5章 数据建模 · 5.11.3 场景一
  source_quote: |
    "将组织的历史需求文档、API接口定义、存量模型设计文档以及行业术语标准进行脱敏处理后，输入大模型进行预训练或微调，从而构建起组织专属的建模知识库。"(PDF p175)
  summary: |
    四类语料（历史需求/接口定义/存量模型/行业术语）脱敏后训练; 建模师上传非结构化需求或语音描述→智能体提取实体属性规则、推断基数关系→逻辑模型初稿+标注与需求对应关系→人机协同审核微调→一键转物理模型; 把"翻译"过程变"审核"过程。
  tags: [rule, corpus-feeding, fine-tuning]
  task_ids: "[I-T5, I-TX]"

- id: p155
  title: 自动化落标强制阻断规则（设计即合规）
  type: rule
  source_chapter: 第5章 数据建模 · 5.11.3 场景二
  source_quote: |
    "应在模型发布或生成DDL脚本的关键节点设置强制阻断机制……凡是存在命名不规范、缺少业务含义注释或未关联标准业务术语的模型，将自动被拦截并禁止发布。"(PDF p177)
  summary: |
    落标三措施: ①全局命名策略+字段级词根管理（如"金额"类字段特定后缀+类型与标准一致）②设计时实时语义纠错（中文名→自动检索词根库推荐英文名+关联类型与脱敏规则）③发布/DDL节点强制阻断（命名不规范/缺注释/未关联术语即拦截）; 事后治理前置为事中预防。
  tags: [rule, enforcement, design-as-compliance]
  task_ids: "[I-T5]"

- id: p156
  title: 存量模型逆向重构"物理逆向+语义推断+关系重构"
  type: rule
  source_chapter: 第5章 数据建模 · 5.11.3 场景三
  source_quote: |
    "AI算法将对表内实际存储的数据样本进行特征分析……据此自动推断该字段的业务含义，并补全缺失的中文注释……AI将分析SQL执行日志中的关联查询语句，自动推断表与表之间的潜在逻辑关系。"(PDF p177-178)
  summary: |
    三模块: A物理结构扫描（表/索引/约束）→B数据样本特征分析（编码规则、数值分布推断业务含义补注释，解决"有表无文档"）→C关联关系挖掘（基于SQL Join日志推断外键补连线）; 输出富语义逻辑模型+企业数据地图，并与组织分类法映射。
  tags: [rule, legacy-reengineering, semantic-inference]
  task_ids: "[I-T5]"

- id: p157
  title: 建模智能化常见挑战与应对策略
  type: checklist
  source_chapter: 第5章 数据建模 · 5.11.4 常见挑战与应对策略
  source_quote: |
    "首先是模型幻觉问题……必须坚持'人机协同验证'(Human-in-the-loop)原则……其次是标准冲突问题，应采取'增量与存量分治'的应对策略，对新模型强制执行新标准，对存量模型建立'白名单'机制或设置过渡期。"(PDF p178)
  summary: |
    四挑战应对: ①模型幻觉→Human-in-the-loop+关键模型专家审核+AI纠错反馈机制②标准冲突→增量存量分治（新模型强制新标准; 存量白名单/过渡期+AI批量重构迁移）③语义歧义→先经数据标准智能化梳理术语表建统一语义层，强制模型元数据挂载唯一业务术语④人才短缺/抵触→提示词工程培训+封装"一键式"图形界面降低门槛，用效率提升赢得认可。
  tags: [checklist, challenges, mitigation]
  task_ids: "[I-T5, I-TX]"

- id: p158
  title: "实施前置: 成熟度诊断与角色转型"
  type: checklist
  source_chapter: 第5章 数据建模 · 5.11.1 实施策略与准备
  source_quote: |
    "对于基础薄弱的组织，应优先解决工具统一与标准建立等基础问题，再尝试智能化升级……传统的'数据建模师'需逐步转型为'AI训练师'与'架构审核员'。"(PDF p175)
  summary: |
    ①诊断建模成熟度定起点（Excel表格初始阶段 vs 组织级模型库协同阶段）; 基础薄弱先工具统一+标准建立，有基础直接引入AI智能体②角色转型: 建模师→AI训练师+架构审核员（定义高阶规则、审核AI模型、优化提示词）; 业务专家→需求定义者（自然语言直接参与概念模型设计）。
  tags: [checklist, readiness, role-transformation]
  task_ids: "[I-T5]"

- id: p159
  title: "建模体系总纲: 设计即合规、变更即感知、运营即智能"
  type: principle
  source_chapter: 第5章 数据建模 · 5.11 实施指南
  source_quote: |
    "组织应当遵循'统筹规划、分步实施、场景切入、持续演进'的原则，稳步构建起一套'设计即合规、变更即感知、运营即智能'的现代化数据建模体系。"(PDF p174-175)
  summary: |
    建模智能化四实施原则+三目标状态; 配套SMART两级量化目标（表5-1）: 敏感字段自动识别率≥95%、合规规则覆盖率100%（无弹性空间）、单模型设计周期≤40小时、需求变更响应≤4小时、字段命名规范率≥95%、数据一致性错误率≤5%、知识复用率≥70%、推送命中率≥80%、核心流程AI环节占比提升>30%、重复性任务AI/RPA自动化率提升>40%、高频场景交付及时率85%、显性知识转化率70%、合规检查节点覆盖率100%。旁证: Gartner机器学习敏感字段识别准确率95.2%（人工78%），年均整改成本降70%。
  tags: [principle, design-as-compliance, smart-targets]
  task_ids: "[I-T5, I-TX]"

- id: p160
  title: 实体成立四条件
  type: rule
  source_chapter: 第5章 数据建模 · 5.2.1 基本概念（实体）
  source_quote: |
    "它必须是业务中需要进行管理的对象。其次，它必须具有'面积'属性，即在逻辑上同时具备水平长度（两个以上的实例）和垂直长度（两个以上的属性），单一的属性或单一的实例无法构成一个实体。"(PDF p147-148)
  summary: |
    实体判定: ①业务需管理②"面积"属性=2+实例×2+属性③独立性（与其他实体集合无完全重叠）④纯粹性区分（纯粹对象集合如"人"vs纯粹行为集合如"转账"）; 概念建模三分类: 核心实体（独立存在）/主要实体（核心实体交互产生）/行为实体（记录操作履历，依赖父实体）。
  tags: [rule, entity-definition, modeling-rules]
  task_ids: "[I-T5]"

- id: p161
  title: 属性定义与多对多关系分解规则
  type: rule
  source_chapter: 第5章 数据建模 · 5.2.1 基本概念（关系/属性）
  source_quote: |
    "多对多关系……是一种不稳定的、未完成的关系形态，必须在后续阶段通过引入一个中间的'关系实体'（Intersection Entity）将其分解为两个一对多关系。……派生属性……在逻辑模型中应当清晰地标明派生规则，但它们永远不能成为主键。"(PDF p149-150)
  summary: |
    规则集: ①M:N必须分解为两个1:M（引入关系实体）②属性原子性（"地址"拆省市区/道路名）③单一值（多值违反1NF须分离为子实体）④派生属性标明派生规则且永不作主键⑤属性名单一、标准化、含义明确（禁用"状态""序号"类模糊名）⑥关系定义两要素=基数（1:1/1:M/M:M）+选择性（强制实线/可选虚线）。
  tags: [rule, attribute-definition, normalization]
  task_ids: "[I-T5]"
```

## 第6章 元数据管理智能化 (I-T6)

```yaml
- id: p162
  title: 元数据三分类框架（业务/技术/管理）
  type: template
  source_chapter: 第6章 元数据 · 6.2.1 元数据
  source_quote: |
    "主要包括: 业务元数据、技术元数据、管理元数据。"(PDF p180)
  summary: |
    业务元数据（业务含义、规则、用途: 指标业务描述、指标口径、代码项）; 技术元数据（存储路径、数据库类型、schema、数据格式、长度）; 管理元数据（数据管理归属、质量责任归属、数据等级、数据访问规则）。
  tags: [template, metadata-classification]
  task_ids: "[I-T6]"

- id: p163
  title: 元数据管理系统四大模块与管理四步骤
  type: checklist
  source_chapter: 第6章 元数据 · 6.2.2 元数据管理/治理
  source_quote: |
    "元数据管理系统按业务需求划分为四大功能模块: (1)元数据获取模块……(2)元数据存储模块……(3)元数据功能模块……(4)元数据应用模块。"(PDF p181)
  summary: |
    四模块: 获取（统一采集存储输出，自动+手工）/存储（元数据及元模型）/功能（增删改查、指标一致性/血缘/影响分析、权限、服务封装）/应用（报表指标优化、指标运算关系分析）。管理四步: ①建立元数据注册表②定义元数据规则（技术规则+敏感性等级、访问权限管理标准）③关联与血缘追踪④维护与更新并通知相关方。
  tags: [checklist, metadata-system, modules]
  task_ids: "[I-T6]"

- id: p164
  title: 数据血缘三分类与四大应用
  type: template
  source_chapter: 第6章 元数据 · 6.2.3 数据血缘（表6-1）
  source_quote: |
    "物理血缘: 库-表-字段级依赖……逻辑血缘: 业务口径、算法、规则……端到端血缘: 跨系统、跨组织全链路。"(PDF p183)
  summary: |
    三维分类: 物理（粒度=字段/表）、逻辑（粒度=指标/主题，如会员销售额=订单额-退款额）、端到端（粒度=系统/节点，如CRM→ODS→DW→BI）。四大应用: 影响分析（变更波及范围）、根因定位（指标异常源头）、合规审计（敏感数据处理合规验证）、迁移评估（系统迁移影响预判）。
  tags: [template, data-lineage, classification]
  task_ids: "[I-T6]"

- id: p165
  title: 智能化元数据六大核心能力对照表（表6-2）
  type: template
  source_chapter: 第6章 元数据 · 6.2.5 智能化元数据管理
  source_quote: |
    "自动采集……智能打标……相似发现……血缘补全……影响评估……策略执行……"(PDF p185)
  summary: |
    六能力（传统→智能+AI技术）: 自动采集（手工录入/DDL导入→解析SQL/脚本/日志实时捕获; NLP/AST/日志挖掘）、智能打标（人工填术语→自动识别敏感/主题/质量标签; 文本分类/NER）、相似发现（靠经验→自动推荐可复用资产; 图嵌入/向量召回）、血缘补全（仅物理表级→自动补齐字段级指标级; 机器学习匹配）、影响评估（事后排查→变更前主动预警; 图算法/风险模型）、策略执行（人工审批→敏感字段自动脱敏加密; 规则引擎+强化学习）。
  tags: [template, six-capabilities, traditional-vs-intelligent]
  task_ids: "[I-T6]"

- id: p166
  title: 自动化采集与智能维护原则
  type: principle
  source_chapter: 第6章 元数据 · 6.5.2 原则
  source_quote: |
    "元数据采集、维护及更新全流程优先采用自动识别、智能补全、智能校验技术，最大程度减少人工录入与人工判断依赖。推动人工工作重心从'日常具体维护'向'规则配置与结果校验'转移。"(PDF p191)
  summary: |
    优先级规则: 自动化优先; 人工重心转向规则配置与结果校验。
  tags: [principle, automation-first]
  task_ids: "[I-T6]"

- id: p167
  title: 业务语义驱动的智能关联原则
  type: principle
  source_chapter: 第6章 元数据 · 6.5.2 原则
  source_quote: |
    "打破元数据单纯技术描述的局限，以业务语义为核心构建管理体系。通过业务术语映射、语义标签标注、语义关系建模等手段，实现元数据对业务含义的精准表达。"(PDF p191)
  summary: |
    语义三手段（术语映射/语义标签/语义关系建模），为智能问数、智能分析提供统一规范语义基础。
  tags: [principle, semantics-first]
  task_ids: "[I-T6]"

- id: p168
  title: 治理协同与体系联动原则
  type: principle
  source_chapter: 第6章 元数据 · 6.5.2 原则
  source_quote: |
    "元数据智能化建设需与数据标准、数据质量等数据治理核心环节协同推进，避免形成孤立的智能应用模块。建立元数据与治理规则的智能关联机制，实现治理要求的自动嵌入与治理结果的统一呈现。"(PDF p191)
  summary: |
    禁止孤立智能模块; 元数据智能化必须与数据标准、数据质量协同，治理要求自动嵌入。
  tags: [principle, governance-synergy]
  task_ids: "[I-T6]"

- id: p169
  title: 动态自适应与持续优化原则
  type: principle
  source_chapter: 第6章 元数据 · 6.5.2 原则
  source_quote: |
    "以实际应用效果为根本导向，依托智能问数、数据服务等场景的使用反馈，动态优化元数据模型与语义配置。构建'建设一应用一反馈一迭代'的闭环演进机制。"(PDF p191)
  summary: |
    应用效果导向+使用反馈驱动+四环节闭环（建设-应用-反馈-迭代）。
  tags: [principle, feedback-loop, continuous-improvement]
  task_ids: "[I-T6]"

- id: p170
  title: 元数据战略三阶制定框架与范围界定原则
  type: rule
  source_chapter: 第6章 元数据 · 6.4 战略制定
  source_quote: |
    "以组织核心目标为锚点，构建'目标拆解一需求映射一技术适配'的三阶制定框架。……遵循'核心优先、逐步拓展'的原则，结合组织业务场景与数据链路划定范围。"(PDF p189-190)
  summary: |
    三阶: 核心目标拆解为细分需求→明确元数据核心诉求（全局统筹/敏感管控/语义贯通）→匹配AI技术能力形成闭环。范围: 优先核心业务域（营收、风控、运营）关键数据链路，再延伸外部接口与合作伙伴数据; 兼顾技术/业务/管理三类元数据，避免盲目扩张。
  tags: [rule, strategy, scope-definition]
  task_ids: "[I-T6]"

- id: p171
  title: 智能采集三载体与双层血缘解析规则
  type: rule
  source_chapter: 第6章 元数据 · 6.6.3 智能元数据采集与分类
  source_quote: |
    "先获取库表基础属性……再深入提取表结构细节……通过集成Antlr、Calcite等语法解析引擎，将脚本转换为抽象语法树(AST)……形成表级、字段级双层数据血缘记录。"(PDF p196)
  summary: |
    三载体: ①数据库结构——JDBC/ODBC"宏观到微观"（库表基础属性→字段/主外键/分区/索引）②ETL脚本——AST解析识别From等关键字确定血缘起终点，大模型推导字段级映射，输出表级+字段级双层血缘③日志文件——适配格式（JSON解析/正则/关键词/语义识别）→提取操作/运行/接入信息→与静态元数据关联（操作人→开发负责人）。
  tags: [rule, ingestion, AST, lineage]
  task_ids: "[I-T6]"

- id: p172
  title: 采集触发与三级准确性校验规则
  type: rule
  source_chapter: 第6章 元数据 · 6.6.3 采集信息校验/准确性校验
  source_quote: |
    "自动化触发: 采用'实时+定时'结合的模式……构建多层级校验逻辑，先通过语法校验确保元信息格式合规，再通过逻辑校验验证信息一致性，最后由数据管理人员对元数据信息进行抽样检测及审核确认。"(PDF p197)
  summary: |
    触发: 结构变更/脚本更新实时增量采集，日志类定时采集; 校验: 语法→逻辑→人工抽样三级。
  tags: [rule, validation, trigger]
  task_ids: "[I-T6]"

- id: p173
  title: 元数据智能补全两方向与效果保障闭环
  type: rule
  source_chapter: 第6章 元数据 · 6.6.3 元数据智能补全
  source_quote: |
    "规范命名补充: 通过大模型解析……按数据标准生成规范的字段命名……业务含义补充: 为数据添加业务场景相关信息……需建立'校验一反馈一迭代'的闭环机制。"(PDF p197-198)
  summary: |
    两方向: ①规范命名（构建知识集=架构规范+历史业务文档+术语库+命名实例; 按规则如"业务域_核心语义_属性"优化）②业务含义（标注业务场景/关联流程; 固定模板生成字段描述含核心语义、统计口径、建议使用场景; 建议业务负责人）。保障: 分层校验（难补全标记"待补充"人工完善）、反馈迭代（修改意见作训练数据）、动态适配（术语库与规则同步更新）。
  tags: [rule, enrichment, naming-rules]
  task_ids: "[I-T6]"

- id: p174
  title: 元数据智能分类"分层分级"规则
  type: rule
  source_chapter: 第6章 元数据 · 6.6.3 元数据智能分类
  source_quote: |
    "'分层'聚焦数据的业务归属与逻辑关联，'分级'聚焦数据的重要性与敏感程度，兼顾业务适配与管理效率。"(PDF p198)
  summary: |
    分类形式=分层（业务归属/逻辑关联）+分级（重要性/敏感度）; 知识集=行业通用模型（分类框架、合规标准、业务术语）+组织个性化维度规则，转为大模型可识别语料; 需建立知识集动态更新机制定期"保鲜"。
  tags: [rule, classification, layered-grading]
  task_ids: "[I-T6]"

- id: p175
  title: 智能化元数据五层架构（活动-工具-方法）
  type: template
  source_chapter: 第6章 元数据 · 6.6.4 元数据架构设计
  source_quote: |
    "智能化元数据架构分为五层: (1)数据采集层……(2)元数据仓库层……(3)语义与智能分析层……(4)服务与接口层……(5)可视化与应用层。"(PDF p199-201)
  summary: |
    五层: 采集层（Metadata Agent/SQL Parser/CDC+AI血缘推理）/仓库层（"关系+图+向量"混合: Neo4j+PostgreSQL/ClickHouse+Milvus/FAISS）/语义智能层（语义对齐、血缘分析含置信度评分、影响分析自动推送责任人、智能推荐）/服务API层（RESTful/GraphQL/gRPC、事件驱动EDA、元数据即服务MaaS）/可视化应用层（自然语言检索、交互血缘图谱、决策助理）。四目标: 统一化/服务化/智能化/安全合规。
  tags: [template, five-layer-architecture]
  task_ids: "[I-T6]"

- id: p176
  title: 智能运营三大转变（主动元数据/语义优先/Agentic AI护栏）
  type: principle
  source_chapter: 第6章 元数据 · 6.6.5 智能运营
  source_quote: |
    "引入Agentic AI，利用大模型的推理与决策能力，在预设策略护栏内自动触发治理动作（如修复、告警、权限调整），实现从'事后审计'到'实时自愈'的跃迁。"(PDF p203)
  summary: |
    三转变: 主动元数据（实时捕获使用行为/日志/流转上下文）、语义优先（知识图谱+本体+机器可读规则）、代理式AI（预设策略护栏内自动触发治理动作）。智能体引入规范要点: 护栏内行动、事后审计→实时自愈。
  tags: [principle, active-metadata, agentic-ai, guardrails]
  task_ids: "[I-T6, I-TX]"

- id: p177
  title: "需求识别持续运营: AI触发+人工评审"
  type: rule
  source_chapter: 第6章 元数据 · 6.6.5 智能运营
  source_quote: |
    "AI与RAG技术自动扫描业务系统设计文档、API接口发布记录、新BI报表及监管政策变更文件，提取潜在的元数据管理新需求，生成需求候选清单，标注需求来源、关联业务场景及置信度。"(PDF p204)
  summary: |
    四步: AI/RAG扫描生成候选清单（标来源、场景、置信度）→数据管家+管理员评审小组人工审核（剔除误识别、补充隐性需求）→评审通过纳入管理+评审结果反馈微调模型→季度需求复盘（治理委员会牵头）。
  tags: [rule, human-AI, requirements]
  task_ids: "[I-T6, I-TX]"

- id: p178
  title: 打标置信度分档与标签申诉机制
  type: rule
  source_chapter: 第6章 元数据 · 6.6.5 采集与分类的持续运营
  source_quote: |
    "数据管家聚焦高置信度标签（如置信度>90%）进行批量复核，重点审核低置信度标签（如置信度<70%）及争议标签……建立标签申诉机制，业务人员在使用元数据过程中若发现标签不准确，可提交申诉申请。"(PDF p204)
  summary: |
    阈值分档: >90%批量复核、<70%及争议标签重点审核; 人工纠偏作负反馈微调模型; 每半年业务专家评估分类体系合理性; 业务人员可申诉标签、数据管家复核修正。
  tags: [rule, confidence-thresholds, appeal-mechanism]
  task_ids: "[I-T6]"

- id: p179
  title: 元数据质量监控与自愈闭环
  type: checklist
  source_chapter: 第6章 元数据 · 6.6.5 持续监控元数据质量
  source_quote: |
    "漂移检测: 采用局部离群因子(LOF)、孤立森林(IF)等无监督算法及KS检验，捕捉元数据定义……的显著变化……通过Agentic AI自动执行基础修复流程……对于复杂修复任务，由数据管理员牵头。"(PDF p205)
  summary: |
    闭环三环节: ①实时度量与基线（完整性/准确性/一致性/时效性看板+人工设预警阈值; AI动态基线+季度人工复核校准）②漂移与异常识别（LOF/IF/KS检验; 人工区分真异常与误报; 分级一般/重要/紧急，紧急启动快速响应）③智能填充与自愈（KNN/MICE插补; 关键业务元数据人工校验; Agentic AI执行基础修复，复杂修复人工牵头并录入系统作学习样本）。
  tags: [checklist, quality-monitoring, self-healing]
  task_ids: "[I-T6]"

- id: p180
  title: 合规自动化:合规知识图谱+策略即代码PaC（红线）
  type: rule
  source_chapter: 第6章 元数据 · 6.6.5 自动化审计与合规校验
  source_quote: |
    "策略即代码(Policy as Code，PaC): 基于合规知识图谱生成可执行规则，存入Git进行版本控制……将PaC嵌入CICD流程，在元数据变更审批阶段自动拦截合规风险。"(PDF p205-206)
  summary: |
    四机制: ①合规知识图谱（NLP/RAG把GB/T 35273、GDPR法规提取为"主语-谓语-宾语"三元组，法律专家人工审核防大模型幻觉）②PaC（可执行规则入Git版本控制，高风险规则人工审核，嵌入CI/CD左移自动拦截，误拦截人工二次审核）③实时校验干预（违规自动告警+处理建议; 重大违规如核心数据泄露风险须上报治理委员会决策后执行）④KRI风险量化（漂移频率、策略违规尝试次数、核心元数据访问异常次数; 委员会审议阈值）。
  tags: [rule, compliance, policy-as-code, red-line]
  task_ids: "[I-T6, I-TX]"

- id: p181
  title: KPI与KRI协同（表6-6）
  type: template
  source_chapter: 第6章 元数据 · 6.6.5 动态可视化与智能报表
  source_quote: |
    "KPI与KRI协同，实现从绩效评估到风险预控的跃迁。"(PDF p207)
  summary: |
    KPI=回顾性绩效（元数据覆盖率、质量得分月度平均）; KRI=前瞻性风险（元数据漂移事件发生率、策略违规尝试次数、生命周期滞后时间）; KRI须基于历史数据构建上下文、结合风险偏好设定预定义触发值、实时运行并深度集成至风险管理或Agentic AI系统，阈值触发自动生成可操作预警甚至预防性干预。
  tags: [template, KPI-KRI, risk-indicators]
  task_ids: "[I-T6]"

- id: p182
  title: 元数据完整性四指标（表6-7）
  type: calculation
  source_chapter: 第6章 元数据 · 6.9.3 验收标准设计
  source_quote: |
    "元数据覆盖率=已纳管元数据项数/目标元数据项总数×100%（目标>95%）; 自动采集率=自动采集元数据项数/总元数据项数×100%（目标>90%）。"(PDF p216)
  summary: |
    完整性四指标: 元数据覆盖率>95%（已纳管/目标总数）; 自动采集率>90%（自动采集率每提升10%约减少200人天人工操作量）; 属性完整率>90%（填写完整属性项/总属性项，如字段描述、数据类型、敏感级别）; 关联完整率>85%（已建立关联关系/应建立关系，血缘+影响分析）。
  inputs: "[已纳管元数据项数, 目标元数据项总数, 自动采集项数, 总元数据项数, 完整属性项数, 总属性项数, 已建立关联数, 应建立关联数]"
  formula: "覆盖率=已纳管/目标总数×100%(>95%); 自动采集率=自动采集/总数×100%(>90%); 属性完整率=完整属性项/总属性项×100%(>90%); 关联完整率=已建立关联/应建立×100%(>85%)"
  units: "%"
  output: 完整性验收四指标
  missing_conditions: 目标元数据项清单口径由组织定义; 抽样验收要求见各表。
  tags: [calculation, completeness, acceptance-criteria]
  task_ids: "[I-T6]"

- id: p183
  title: 元数据准确性两指标（表6-8）
  type: calculation
  source_chapter: 第6章 元数据 · 6.9.3 验收标准设计
  source_quote: |
    "语义识别准确率=正确语义识别项/总识别项×100%，目标≥90%（初期），逐步提升至95%……血缘追踪正确率=系统血缘链路一致项/抽检链路总数×100%，目标95%。"(PDF p217)
  summary: |
    语义识别准确率: 初期≥90%→95%（案例: 85%→96%后风控模型误判率降40%）; 血缘追踪正确率≥95%（案例: 监管检查响应5天→1天）。验证方式: 抽样比对报告、可视化血缘图+扫描准确业务链路验证。
  inputs: "[正确语义识别项数, 总识别项数, 系统血缘一致链路数, 抽检链路总数]"
  formula: "语义识别准确率=正确识别项/总识别项×100%(初期≥90%→95%); 血缘追踪正确率=一致链路/抽检链路×100%(≥95%)"
  units: "%"
  output: 准确性验收两指标
  missing_conditions: 抽检样本量与抽样方法原文未明确。
  tags: [calculation, accuracy, acceptance-criteria]
  task_ids: "[I-T6]"

- id: p184
  title: 元数据时效性两指标（表6-9）
  type: calculation
  source_chapter: 第6章 元数据 · 6.9.3 验收标准设计
  source_quote: |
    "更新时延=(更新完成时间-变更时间)均值，<5分钟(实时场景)、<24小时(非实时场景); 自动化率=自动更新任务数/总更新任务数×100%，目标≥85%。"(PDF p217)
  summary: |
    更新时延分场景目标（实时<5分钟/非实时<24小时）; 自动化率≥85%（案例89%后录入团队转型"数据治理赋能小组"）。
  inputs: "[更新完成时间, 变更时间, 自动更新任务数, 总更新任务数]"
  formula: "更新时延=均值(更新完成时间-变更时间); 自动化率=自动更新任务数/总更新任务数×100%"
  units: 分钟/小时; %
  output: 时效性验收两指标
  missing_conditions: 实时与非实时场景的划分标准由组织定义。
  tags: [calculation, timeliness, acceptance-criteria]
  task_ids: "[I-T6]"

- id: p185
  title: NLP置信度三档处理规则（0.8/0.6阈值）
  type: rule
  source_chapter: 第6章 元数据 · 6.9.4 AI规则嵌入与智能化度量
  source_quote: |
    "If NLP模型置信度>0.8→自动入库; If 0.6<NLP模型置信度<0.8→提交人工复核，标注易错点用于模型优化; If NLP模型置信度<0.6→标记为待训练样本，触发增量训练流程。"(PDF p217-218)
  summary: |
    语义识别结果按置信度分流: >0.8自动入库、0.6-0.8人工复核（标注易错点）、<0.6待训练样本触发增量训练; 专业领域（医疗、金融术语）优先推送对应领域专家复核。完整性校验示例规则: 缺关键属性→标记"属性不完整"; 无血缘但业务域已定义→"关联缺失"预警; 覆盖率<90%→自动生成缺失清单推送责任人; AI补全内容红色标出，经责任人审核后入库。
  tags: [rule, confidence-thresholds, auto-routing]
  task_ids: "[I-T6]"

- id: p186
  title: 元数据管理KPI考核目标与职责矩阵（表6-3）
  type: rule
  source_chapter: 第6章 元数据 · 6.6.2 管理角色与职责体系
  source_quote: |
    "数据管家: 元数据完整率（目标≥95%）、更新及时性（变更后24小时内）。IT团队: 元数据采集覆盖率（目标≥98%）、系统可用性（目标99.9%）。"(PDF p195)
  summary: |
    考核阈值: 数据管家——完整率≥95%+变更后24小时内更新; IT团队——采集覆盖率≥98%+可用性99.9%。三位一体组织: 决策层（治理委员会: 审批策略、仲裁争议、季度例会）/管理层（DMO: 数据架构师+元数据管理员+安全专员）/执行层（部门数据管家主导业务元数据、系统管理员配合技术采集）。职责矩阵: 制定策略=委员会审批/架构师起草/管家参与; 定义业务元数据=委员会审批/架构师指导/管家主导。
  tags: [rule, kpi-targets, responsibility-matrix]
  task_ids: "[I-T6]"

- id: p187
  title: RAG知识库构建参数与元数据命名规范
  type: rule
  source_chapter: 第6章 元数据 · 6.6.2 统一元数据标准规范
  source_quote: |
    "动态分块策略: 对技术文档按章节与代码块进行双重分割……混合检索机制: 结合向量相似度（余弦距离<0.3）与关键词匹配（BM25算法），将召回率提升至92%。增量更新: 采用时间窗口机制，仅重新处理24小时内发生变更的元数据文档。"(PDF p194)
  summary: |
    RAG三参数: 分块（章节+代码块双重分割，约300字/块）、检索（余弦距离<0.3+BM25混合，召回率92%）、增量（24小时时间窗口）。命名规范: 表名={业务域}{实体}{粒度}（fin_customer_month）、字段名={属性描述}（cust_name/trans_amt）、编码值=业务代码+顺序号（PAY001-支付宝）。字典建设四步: 采集（JDBC自动+人工补录）→清洗校验（"动词+名词"描述规范、外键一致性）→发布管理（语义化版本号V1.2.1、业务与IT双重审批）→应用（集成IDE、嵌入BI）。
  tags: [rule, RAG, naming-conventions]
  task_ids: "[I-T6, I-TX]"

- id: p188
  title: 元数据运维持续改进闭环与责任人机制
  type: checklist
  source_chapter: 第6章 元数据 · 6.9.5 运维与持续改进
  source_quote: |
    "建立'数据采集一指标监控一异常分析一模型迭代一指标提升'的完整闭环，每季度形成指标报告，纳入项目考核。"(PDF p219)
  summary: |
    五环节闭环+季度指标报告纳入考核（案例: 一年内DCMM 2级→3级）; 三组责任人: 技术维护组（稳定与迭代）、数据质量组（指标监控优化）、业务对接组（需求协调）; 定期跨部门协调会形成"技术-业务-管理"三位一体; AI自动诊断（如时延增加建议检查索引）+健康档案主动预防（案例: 更新失败率0.8%→0.1%以下）。
  tags: [checklist, operations, closed-loop]
  task_ids: "[I-T6]"

- id: p189
  title: 元数据指标体系对标三标准
  type: rule
  source_chapter: 第6章 元数据 · 6.9.6 与国家及行业标准的对标
  source_quote: |
    "《数据管理能力成熟度评估模型》(GB/T 36073-2018); 《信息安全技术 数据安全能力成熟度模型》(GB/T 37988-2019); 《信息技术 元数据注册系统(MDR)第1部分: 框架》(ISO/IEC 11179-1:2023)。"(PDF p219)
  summary: |
    指标体系强制对标: DCMM（GB/T 36073）、DSMM（GB/T 37988）、ISO/IEC 11179-1; 对标价值在梳理短板找改进方向而非获取认证。
  tags: [rule, standards-alignment]
  task_ids: "[I-T6]"

- id: p190
  title: 元数据指标体系建设四原则与实践建议
  type: checklist
  source_chapter: 第6章 元数据 · 6.9.2 建设原则/6.9.7 小结与建议
  source_quote: |
    "全面性……可量化: 每项指标都具有清晰的定义、可操作的计算公式和明确的数据来源……可比性: 对标DCMM/DSMM等行业标杆……动态性。……从业务痛点出发选择核心指标，避免'为指标而指标'。"(PDF p216-219)
  summary: |
    建设四原则: 全面性（全生命周期）、可量化（定义+公式+数据来源）、可比性（对标行业标杆）、动态性（动态调整机制）。实践建议: 从业务痛点选核心指标、重团队能力建设、建长效机制融入日常（非一次性项目）、鼓励创新（"元数据创新工坊"收集一线建议）。
  tags: [checklist, metrics-principles]
  task_ids: "[I-T6]"

- id: p191
  title: 元数据支撑GDPR数据主体权利规则
  type: rule
  source_chapter: 第6章 元数据 · 6.6.1 监管合规要求映射
  source_quote: |
    "数据可携带权: 通过元数据追溯'用户消费记录'的全生命周期，生成标准化数据导出包。被遗忘权: 利用元数据血缘图谱，定位并删除关联的用户行为数据及其副本。"(PDF p192)
  summary: |
    合规映射: 《数据安全法》第21条分类分级保护（参照GB/T 35273-2020划分描述性/结构性/管理性元数据; 金融客户账户元数据列"核心数据"加密存储+双因素认证）; GDPR可携带权（全生命周期追溯+标准化导出）、被遗忘权（血缘图谱定位删除关联数据及副本）。
  tags: [rule, GDPR, compliance-mapping]
  task_ids: "[I-T6]"

- id: p192
  title: 数据源类型差异化元数据策略
  type: checklist
  source_chapter: 第6章 元数据 · 6.6.1 业务场景与数据源类型分析
  source_quote: |
    "结构化数据（如关系型数据库表）: 需采集表结构、字段类型、主键与外键关系等技术元数据……半结构化数据（如JSON日志）: 重点记录数据模式(schema)演变及字段含义……非结构化数据（如PDF报告）: 采用OCR技术提取文档结构元数据。"(PDF p192)
  summary: |
    结构化→表结构/字段类型/主外键（Atlas抓取DDL变更日志）; 半结构化→schema演变与字段含义追踪; 非结构化→OCR提结构（章节标题、图表位置）+NLP生成内容摘要（如CT报告提取"病灶位置""诊断结论"）。
  tags: [checklist, data-source-strategy]
  task_ids: "[I-T6]"
```

## 第7章 数据质量管理智能化 (I-T7)

```yaml
- id: p193
  title: 数据质量智能化三转变总纲
  type: principle
  source_chapter: 第7章 数据质量 · 7.1.2 概述
  source_quote: |
    "传统数据质量管理通常采用'定义一度量一分析一改善一控制'的闭环流程。数据质量管理智能化的核心目标是运用AI技术……实现从被动治理到主动预防、从人工判断到智能决策、从单点检测到全链路监控的转变。"(PDF p223)
  summary: |
    保留传统五环节闭环（定义-度量-分析-改善-控制）为骨架，叠加三转变: 被动治理→主动预防、人工判断→智能决策、单点检测→全链路监控。
  tags: [principle, transformation, quality-loop]
  task_ids: "[I-T7]"

- id: p194
  title: 业务驱动原则（数据质量）
  type: principle
  source_chapter: 第7章 数据质量 · 7.3.2 原则
  source_quote: |
    "治理资源的投入应优先聚焦于对关键业务决策、客户体验及人工智能应用具有直接影响的数据资产，并将合规性、安全性要求系统化融入质量规则与管控流程。"(PDF p226)
  summary: |
    资源投向判定: 对关键业务决策、客户体验、AI应用有直接影响的数据资产优先; 合规与安全系统化融入质量规则。
  tags: [principle, business-driven, prioritization]
  task_ids: "[I-T7]"

- id: p195
  title: 全生命周期管控原则——事后检查转向事前预警事中干预
  type: principle
  source_chapter: 第7章 数据质量 · 7.3.2 原则
  source_quote: |
    "数据质量管控应覆盖数据从创建到归档的全过程，并基于客观、透明的量化指标。通过将度量、监测与智能算法嵌入数据流水线，实现从事后检查向事前预警与事中干预的转变。"(PDF p226)
  summary: |
    覆盖创建到归档全过程; 量化指标客观透明; 度量/监测/算法嵌入数据流水线。
  tags: [principle, lifecycle, shift-left]
  task_ids: "[I-T7]"

- id: p196
  title: 自适应持续演进原则
  type: principle
  source_chapter: 第7章 数据质量 · 7.3.2 原则
  source_quote: |
    "数据质量管理的规则、策略与技术体系应具备自学习与自适应能力。系统能够根据执行反馈、业务环境变化及数据特征动态调整质量控制策略，确保治理能力与组织发展同步演进。"(PDF p226-227)
  summary: |
    规则、策略、技术体系三层自适应; 依据执行反馈+业务环境+数据特征三源动态调整。
  tags: [principle, adaptive, self-learning]
  task_ids: "[I-T7]"

- id: p197
  title: 生态开放共赢原则
  type: principle
  source_chapter: 第7章 数据质量 · 7.3.2 原则
  source_quote: |
    "通过建立开放、共享的数据质量标准与评估体系，促进跨部门、跨组织的数据可信流通与协同创新，推动数据要素市场的健康发展与生态繁荣。"(PDF p227)
  summary: |
    开放共享的质量标准与评估体系，服务跨部门跨组织可信流通。
  tags: [principle, open-ecosystem]
  task_ids: "[I-T7]"

- id: p198
  title: 数据质量智能化输入四维度清单
  type: checklist
  source_chapter: 第7章 数据质量 · 7.4 输入
  source_quote: |
    "7.4.1 战略与目标维度……7.4.2 业务规则基准维度……7.4.3 技术基准维度……7.4.4 知识与经验维度。"(PDF p227-229)
  summary: |
    四维输入: ①战略与目标（战略规划/量化目标=各维度数值标准+业务差异化要求+未达标预警阈值/考核制度=指标定义+对象权责+等级奖惩）②业务规则基准（业务需求及约束规则: 目标+流程约束+监管底线; 业务流程信息: 节点定管控位置、输入输出定校验标准、传递关系支撑一致性校验、异常分支定处置规则、节点时效定及时性指标）③技术基准（信息化架构/数据模型概念-逻辑-物理/数据链路与血缘/结构化非结构化业务数据）④知识与经验（数据质量问题清单: 归类根因影响+修复方案效果+复发记录; 多模态提示语料库: 标准模板+场景关联+标签关联+跨模态校验提示语）。
  tags: [checklist, inputs, four-dimensions]
  task_ids: "[I-T7]"

- id: p199
  title: 质量规则智能生成"生成-校验-迭代"闭环
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.1 基于智能化技术的数据质量定义
  source_quote: |
    "利用NLP技术提取的结构化信息，结合知识图谱的统一语义框架生成初始规则，通过机器学习算法根据业务需求变化与实际校验反馈，持续自动优化规则，形成'生成一校验一迭代'的动态闭环。"(PDF p230)
  summary: |
    两步: ①关键数据实体及质量要求提取——从监管政策、业务需求、制度、战略等非结构化文本识别指标名称/业务字段/管控对象+格式规范/取值范围/更新频率等量化规则②规则智能生成——NLP+知识图谱语义框架生成初始规则，ML按反馈持续优化，替代人工编写调整。
  tags: [rule, rule-generation, closed-loop]
  task_ids: "[I-T7]"

- id: p200
  title: 无监督异常检测三法——"让数据自己定义异常"
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.2 异常数据自动检测
  source_quote: |
    "基于'正常数据服从特定分布、异常数据偏离分布'的统计学原理，由算法自主构建数据的'正常模式基线'，将偏离基线的样本判定为异常……无须人工标注样本或预设阈值。"(PDF p231)
  summary: |
    三法: ①离散型异常——密度聚类计算局部密度识别低密度异常点②群体异常——聚类成簇，标记不属于任何簇或簇内占比极低样本③非结构化——深度学习重构正常数据计算重构误差超阈值判异常; 落地走"数据预处理-模型选型-效果验证-落地迭代"闭环。
  tags: [rule, anomaly-detection, unsupervised]
  task_ids: "[I-T7]"

- id: p201
  title: 大规模并行质量检查与加权评分法
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.2 大规模并行质量检查
  source_quote: |
    "量化评分模型采用'加权评分法'，先按业务需求设定各质量维度权重（如准确性、一致性、完整性），再通过固定公式计算单维度得分与总得分，为质量评估提供统一标准。"(PDF p231)
  summary: |
    双支撑: 效率——"分而治之"任务拆解+调度器/执行器架构+分布式分区+内存计算; 量化——多维度加权评分模型把定性"数据好不好"转为定量指标。
  tags: [rule, parallel-checking, weighted-scoring]
  task_ids: "[I-T7]"

- id: p202
  title: 质量问题根因分析三环节（图谱追溯+关联分析+决策树/NLG）
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.3 基于根因分析的数据质量问题分析
  source_quote: |
    "以决策树模型定位精准根因，结合NLG技术生成面向业务的报告……报告中需清晰涵盖'问题根因说明、影响范围界定、业务端受影响程度、初步改进方向建议'四方面内容。"(PDF p232)
  summary: |
    三环节: ①传播路径追溯——血缘图谱构建"数据实体-处理过程-关联关系"语义网络，自动定位初始触发节点与下游受影响节点，追溯时间天级→分钟级②影响因素分析——关联算法挖掘"问题-场景"强关联规则（训练样本=问题类型/时间/系统/场景）③根因诊断——决策树（目标变量=问题类型; 特征变量=传播路径节点/高频场景/处理方式/系统配置参数）+NLG业务化报告四内容。
  tags: [rule, root-cause, decision-tree]
  task_ids: "[I-T7]"

- id: p203
  title: 大模型幻觉三大数据成因（表7-1）
  type: checklist
  source_chapter: 第7章 数据质量 · 7.5.3 大模型幻觉根因分析
  source_quote: |
    "数据质量缺陷……数据缺乏多元性……数据标注不准确。"(PDF p232)
  summary: |
    数据侧幻觉成因: ①质量缺陷（错误、噪声、不一致信息被学习复现）②缺乏多元性（来源单一如仅英文文献，特定领域知识覆盖不全）③标注不准确（标签偏差/不完整导致错误学习）; 对应治理: 清洗标准化、生成式增强多样性、智能标注提升准确性。
  tags: [checklist, hallucination, data-causes]
  task_ids: "[I-T7, I-TX]"

- id: p204
  title: 智能分级修复三环节（识别→分级→定向处置）
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.4 智能分级修复
  source_quote: |
    "工具会将具备明确修复标准的问题自动纳入智能修复池，对于非标准化复杂问题，工具则通过规则匹配与人工标注反馈的双重校验，自动划入人工处理池。"(PDF p233)
  summary: |
    三环节: 问题智能识别（规则引擎+NLP语义解析自动检测）→分级归类（明确修复标准→智能修复池; 复杂问题经双重校验→人工处理池）→定向处置（ML预测性补全+知识图谱关联性补全，如地址缺失跨域调取街道/备案/历史收货地址经实体链接生成高可信补全建议，支持一键批量修复）。
  tags: [rule, tiered-repair, automation]
  task_ids: "[I-T7]"

- id: p205
  title: 生成式数据增强六步流程（图7-4）
  type: template
  source_chapter: 第7章 数据质量 · 7.5.4 智能分级修复（面向AI数据）
  source_quote: |
    "生成式数据增强可通过六个步骤提升数据规模与多样性，其流程如图7-4所示。"(PDF p233)
  summary: |
    六步（图7-4图像解析补全OCR）: ①明确增强目标与需求（增加数据量/提升多样性/生成特定类型; 明确图像/文本/语音/多模态类型）②依目标与数据类型选择生成模型（GAN→高质量图像音频连续数据; VAE→图像文本; Transformers→文本代码序列数据）③针对性预处理（图像归一化/缩放/旋转/裁剪; 文本分词/向量化/去噪; 语音Mel频谱+归一化）④分模型训练（GAN对抗训练生成器判别器; VAE重参数化学隐空间分布; Transformers预训练微调+自注意力）⑤生成新数据（图像GAN/VAE; 文本翻译问答摘要; 语音扩散模型/WaveNet）⑥质量评估与优化（定量: 图像FID/IS、文本BLEU/ROUGE、语音MOS; 定性: 人工检查+调学习率/批量大小等超参）。
  tags: [template, data-augmentation, six-steps]
  task_ids: "[I-T7, I-TX]"

- id: p206
  title: 智能标注五环节流程（图7-5）
  type: template
  source_chapter: 第7章 数据质量 · 7.5.4 智能标注
  source_quote: |
    "该过程主要包括五个环节: 需求分析与方案设计、智能标注数据准备、迭代式人机协同标注、质量检核和验收、数据导出和版本管理。"(PDF p234)
  summary: |
    五环节: ①需求分析与方案设计（明确任务类型; 制定标注规范: 标签含义、边界案例、大量正反例; 按复杂度/数据量/预算选平台LabelStudio/CVAT/Prodigy/Scale AI）②数据准备（收集→清洗去重去模糊→分区待标注/验证/测试）③迭代式人机协同（模型预标注→专家审核修正→模型再训练→主动学习筛选高价值样本再标注）④质量检核验收（随机抽10%-20%由资深专家二审; 重要任务多标注员计算一致率IoU(bbox)/Kappa(分类); 问题批量修正）⑤导出与版本管理（转COCO JSON/Pascal VOC XML/TFRecord; 划分训练验证测试集; 版本化记录更改说明）。
  tags: [template, annotation, five-steps]
  task_ids: "[I-T7, I-TX]"

- id: p207
  title: 修复流程自动化调度"优先级驱动-节点管控-超时预警"
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.4 修复流程
  source_quote: |
    "以'优先级驱动一节点管控一超时预警'为核心，依托工作流引擎实现数据质量问题的全生命周期自动化管控……通过构建多维度优先级评估模型，基于'问题影响范围、数据重要性'等因素对问题进行量化评级。"(PDF p234)
  summary: |
    调度三机制: 优先级评估模型（影响范围+数据重要性量化评级，触发应急或常规队列）; 埋点跟踪工单"接收-处理-复核-闭环"各节点生成可视化看板; 达到预设处理时限自动分级预警催办。修复策略动态优化: 强化学习记录修复规则匹配准确率/自动修复通过率/人工复核修改率/修复后数据复用效果四指标+案例经知识图谱沉淀+相似度匹配推送历史方案。
  tags: [rule, workflow-scheduling, prioritization]
  task_ids: "[I-T7]"

- id: p208
  title: "质量监测控制: 7×24监控+智能派单+审计追踪"
  type: rule
  source_chapter: 第7章 数据质量 · 7.5.5 智能化质量监测控制
  source_quote: |
    "借助实时监测（7×24小时监控+机器学习预测风险）、智能预警（确定责任主体+多维度派单）、精准派单（多渠道通知+明确工单信息），实现问题早处置。"(PDF p235)
  summary: |
    监测闭环: 实时监测→智能预警（定责+多维派单）→精准派单（多渠道通知+工单信息明确）→全流程审计追踪（全程记录节点、看板可视化、生成分析报告与提升建议）。
  tags: [rule, monitoring, dispatching]
  task_ids: "[I-T7]"

- id: p209
  title: 数据质量-模型性能关联优化表（表7-2）
  type: template
  source_chapter: 第7章 数据质量 · 7.5.5 数据质量与AI模型性能闭环
  source_quote: |
    "通过敏感性分析或消融实验，建立数据质量问题（如缺失率上升、标注错误）与模型性能变化（如准确率下降、F1-score波动）的精确量化关系。"(PDF p235)
  summary: |
    分阶段联动: ①业务目标与质量指标对齐（KPI转量化指标; 敏感性/消融实验建立缺失率↔准确率、标注错误率↔F1、分布漂移↔预测漂移相关性）②模型研发期质量内嵌（质量感知特征工程: 缺失值标识、置信度权重入损失函数; 选对质量问题不敏感的树模型XGBoost/LightGBM; 质量评分过滤或动态采样）③训练评估期联合监控（AUC与缺失率/PSI并排看板+联合警报; 按质量切片评估高低质量子集鲁棒性）④线上部署期闭环（EvidentlyAI监控数据漂移与概念漂移; 高不确定性预测转人工审核回流训练集; 预测与业务差异大的样本优先重训; 检测到问题自动触发预案如切换数据源、显著漂移自动重训部署）。
  tags: [template, data-model-linkage, closed-loop]
  task_ids: "[I-T7, I-TX]"

- id: p210
  title: 数据质量得分计算公式（维度加权）
  type: calculation
  source_chapter: 第7章 数据质量 · 7.9.2 质量水平指标
  source_quote: |
    "维度得分=Σ(指标得分×指标权重); 数据质量得分=Σ(维度得分×维度权重)"(PDF p247)
  summary: |
    两级加权: 先百分制对每维度各指标打分加权得维度得分，再按应用场景设维度权重加权得数据质量得分，据此划分质量等级; 兼顾全面性、可比性与可解释性。
  inputs: "[各指标得分, 指标权重, 各维度得分, 维度权重]"
  formula: "维度得分=Σ(指标得分ᵢ×指标权重ᵢ); 数据质量得分=Σ(维度得分ⱼ×维度权重ⱼ)"
  units: 分(百分制)
  output: 数据质量综合得分与质量等级
  missing_conditions: 指标与维度权重取值方法原文未给出（按实际应用场景设置）; 求和上下限为指标数/维度数。
  tags: [calculation, quality-scoring, weighted-formula]
  task_ids: "[I-T7]"

- id: p211
  title: 通用六维质量指标与扩展维度
  type: checklist
  source_chapter: 第7章 数据质量 · 7.9.2 通用数据质量度量
  source_quote: |
    "通用的数据质量度量维度包括完整性、准确性、一致性、规范性、可用性和时效性为核心的指标体系（参考《DAMA数据管理知识体系指南》'第13章 数据质量'）……扩展出可靠性、稳定性等通用指标。"(PDF p247)
  summary: |
    核心六维（完整性/准确性/一致性/规范性/可用性/时效性）+扩展通用（可靠性、稳定性、易用性、多样性与代表性）+智能化场景新增（合规性、可解释性等五大新维度）; 非结构化专属: 完整性、清晰度、多样性、平衡性、场景覆盖度按数据特征分别设计度量规则。
  tags: [checklist, quality-dimensions]
  task_ids: "[I-T7]"

- id: p212
  title: 高质量数据集静态三指标与动态指标
  type: checklist
  source_chapter: 第7章 数据质量 · 7.9.2 高质量数据集度量
  source_quote: |
    "其质量评价涵盖静态指标（如文档规范、合规性、场景适配性）和动态指标（如对模型性能、效率、泛化性、鲁棒性的提升效果）。"(PDF p247)
  summary: |
    静态三指标: 文档完整性（基本信息、内容特征、建设过程、应用说明）、质量合规性（满足AI开发训练基本要求）、场景适用性（显著提升目标场景模型性能）; 动态指标: 通过模型训练与评估结果反向评估对性能、训练效率、泛化、鲁棒性及下游任务的提升幅度。
  tags: [checklist, high-quality-dataset, metrics]
  task_ids: "[I-T7]"

- id: p213
  title: 高质量数据集三分类（表7-8）
  type: template
  source_chapter: 第7章 数据质量 · 7.8.8 分类规划与数据收集
  source_quote: |
    "根据知识内容、来源类型等，可分为通识数据集、行业通识数据集、行业专识数据集。"(PDF p245)
  summary: |
    三类: 通识（通用领域、来源广泛、时效要求低、标注无需专业知识，如新闻/小说/百科）; 行业通识（行业基础共性知识，来源行业报告/论文/文献，时效中等，标注需学科背景或从业经验，如行业术语/通用流程/标准规范）; 行业专识（细分领域深度知识，来源内部业务系统/文档图纸，时效要求高，标注需领域专家指导，如业务数据/高精度采集数据/实验数据）。规划维度: 覆盖区域、业务分类、数据特征类型、覆盖业务实体对象数量。
  tags: [template, dataset-classification]
  task_ids: "[I-T7, I-TX]"

- id: p214
  title: 大模型评测指标（客观+主观五级制）
  type: checklist
  source_chapter: 第7章 数据质量 · 7.9.5 大模型评测指标
  source_quote: |
    "客观评测指标通过对大模型的理解和生成能力进行度量，以准确率、召回率、精确率、F1值、BLEU等作为度量依据。……主观评测……评分采用五级等级制，先给出总体分，再分项打分。"(PDF p248-249)
  summary: |
    客观: 标准化数据集+量化指标（准确率/召回率/精确率/F1/BLEU）; 主观: 人工评相关度、完整度、有效性、连贯性、一致性、遵循性、真实性、有害性八维，五级等级制先总体后分项，取总体及各维度平均分。其他衍生指标: 模型反馈驱动类、因果与可解释性（因果可识别性、反事实丰富度、特征归因一致性）、安全与对抗性（对抗鲁棒性、数据投毒检测率、隐私泄露容忍度）。
  tags: [checklist, llm-evaluation, metrics]
  task_ids: "[I-T7, I-TX]"

- id: p215
  title: 质量规则三类设计与优先级管控规则
  type: rule
  source_chapter: 第7章 数据质量 · 7.10.2 数据质量规则设计
  source_quote: |
    "高优先级规则: 部署于数据产生/流转关键节点，实时阻断违规数据。中低优先级规则: 采用批量异步检测模式，每日生成质量报告。"(PDF p250)
  summary: |
    规则三类: 语法规则（NLP从国家法规、行业标准如ISO8000提取格式要求→正则/SQL校验脚本）、业务规则（AI关联分析挖掘隐性关联生成逻辑一致性规则）、动态规则（自适应模型实时调整阈值）。优先级=影响范围×违规后果严重程度，AI多目标决策自动划分; 高优先级实时阻断（红线）、中低优先级批量异步日报告; 规则冲突由AI仲裁模型按业务场景优先级输出判定。
  tags: [rule, rule-design, priority, enforcement]
  task_ids: "[I-T7]"

- id: p216
  title: 告警三级响应时限规则（30分钟/2小时/次日）
  type: rule
  source_chapter: 第7章 数据质量 · 7.10.3 智能告警与分级响应
  source_quote: |
    "紧急告警通过'短信+电话+系统弹窗'等方式推送至数据质量负责人，并要求在30分钟内响应; 重要告警通过'短信+系统弹窗'推送，2小时内响应; 一般告警生成日报，次日处理。"(PDF p252)
  summary: |
    分级=数据重要性×异常影响范围; 紧急30分钟（短信+电话+弹窗）、重要2小时（短信+弹窗）、一般次日（日报）; 已知可复现问题AI自动触发预定义自愈脚本免人工。
  tags: [rule, alerting, response-time]
  task_ids: "[I-T7]"

- id: p217
  title: 人机协同修复"AI预分析-人工决策-机器学习"闭环
  type: rule
  source_chapter: 第7章 数据质量 · 7.10.3 人机协同修复与学习
  source_quote: |
    "对AI无法自动修复的复杂质量问题（如跨系统数据关联矛盾），构建'AI预分析一人工决策一机器学习'的闭环协同机制……使每一次人工干预都成为训练和提升AI能力的机会，形成'越用越聪明'的良性循环。"(PDF p251)
  summary: |
    AI预分析（问题明细+可能根因+修复建议报告）→人工经修复工作台确认方案→AI记录修复操作形成日志支撑溯源并回流训练; 复杂问题处理持续提升自动化能力。
  tags: [rule, human-AI, learning-loop]
  task_ids: "[I-T7, I-TX]"

- id: p218
  title: 质量效果评估三指标类与AI辅助报告
  type: checklist
  source_chapter: 第7章 数据质量 · 7.10.4 数据质量效果评估
  source_quote: |
    "技术指标: AI质量检测准确率、自动化清洗率、异常预测准确率、告警自愈成功率。业务指标: 数据质量优化后业务KPI的提升幅度。效率指标: 数据质量管控人力成本下降幅度、数据质量问题平均修复时长。"(PDF p252)
  summary: |
    三类评估指标+AI辅助报告三部分（质量现状: 各维度得分+与目标差距+TOP10质量问题; 改进效果: 优化前后对比+业务价值贡献; 待改进项: AI根因分析识别短板）; 优化循环: 模型迭代（超参数搜索、补缺陷样本重训、生成式AI生成修复方案）+规则流程优化（识别高误判率规则调阈值、流程挖掘找瓶颈）。
  tags: [checklist, evaluation, metrics]
  task_ids: "[I-T7]"

- id: p219
  title: 数据质量智能化实施三风险与应对
  type: checklist
  source_chapter: 第7章 数据质量 · 7.10.5 实施风险与应对
  source_quote: |
    "风险点: AI模型过拟合、模型偏见、算力不足导致的监控延迟。应对措施: 采用人工审核交叉验证、增加样本多样性以避免过拟合，定期开展模型偏见检测。"(PDF p253)
  summary: |
    三风险: ①AI技术风险（过拟合/偏见/算力不足→人工交叉验证、样本多样性、定期偏见检测、动态扩容）②业务适配风险（与现有流程冲突、需求变化失效→设计期兼容性测试、需求变更响应机制）③组织协作风险（跨部门不畅、接受度低→定期跨部门会议、AI工具培训、简易操作手册降门槛）。总原则: "业务驱动、数据为核心"。
  tags: [checklist, risks, mitigation]
  task_ids: "[I-T7, I-TX]"

- id: p220
  title: 智能体Prompt工程四方法
  type: checklist
  source_chapter: 第7章 数据质量 · 7.8.7 智能体Prompt工程常用方法
  source_quote: |
    "Prompt模板与模式设计……上下文增强与知识注入……多轮对话与链式思维提示……Prompt自动化优化与评测工具。"(PDF p244)
  summary: |
    四方法: ①模板与模式（Zero-shot仅清晰指令/Few-shot少量示例; 复杂任务拆解建模块化模板、约束输出格式）②上下文增强（结构化知识库注入、RAG、优化上下文窗口、反馈闭环）③多轮对话与CoT（分步推理、多轮分解、ReAct方法、记录中间结果提升可解释性）④自动化优化与评测（自动搜索候选Prompt、强化学习驱动、评测工具+多目标优化循环迭代）。
  tags: [checklist, prompt-engineering, agent]
  task_ids: "[I-T7, I-TX]"

- id: p221
  title: 智能化数据标注四方法
  type: checklist
  source_chapter: 第7章 数据质量 · 7.8.6 智能化数据标注方法
  source_quote: |
    "自动标注与弱监督方法……人机协同标注平台……主动学习与样本选择……标注一致性与质量控制。"(PDF p244)
  summary: |
    四方法: 自动标注与弱监督（规则标注、模型预测标签、多信号融合快速生成初始标签+人工校验降成本）、人机协同平台（预标注+人工校验、交互反馈优化模型、动态分配任务）、主动学习与样本选择（不确定性采样、多样性选择、迭代更新挑"高价值"样本）、一致性与质量控制（冲突检测仲裁、多标注者共识、持续质量审计）。
  tags: [checklist, annotation-methods]
  task_ids: "[I-T7, I-TX]"

- id: p222
  title: 高质量数据集构建五环节
  type: checklist
  source_chapter: 第7章 数据质量 · 7.8.8 高质量数据集构建及优化方法
  source_quote: |
    "1.分类规划与数据收集……2.数据筛选与清洗……3.数据标注质量控制……4.增量式数据扩充……5.数据集迭代优化。"(PDF p245-246)
  summary: |
    五环节: 分类规划与收集（按业务场景分类规划）、多层次智能筛选与清洗（大规模去噪声去不一致）、标注质量控制（多层级校验+一致性评估保证跨批次跨团队一致）、增量式扩充（数量+覆盖场景+类别分布+模态多样性，形成持续迭代供给链）、迭代优化（基于模型反馈动态更新，质量与性能闭环，从一次性构建转向持续迭代智能化系统）。
  tags: [checklist, dataset-construction]
  task_ids: "[I-T7, I-TX]"
```

## 疑点记录

1. **OCR噪声已按语境校正，个别存疑处**:
   - p66 流程运营成本公式 "Σ(单个流程指标加工周期)×单位时间成本"（PDF p083）原文OCR破碎，"指标加工周期"疑为"单据加工周期"或"任务加工周期"，已按原文保留并标注。
   - 表5-1 目标值经OCR校正（如"单模型设计周期≤40小时""需求变更响应≤4小时"），原文作"过40小时/乏4小时"，按"≤"理解，建议阶段1.5对原书图像复核。
   - p110 阈值"关键数据实体标准化率低于80%"中"实体"二字由语境补全（原文该处OCR清晰，可信）。
2. **口径冲突/未定义**:
   - 人员依赖减少"平均培养每人每年全部成本"（p26/1.9.3）统计口径原书未定义。
   - 元数据血缘追踪正确率"抽检链路总数"的抽样方法未定义（p183）。
   - 各域"工作量"计量单位未统一（p22 效率公式），需各域实例化——原书明示由各章实例化，非缺漏。
3. **章节边界**: 第1章文件末尾含第2章开头（p057起）、第3章文件含第4章开头（p118起）等重叠约1-2页，已按内容归属正确分章，无重复提取。
4. **图示辅助使用**: 仅1次（图7-4），恢复六步骤名; 图1-5 智能化数据管理框架图、图6-6/6-7 架构图等为框架类图（framework-extractor职责范围），未做图像解析。
5. **与后续去重相关**: 各章"目标与原则"中的业务驱动/人机协同等原则在多章重复出现（原书各章独立表述），本文件按"不筛选、宁多收"全量保留，阶段1.5去重时注意合并同义原则（如 p078/p36/p80/p116/p141/p194 等"业务驱动/人机协同"族）。
