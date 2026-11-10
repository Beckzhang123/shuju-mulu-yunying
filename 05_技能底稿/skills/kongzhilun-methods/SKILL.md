---
name: kongzhilun-methods
description: |
  《控制论与科学方法论》(金观涛/华国凡)23张方法卡入口：可能性空间、控制能力核算、共轭控制、负反馈设计、滤波七法、稳态预言、飞跃-渐变判据、黑箱建模。查控制论方法/系统稳定/质变变革/信息核验时用；不做数学推导与控制工程实现。
metadata:
  cangjie.generated-by: cangjie-tools v2.5.0
  cangjie.variant: router
  cangjie.bundle-id: kongzhilun-methodology-20261110
  cangjie.capability-count: 23
  cangjie.entrypoint-count: 8
---
# 控制论与科学方法论 — 来源路由入口（compact pack）

## 触发与不触发

**适用**：与本书能力域相关的咨询与任务（见下方路由表的意图列）。
**不适用**：
- 控制论数学推导（传递函数/状态空间方程/势函数偏微分）——本书定位是撇开数学的方法论
- 现代控制工程实现细节（PID整定/执行器选型）
- 纯哲学史、作者生平、版本考据类问题（只给概览层）
- 与本书五域无关的通用思维框架查询（走thinking-frameworks等已装技能）
- 现代复杂性科学术语（幂律/网络科学/混沌边缘）——超出1983年成书边界，如实说明

## 核心原则（常驻速览，概览类问题读到这里即可回答）

1. 一切分析和改造从列可能性空间开始：控制=使它缩小，信息=缩小的传递，认识=靠反馈调节逼近
2. 能不能做到先核算：所需控制能力=状态总数/目标态数，工具多次使用按连乘积累；不可解就明说不硬试
3. 任务直接做不了就变换：共轭控制L⁻¹AL把任务搬到可行域执行再映射回来
4. 纠错机制必须过负反馈两条件完备性检验（出目标差即自动减小+纠偏能积累），缺一即为假闭环
5. 预言系统走向看稳态结构：划界→穷举可能结构→筛掉不稳→比谁更稳即终态
6. 判别质变是飞跃还是渐变看中间过渡态稳定性，不看变化速度
7. 研究未知系统按黑箱建模循环；模型与实验不符时先查逼近真理五条件再决定改不改模型

## 能力路由（先读本表，按意图加载 1 张能力卡）

| 用户意图 | 先读 | 补读/备注 |
|---|---|---|
| 分析事情的各种可能走向；判定一个目标算不算真控制目标；任务开题时结构化列出可能性空间；识别伪控制目标避免无的放矢 | references/capabilities/possibility-space-control-premise.md | references/capabilities/control-capacity-feasibility.md、references/capabilities/black-box-modeling-loop.md |
| 判断任务以现有工具做不做得到；算最少几次几轮才能定出目标；做仪器精度或工具选型；确认数学不可行并止损；通过放宽目标移动可行性边界 | references/capabilities/control-capacity-feasibility.md | 已晋级为独立 Skill `control-capacity-feasibility`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 设计最优分组或分批方案；让每一步测试的区分力最大；给诊断树或排查流程分层配额；诊断分支失衡的分组方案 | references/capabilities/optimal-search-partition.md | references/capabilities/control-capacity-feasibility.md |
| 无从下手时合法起步试错；反复失败后检查探索范围是否漏维；判断暴力扫描值不值得；检查被常识偏见排除的选项 | references/capabilities/random-control-exploration.md | references/capabilities/memory-control-trap-ordering.md、references/capabilities/control-capacity-feasibility.md |
| 逐项排除定位唯一问题源；建立不出错的已排除清单；排定安全的尝试顺序；设计排查SOP或搜索去重逻辑 | references/capabilities/memory-control-trap-ordering.md | references/capabilities/random-control-exploration.md |
| 任务无法直接完成时找变通执行方案；设计工具或自动化系统的感知-决策-执行分解；缺技能或缺量程时借道可行域完成任务；复杂现实问题先抽象到概念域运算再还原；分析某个工具/新技术的本质价值 | references/capabilities/conjugate-control.md | 已晋级为独立 Skill `conjugate-control`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 设计自动调节或纠偏闭环回路；检验既有流程是否真闭环还是半反馈假闭环；判断该不该做起来看还是先完善计划；为未知对象选可连续测量的方向性指标；为单向传递场景补接受方反馈通道 | references/capabilities/negative-feedback-design.md | 已晋级为独立 Skill `negative-feedback-design`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 诊断越演越烈的螺旋恶化是不是恶性循环；评估恶化趋势会不会自行停止或走向崩溃；选择恶性循环的截断干预点；识别负反馈恶化为正反馈的互化点；核查正反馈是否为应保护的增长引擎 | references/capabilities/positive-feedback-vicious-cycle.md | references/capabilities/stability-conversion-toolbox.md、references/capabilities/self-propagation-control.md |
| 审计汇报/预测/情报哪些有区分度、哪些是正确废话，并排信息收集优先级；诊断"控不了/不随意"的任务是控制手段缺还是信息通道缺，给出仪表化外化方案；对经人转述的证词/二手报告按加工链打折并要求关键细节独立佐证；按可加性合并多条消息的信息量，等价换算成一次性告知 | references/capabilities/information-amount-audit.md | references/capabilities/channel-capacity-matching.md、references/capabilities/filtering-seven-methods.md |
| 核算沟通渠道/报告制度/告警升级机制的容量瓶颈并决定扩容方向；判定通道欠载（传不出）还是过载（浪费且干扰增加），反对越精密越好；用信号组合（短/长/不响编码）扩容可辨状态数；信息失真时按控制干扰/自然噪音/主观干扰三分类定位，为滤波选型做前置诊断；为重大信息通道建立"严禁挪用"的治理纪律 | references/capabilities/channel-capacity-matching.md | references/capabilities/information-amount-audit.md |
| 对来源不一的消息/数据/证据做多源交叉核验并输出可信度结论；审计多个"独立来源"是否共享同一环节（假异通道），防止互证假象；为重大决策（尽调/供应商/投资/科学假设）设计核验流程与冗余（双岗制）；治理接收端信息过载（反馈筛选）与断续信号采集（同步门控） | references/capabilities/filtering-seven-methods.md | 已晋级为独立 Skill `filtering-seven-methods`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 设计文档/档案/日志/知识库，保证存得住且未来读得出、读得对；审查历史遗留文档/数据还剩多少可用信息、缺什么解码材料；识别伪储存（口头转述、不落盘状态、同生灭镜像）并换载体；把"X携带信息"翻译成可能性空间缩小的控制链并找脆弱环节 | references/capabilities/information-storage-three-checks.md | references/capabilities/information-amount-audit.md |
| 判断告警/体检指标/风险信号亮起后事件真实概率（纠正基础比率忽视）；评估"命中率90%"类筛查/检测方案在低基础率下的误报含义；用集合包含传递检验推理合法性与偷换概念；察觉思维/讨论在固定念头间闭环打转并强制换信息源跳出 | references/capabilities/base-rate-correction-thinking.md | references/capabilities/conjugate-control.md |
| 量化比较两个团队/流程/制度的组织化程度（约束降维→信息量比特）；评审新规则约束了什么、空转规则识别与信息代价估价；组织散架征兆下诊断规则失效还是信息通道断裂；把"加强组织建设"翻译成可审计的度量对象 | references/capabilities/organization-degree-measurement.md | references/capabilities/self-organization-design.md |
| 预测复杂系统/政策/市场的长期终态；划定系统边界（哪些因素纳入、哪些忽略）；分析互为因果纠缠、单因素分析失灵的问题；设计改变顽固现状的干预（破坏自然稳态建新稳态） | references/capabilities/steady-state-prediction.md | 已晋级为独立 Skill `steady-state-prediction`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 诊断并治理反复振荡/周期性波动；打破过于稳定的僵局（或让失控趋稳）；判断持续衰退对象是否已过灭绝临界（救不救得回） | references/capabilities/stability-conversion-toolbox.md | references/capabilities/positive-feedback-vicious-cycle.md |
| 诊断"改革总被拉回原样/周期性整顿回潮"的组织或制度；区分真变革与用动荡伪装的停滞；为超稳定系统设计破局方向 | references/capabilities/ultrastable-system-diagnosis.md | references/capabilities/steady-state-prediction.md、references/capabilities/self-organization-design.md |
| 判断增长（用户/债务/谣言/风险）会不会失控；引爆病毒式增长/裂变；断根式遏制失控增长（断链而非杀一批） | references/capabilities/self-propagation-control.md | references/capabilities/positive-feedback-vicious-cycle.md |
| 冷启动团队/社区/知识体系并让其自运转；通过核心班子/授权/工具放大自身能力；学习与培训设计（先立关键概念防错误概念先入为主）；检测放大微弱信号（超级放大器思路） | references/capabilities/self-organization-design.md | references/capabilities/organization-degree-measurement.md、references/capabilities/ultrastable-system-diagnosis.md |
| 判断一场变化/转型是飞跃（突变）还是渐变；评估系统会不会突然崩溃或已处缓慢质变中；设计变革路径：快切还是渐进、如何控制动荡风险；裁决"这算不算质变/突变"的概念争论；判断物种/技术/组织的演化方式 | references/capabilities/leap-vs-gradual-criterion.md | 已晋级为独立 Skill `leap-vs-gradual-criterion`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 政策/补贴/矫正措施退出后不回弹的力度设计；判断回调要不要矫枉过正、需要多大反向力度；诊断两极分化、中间态消失的现象（市场/组织）；把控质变爆发时机（推迟=排除干扰，提前=加大干扰） | references/capabilities/critical-region-hysteresis-signals.md | references/capabilities/leap-vs-gradual-criterion.md |
| 接手/研究完全不了解的系统（遗留代码、新组织、新市场）；决定研究策略：先黑盒试探还是先解剖内部；为未知对象建立系统的认识计划；评审调研/分析的完整度（变量清点是否做全） | references/capabilities/black-box-modeling-loop.md | 已晋级为独立 Skill `black-box-modeling-loop`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 诊断"反复迭代/实践却不收敛"的认识故障；评估理论/报告/假设是否可检验（信息量/可证伪）；实验数据不支持理论时的坚持-放弃决策；迭代机制的节奏与修正幅度设计（防极端摇摆）；复盘团队"翻烧饼"式政策摇摆 | references/capabilities/truth-approximation-five-conditions.md | references/capabilities/black-box-modeling-loop.md |

**非能力类查询**：
- 书名/作者/章节/整书概览 → references/overview.md
- 术语解释 → references/glossary.md
- 决策规则速查（不需要原文依据时） → references/cheatsheet.md
- 完整意图与关键词索引（本表未覆盖的意图先查这里） → references/capability-index.md

## 加载规则

- 每次任务先读本文件，再按路由表加载 **1** 张能力卡；任务明确跨域时最多加载 2 张。
- 概览/书名类问题不加载能力卡，用「核心原则」与 overview.md 回答。
- 路由表与 capability-index.md 都无法命中的意图，明确告知超出本书范围，不要硬套。

## 边界与判停

- 用户任务超出本书五域（控制/信息/系统/质变/认识论）时明确说明并建议更合适技能
- 计算类任务缺必要输入（天平次数/球数/状态数）时先询问，不静默猜值
- 社会系统应用时声明类比边界：原书机制是定性外推，非同构定量结论
- 需要本书没有的数学证明时停止，说明本书只给到判定规则层
