# verified.md — 阶段 1.5 三重验证结果

> 验证版本: task-first-v2 | 候选池: 347 条 → 归并 16 能力簇 + reference 若干
> V1 抽验: 主线程对 6 个核心簇回原文核对（description极简公式/三问判断表3-4/三类操作3.1.1/三道安全闸3.5.1/评测循环6.4/三阶段分析法7.2），6/6 属实，extractor 转述可信
> 归并原则: framework 条目为主轴，principle/case/counter 按簇挂靠；f/p 重复对保留 framework 为 canonical（如 p02→f01），不重复计数

## A. 能力簇验证条目

```yaml
id: cap-01
slug: description-writing
title: description 写作与触发排查
type: procedure
importance: critical
sources: [f13, f14, f15, p30-p39, c03, c05, c06, ce06, ce10, ce11, ce12, ce13, ce14]
source_evidence:
  - location: 第2章 2.3（PDF p058-p068）；抽验原文: 极简公式与速查清单逐字属实
V1_source_sufficiency:
  passed: true
  reason: 单章完整给出 极简公式(功能定义+触发场景/触发词)、三档判定(太模糊/太精确/刚刚好)、人称规则(去人称代词)、长度口径(约100字不超200字/官方130-150字符)、反向触发词、六项速查清单、触发测试三步法、触发条件禁写正文、语义匹配机制；无未解决冲突
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 技能"周报生成"，用户平时说"帮我整理本周工作记录"
  steps: 功能定义(把聊天记录/零散条目整理成结构化周报) + 触发场景(用户提及周报、本周总结、工作汇报时触发；不用于会议纪要或日报) → 套三档判定(刚好) → 去人称 → ≤100字 → 反向触发词排"日报" → 触发测试: 新对话说"帮我弄个这周的工作总结"验证命中
  expected: 产出一条可触发 description，且相邻技能(日报/纪要)不抢活
V3_task_utility:
  passed: true
  expected_benefit: 直接解决"技能装了不触发/误触发"最高频痛点；统一写法口径；T2 核心
decision: verified
promotion_hint: promoted（独立意图"写/改 description、技能不触发"高频且契约完整）
---
id: cap-02
slug: worth-it-judgment
title: 值不值得做成技能（三问四限）
type: framework
importance: critical
sources: [f18, f19, f20, p50, p51, p52, p162, f27, ce18, ce22, ce23, ce24, c07]
source_evidence:
  - location: 第3章 3.2（PDF p075-p080，表3-4/表3-5/图3-8）；抽验原文: 表3-4 逐字属实
V1_source_sufficiency:
  passed: true
  reason: 表3-4 三问判断表(做的频率/一致性要求/流程成熟度 × 提示词就够了/值得做成技能) + "满足得越多越值得" + 三种不该做(配置/工具/提示词分流) + 四个限制与对策 + 表3-5 六方向速查 + 三次规则(做过三次即值得) 完整在一处
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "每次给领导发邮件前都要斟酌语气，每周2-3次，格式基本固定但内容各异"
  steps: 三问逐项判(频率:每周多次✓/一致性:语气格式需统一✓/成熟度:已有固定套路✓) → 3/3 满足 → 再排三种不该做(非纯配置/非工具本身/非一次性提示词) → 结论: 值得，方向属"写作辅助"
  expected: 三问打分表 + 值不值得结论 + 若值得给出技能方向
V3_task_utility:
  passed: true
  expected_benefit: 防止过度技能化(锤子找钉子)与无效投入；决策入口统一口径；T4
decision: verified
promotion_hint: promoted（独立意图"这个任务该不该做成技能"）
---
id: cap-03
slug: task-decomposition
title: 三类操作任务拆解法
type: framework
importance: critical
sources: [f17, f16, p46, p47, p48, p49, c08, ce19, ce20]
source_evidence:
  - location: 第3章 3.1（PDF p071-p074，图3-1/表3-1/表3-2）；抽验原文: 3.1.1 逐字属实
V1_source_sufficiency:
  passed: true
  reason: 三类操作定义(执行规则=规矩定过一次每次一样/做判断=没有固定答案看情况/调外援=智能体没有的工具连外部) + 做菜比喻 + 表3-1 占比对照 + 任务拆解表模板(表3-2) + 拆任务三陷阱 + 三种设计套路映射 完整
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "每月出一份电商月度运营报告"
  steps: 列全部环节(取数/清洗/算GMV与转化/判断异常波动/查外部行业数据/写结论/排版) → 逐环节标三类(执行规则: 保留两位小数、排版模板; 做判断: 哪些波动值得关注、结论重点; 调外援: 连数据库取数、行业数据源) → 填拆解表 → 数占比
  expected: 一张填好的三类操作拆解表，作为后续分工/固化的输入
V3_task_utility:
  passed: true
  expected_benefit: 拆开才能看清哪些环节值得固化、该给模型还是脚本；五步走第一步；T3
decision: verified
promotion_hint: promoted（独立意图"帮我拆解这个任务"）
---
id: cap-04
slug: model-vs-script
title: 模型 vs 脚本分工决策
type: framework
importance: high
sources: [f21, f22, f23, p53, p54, p55, p56, p57, p58, p147, p148, c08, ce21]
source_evidence:
  - location: 第3章 3.3/3.4（PDF p080-p086，表3-6）；第7章 7.2/7.3 复现
V1_source_sufficiency:
  passed: true
  reason: 分工规则(判断给模型/规则给脚本) + 粒度按性质不按步骤 + 终判标准(同样输入应产生同样输出→脚本) + 表3-6 四维对比 + 三策略选择(语义驱动提示词/规则驱动脚本/混合驱动技能) + 工具选择顺序(内置→命令行→代码库→MCP) + 工具给能力技能给经验
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 拆解表中环节"数据精度保留两位小数"与"判断哪个异常值值得深挖"
  steps: 前者: 同样输入应产生同样输出? 是 → 脚本/规则固化；后者: 无固定答案需看情况 → 模型判断；再按三策略选载体(混合→技能内含规则+判断指引)
  expected: 每个环节标注 模型/脚本/混合 + 载体建议
V3_task_utility:
  passed: true
  expected_benefit: 消除"规则性任务靠模型硬打导致漂移"的系统性错误；T5
decision: verified
promotion_hint: promoted（独立意图"这步交给模型还是写死脚本"）
---
id: cap-05
slug: security-gates
title: 技能安全三道闸与红线
type: framework
importance: critical
sources: [f25, f26, p59, p60, p61, p62, p63, p07, p08, p133, p134, ce04, ce25, ce26, ce27]
source_evidence:
  - location: 第3章 3.5（PDF p086-p089，图3-6）；第6章 6.5 安全分层；抽验原文: 3.5.1 逐字属实
V1_source_sufficiency:
  passed: true
  reason: 三道闸(最小权限/门禁卡、执行前二次确认、可追溯/摄像头) + 可信来源铁律 + 安装第三方技能安检五项 + 四个好习惯 + 安全红线清单 + 风险三级分层(个人/团队/社区) 完整；附录E线上缺口已标注(见 needs-review)
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 用户要从社区安装一个含 Python 脚本的技能并处理本地销售数据
  steps: 来源核验(官方/可信社区?) → 安检五项(读SKILL.md/查脚本行为/看URL/查权限要求/搜口碑) → 权限最小化(仅读销售目录) → 首跑用脱敏样例数据+逐条确认 → 事后查操作记录
  expected: 安装前安检结论 + 运行防护配置清单
V3_task_utility:
  passed: true
  expected_benefit: 技能=可执行代码权限，安全闸防 API Key 泄露(万元账单真实案例)/投毒/注入；T 安全
decision: verified
promotion_hint: promoted（独立意图"装别人的技能安全吗/技能安全清单"，安全独立成卡不与制作混）
---
id: cap-06
slug: skill-structure
title: SKILL.md 结构与技能文件夹组织
type: procedure
importance: high
sources: [f04, f02, f11, p09, p10, p14, p15, p16, p17, p18, p19, p25, p26, p29, ce05, ce09, ce16]
source_evidence:
  - location: 第1章 1.3/第2章 2.2（PDF p029-p057）
V1_source_sufficiency:
  passed: true
  reason: SKILL.md 三部分(name/description/正文) + 技能文件夹标准结构模板 + 存放层级与优先级 + 两种创建方式(直接创建/对话调试后固化,须同一对话) + 关联文件引用规则(条件+相对路径只引一层) + 正文长度硬指标(5000词元/500行) + 命名规则
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 新建"interview-notes"技能，含转录稿样例与提示词模板两个附属文件
  steps: 建文件夹 skills/interview-notes/ → SKILL.md(name+description+正文操作指引) → 附属文件放同级 references/ → 正文按"当X时读取文件Y"条件引用(相对路径一层) → 校验行数≤500
  expected: 一个结构合规的技能文件夹树
V3_task_utility:
  passed: true
  expected_benefit: 结构规范是所有技能的地基；统一组织减少翻找与误引用；T1/T6 基础
decision: verified
promotion_hint: router（与制作流程强耦合，经路由入口到达；"写技能"意图与 cap-08/09 重叠）
---
id: cap-07
slug: progressive-disclosure
title: 按需加载三层与上下文管理
type: framework
importance: high
sources: [f10, f12, p16, p22, p23, p24, p27, p28, ce07, ce08, ce15, ce17]
source_evidence:
  - location: 第2章 2.2/2.4（PDF p050-p070）
V1_source_sufficiency:
  passed: true
  reason: 渐进式披露三层(名片description→正文SKILL.md→关联文件,用到才读) + 词元估算口径(1汉字≈1.3词元) + 中文环境技能数量预算测算 + 上下文"变笨"双因 + 管理三技巧(常驻克制/主文件克制/适时清空)
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 用户已装 25 个技能且报告"AI 越聊越笨、经常漏要求"
  steps: 算名片预算(25×description词元) → 判超支 → 精简低频技能/合并相近 → 正文超500行部分外移关联文件 → 提示适时清空对话
  expected: 一份减负方案(卸载/合并/外移清单)
V3_task_utility:
  passed: true
  expected_benefit: 解释并解决"装多了变笨"高频问题；给技能瘦身统一口径
decision: verified
promotion_hint: router（"为什么变笨/怎么瘦身"可经路由入口；与 description 卡近邻，触发词可区分）
---
id: cap-08
slug: skill-design
title: 技能设计法（痛点→需求卡→设计四招）
type: procedure
importance: high
sources: [f46, f47, f48, f49, p109, p110, p111, p112, p113, p114, p115, p116, p117, p118, p119, p120, p84, p164, c18, c19, c20, c28, ce47, ce48, ce49, ce50, ce51]
source_evidence:
  - location: 第6章 6.1-6.3（PDF p148-p159）
V1_source_sufficiency:
  passed: true
  reason: 痛点诞生路径(好技能从真实痛点长出来) + 需求卡六问(5分钟定骨架) + 设计四招(踩坑点[信息密度最高]/可容错三方面/可扩展-开闭原则与维度组合-跑通后再考虑YAGNI/跨对话记忆单独维护记录文件) + 设计检查清单八项 + 人机协作分工表 + 文件夹结构三级演进 + 成熟四阶段 + 该不该拆分两问
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "我每周要从微信群聊里汇总精华消息，手动翻太累"（c20 真实案例改编输入）
  steps: 痛点确认(高频/重复/有明确产出) → 需求卡六问(谁用/输入/输出/流程/边界/验收) → 四招设计(踩坑点:消息格式五花八门→写处理规则;可容错:解析失败跳过并记录;可扩展:群维度参数化;跨对话记忆:history.json 断点) → 过八项检查清单
  expected: 一张填好的需求卡 + 设计要点清单
V3_task_utility:
  passed: true
  expected_benefit: 把"想做技能"到"动手写"之间的空白填上；防过早固化错误流程；T8 前半
decision: verified
promotion_hint: router（"从零设计一个技能"与制作全流程意图重叠，由路由入口承载更完整路径）
```

```yaml
id: cap-09
slug: skill-authoring
title: 技能写作法（三型分类与模板）
type: procedure
importance: high
sources: [f28, f29, f30, f31, f32, p65, p66, p67, p68, p69, p70, p71, p72, p73, p74, p75, c09, c10, c11, ce28, ce29, ce30, ce31, ce32, ce36]
source_evidence:
  - location: 第4章全章（PDF p090-p114，三个完整案例）
V1_source_sufficiency:
  passed: true
  reason: 三型分类(约束型=写作风格类全程约束/模板型=会议纪要类输入到固定格式/流程型=文章配图类多步工作流) + 四步循环(投喂样本→分析特点→起草→试写对比迭代,专治AI味儿) + 四段式模板(写作特点/要求/禁止/示例) + 模板型结构(输入说明/输出格式/写作原则/输出示例) + 配图五步(含人拆≠机做改写) + 禁止清单长度与优先级
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 为自己做一个"小红书标题生成"技能（约束+模板混合诉求）
  steps: 先按三型归类(模板型为主: 输入笔记内容→输出3个标题选项) → 套模板型结构四段起草 → 需要风格约束部分借四步循环(投喂自己历史爆款标题→提取特点→写入写作原则) → 控制禁止清单长度
  expected: 一份结构完整的 SKILL.md 草稿
V3_task_utility:
  passed: true
  expected_benefit: 三型分类让新手不用从零构思结构；模板直接套用降低写作门槛；T6 核心
decision: verified
promotion_hint: router（"帮我写一个XX技能"经路由入口，配合 cap-06/08 完整服务）
---
id: cap-10
slug: iterate-and-verify
title: 技能迭代法与三步验证
type: procedure
importance: high
sources: [f33, f34, p76, p77, p78, p79, p80, p85, p130, c12, c22, ce32, ce33, ce34, ce56]
source_evidence:
  - location: 第4章 4.4/4.5（PDF p108-p113）
V1_source_sufficiency:
  passed: true
  reason: 迭代互动模式(人指挥智能体动手,不亲手改) + 发现即改 + 两大改技原则 + 三步验证(触发/功能/对比) + 一次只改一个问题 + 改完必须新旧对比 + 治病治根不打窄补丁 + 文件保存两条规矩
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 用户发现纪要技能把"待办"漏了，且输出偶尔夹英文
  steps: 一次只改一个: 先修待办遗漏(向智能体描述问题让它改) → 三步验证(触发:新对话唤起/功能:跑模拟稿看待办/对比:新旧输出并排) → 通过后再改英文问题 → 若同类问题反复,停窄补丁改通用规则
  expected: 两个问题分别修复且各有验证记录
V3_task_utility:
  passed: true
  expected_benefit: 防"一次改多个引入新冲突""窄补丁越打越破"；统一验证口径；T9 日常层
decision: verified
promotion_hint: router（日常小改，与 cap-11/12 构成迭代体系，经路由入口）
---
id: cap-11
slug: eval-loop
title: 评测循环（Eval）
type: procedure
importance: critical
sources: [f50, p121, p122, p123, p124, p125, p126, p127, p128, p129, p131, c21, c23, ce52, ce53, ce54, ce55, ce57]
source_evidence:
  - location: 第6章 6.4（PDF p159-p168，图6-8）；抽验原文: 评测循环四步与测试用例三要素逐字属实
V1_source_sufficiency:
  passed: true
  reason: 评测循环四步(备考题→定标准→跑打分→改再跑) + 防退化定位 + 测试用例三要素(指令/输入/期望结果)与三要求 + 先定考题再测考生(防第一印象绑架) + 检查项具体可判对错 + 有/无技能对比打分 + 看实质不放水记依据 + 客观检查+主观验收两条腿 + 治根三心法
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 翻译技能升级后想确认没退化（c23 情境改编）
  steps: 备考题(5条典型翻译指令+原文+期望要点,先于跑测试写好) → 定标准(术语准确/风格一致等可判对错检查项) → 新旧版本各跑一遍记分(不放水) → 4/5 vs 0/5 式对比定位弱项 → 对症改后重跑全题
  expected: 一张记分表 + 改进点清单
V3_task_utility:
  passed: true
  expected_benefit: 把"感觉变好了"变成可复现证据；防升级引入退化；T9 系统层
decision: verified
promotion_hint: promoted（独立意图"怎么测试/评测技能"）
---
id: cap-12
slug: v1-v3-iteration
title: V1→V3 版本迭代策略
type: framework
importance: high
sources: [f52, f53, p64, p138, p139, p140, p141, p142, p159, p160, c24, c25, c26, ce61, ce62, ce64, ce66]
source_evidence:
  - location: 第7章 7.1-7.4（PDF p172-p197，表7-1/V1-V3对照）
V1_source_sufficiency:
  passed: true
  reason: 三版本路径(V1能用-20多行先跑通/V2会想-注入思考框架/V3交付-挂参考文档出HTML报告) + 六步节奏(痛点→决策→提需求→产出→测试→吃狗粮) + V1设计四取舍(边界只改X/一次解决一个问题/给指引而非脚本/暂不挂参考) + 需求是用出来的不是规划出来的 + 进化对照表
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "我想做个自动生成竞品周报的技能"
  steps: V1(20-30行,只求跑通:输入链接列表→输出要点摘要) → 用两周记录痛点 → 挑最深痛点进V2(如注入竞品分析框架:格局/动态/信号三阶段) → 交付不满意进V3(挂领域参考+输出HTML周报模板) — 每版走六步节奏
  expected: 三版演进路线图与各版验收口径
V3_task_utility:
  passed: true
  expected_benefit: 防"一步到位写100行"与"停在V2半成品"两个极端；版本策略可迁移任意任务(作者明示)；T9 战略层
decision: verified
promotion_hint: promoted（独立意图"我的技能该怎么迭代/从哪个版本做起"）
---
id: cap-13
slug: workflow-composition
title: 多技能工作流编排
type: procedure
importance: high
sources: [f36, f37, f41, f42, f43, f44, p87, p88, p89, p90, p91, p98, p101, p102, p103, p105, p106, p104, c13, c14, c15, c16, ce35, ce37, ce38, ce43, ce44, ce45]
source_evidence:
  - location: 第5章全章（PDF p115-p145，写作工作流全链路案例）
V1_source_sufficiency:
  passed: true
  reason: 三组合方式(串联/并联/循环)与选型 + 单技能局限 + 导演口令(说清顺序/中间产物/暂停点) + 并联限制返回内容 + 技能间传数据三方式 + 循环触发者是人 + 渐进搭建(最小可用版起步) + 三坑教训 + 最佳实践七条 + 全程约束型技能(加载即全程生效) + 互调命名(写死名字vs描述能力) + 人工检查点
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 把已有的素材分析/大纲/写作/润色四个技能组成写作流水线
  steps: 先画链路(素材→大纲→人工确认→写作→润色) → 从最小可用版起步(先串两个) → 导演口令发指令(明确顺序/中间产物落盘/暂停点在人工确认) → 循环环节(润色不满意回到写作)由人触发 → 逐步扩展
  expected: 一条可运行的工作流口令脚本 + 检查点设置
V3_task_utility:
  passed: true
  expected_benefit: 单技能解决不了复杂业务；编排口径统一防"人肉调度器/一口气搭完整版"两类失败；T7 核心
decision: verified
promotion_hint: promoted（独立意图"怎么把技能串起来/搭工作流"）
---
id: cap-14
slug: subagent-delegation
title: 子智能体派活法
type: procedure
importance: high
sources: [f38, f39, f40, p92, p93, p94, p95, p96, p97, p99, ce39, ce40, ce41]
source_evidence:
  - location: 第5章 5.3-5.4（PDF p126-p136）
V1_source_sufficiency:
  passed: true
  reason: 子智能体三特性(独立上下文/单次任务/结果汇报) + 派活四要素(目标/输入/输出要求/约束) + 传信息两路径(提示词传决策/文件传数据) + 并联返回限制 + 技能vs子智能体选择 + vs智能体团队 + 两大限制与使用底线 + 交接隔离
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 三篇长文各写摘要再汇总对比（ce39 情境）
  steps: 判载体(需并行独立上下文→子智能体) → 每个派活单四要素(目标:摘要/输入:文件路径非全文/输出:≤300字要点+落盘/约束:不引原文大段) → 并联限制返回 → 主智能体读文件汇总
  expected: 三份派活单 + 主上下文不被塞爆的汇总结果
V3_task_utility:
  passed: true
  expected_benefit: 解决长文塞爆上下文/并行任务；防"塞大段素材/缺四要素"两大派工失误；T7 分工层
decision: verified
promotion_hint: promoted（独立意图"怎么派子智能体干活"——若预算紧可并入 cap-13，触发词可分）
---
id: cap-15
slug: analysis-skill-pattern
title: 数据分析技能方法包（三阶段分析法与交付）
type: procedure
importance: medium
sources: [f54, f57, p143, p144, p145, p146, p151, p153, p154, p155, c25, c26, ce61, ce64, ce65, ce67, ce71]
source_evidence:
  - location: 第7章 7.2-7.4（PDF p178-p195）；抽验原文: 三阶段分析法与V2取舍逐字属实
V1_source_sufficiency:
  passed: true
  reason: 三阶段分析法(先理解结构→再统计概况→最后挖发现,源自专业实践已验证) + 分析哲学六条 + 结构化输出模板(摘要/全貌/发现/异常/建议) + 简单平均vs加权ROI口径 + 设计简报模板 + 图表选型五规则 + 数据读取边界指引(多工作表/编码/表头异常→给指引非脚本) + 领域知识文件时机
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 一份多工作表销售明细 CSV（c25 数据同型）
  steps: 阶段一理解结构(工作表/字段/编码先探查) → 阶段二统计概况(总量/分布/时间跨度) → 阶段三挖发现(异常/关联/优先级) → 按摘要-全貌-发现-异常-建议结构输出
  expected: 一份有优先级结论的结构化分析
V3_task_utility:
  passed: true
  expected_benefit: 领域方法完整可迁移(作者明示载体可换)；防"算术流水账+复读机"式浅分析；T9 载体示范
decision: verified
promotion_hint: router（领域方法，经路由入口；"分析报告"意图触发词与通用分析技能易混，负例防误触）
---
id: cap-16
slug: direction-not-params
title: 给方向不给参数（需求表达法）
type: framework
importance: medium
sources: [f55, f56, p140, p147, p149, p150, p152, p156, ce63, ce68, ce69, ce70]
source_evidence:
  - location: 第6章 6.3/第7章 7.2-7.3（PDF p150-p190 交叉）
V1_source_sufficiency:
  passed: true
  reason: 给方向不给参数(样板而非死模板) + 提需求说"要什么"实现方式留给智能体 + 正面描述与禁止清单组合使用 + 参考文档引入时机判定 + 脚本/模型/领域知识三分补充 + 用脚本终判标准复现
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 用户给分析技能提需求"用 matplotlib 画柱状图，标题14号字…"（ce63 反例输入）
  steps: 识别参数化过度 → 改写为目标句式(我要一张能突出Top渠道对比的图) + 正面描述(优先什么) + 禁止清单(不要3D/不要彩虹色,短) → 实现细节交智能体
  expected: 一份改写后的需求描述
V3_task_utility:
  passed: true
  expected_benefit: 防智能体退化成模板填充器；需求表达质量直接决定技能质量；服务 cap-08/12
decision: verified
promotion_hint: router（"怎么给智能体提需求"与设计/迭代卡联动，经路由入口）
```

## B. 归并与去重审计

- f/p 重复对: p02→f01, p12→f03, p21→f07, p24→f10, p27→f12, p39→f15, p46/47→f17, p50→f18, p51→f19, p52→f20, p53/54→f21, p55→f22, p56→f23, p58→f24, p60→f25, p62/63→f26, p66→f28, p69→f29, p72→f30, p74→f32, p77/78→f33, p79→f34, p87→f36, p92→f38, p94→f39, p96/97→f40, p108→f45, p109→f46, p110→f47, p111→f48, p120→f49, p121→f50, p132→f51, p143→f54, p150→f55, p153→f57, p158→f58, p161→f59, p163→f60 — 全部保留 framework 条目为 canonical，principle 条目作为补充证据并入对应簇，无信息丢失
- 覆盖检查: 347 条候选全部映射到 16 簇 + reference + needs-review，无静默丢弃
