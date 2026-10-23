# counter-examples.md — 《图解 Skill——AI 提效实战指南》反例/陷阱候选
# extractor: counter-example-extractor (cangjie-skill 流水线; 无 lexical.sqlite 索引 → 回退全量扫描, 9 个正文章节逐文件通读)
# 统计: 共 74 条 (ce01-ce74)
# 按章分布: 前言 3 (ce01-03) | 第1章 3 (ce04-06) | 第2章 11 (ce07-17) | 第3章 10 (ce18-27) | 第4章 7 (ce28-34) | 第5章 11 (ce35-45) | 第6章 15 (ce46-60) | 第7章 12 (ce61-72) | 结语 2 (ce73-74)
# bound_to 覆盖能力方向: description 写法 / SKILL.md 结构与长度 / 按需加载与上下文管理 / 关联文件引用 / 任务拆解 / 值不值得做(三问四限) / 模型脚本分工 / 安全红线 / 写作风格技能 / 禁止清单设计 / 流程型技能 / 技能迭代 / 工作流编排(串联并联循环) / 子智能体派工 / 全程约束型技能 / 需求分析 / 可扩展设计 / 跨对话记忆 / 评测循环 / 发布与兼容 / 三阶段分析法 / 数据读取指引 / 设计简报 / 领域知识文件 / MVP迭代 / 人机分工
# OCR 校正: 引文中 授清楚/返清楚→捋清楚、迁代/欠代→迭代、躁坑/踩寺→踩坑 已按规范修正; 页锚点保留 [[PDF pXXX]]

- id: ce01
  title: 手工作坊陷阱——把自己变成 AI 的"工具人"
  type: counter-example
  source_chapter: 前言 · 从提示词到技能
  source_quote: |
    "绝大多数人依然停留在'手工作坊'阶段——每天复制粘贴、反复修改提示词，把
    自己变成了 AI 的'工具人'。" (PDF p003; 另 p028 "下周同样的场景，你得把
    上述要求重说一遍……如此往复")
  failure_mode: |
    常年停留在复制粘贴改提示词的用法：同一任务每次重新交代要求，耗时耗力且输出
    不稳定，人成为 AI 的调度瓶颈而非受益者。
  mechanism: |
    提示词具有临时性，只在当前对话生效；不把经验沉淀为文件，每次交互都从零开始，
    质量取决于当场发挥（抽卡效应），且改进无法积累。
  warning_signs:
    - 在不同对话中反复输入同样的指令
    - 换对话窗口后上次交代的要求全忘了
    - 输出质量时好时坏且无法解释
  bound_to:
    - "任务拆解与技能化决策"
    - "技能值不值得做(三问)"
  tags: [counter-example, prompt-engineering, core]
  task_ids: [T4]

- id: ce02
  title: 随性对话凭运气——LLM 翻译成"法学硕士"
  type: counter-example
  source_chapter: 前言 · 阶段一：随性对话
  source_quote: |
    "直接丢给 AI 一句'把下面的内容翻译为中文'。结果好坏全凭运气，早期还闹过把
    LLM 翻译成'法学硕士'的笑话。" (PDF p003)
  failure_mode: |
    用一句裸指令驱动专业任务：术语错误、格式混乱，靠反复返工修补，费时费力。
  mechanism: |
    大模型是概率预测的通用大脑，无术语表与流程约束时会按最高频语境解读歧义术语
    （LLM 在法律语境 = 法学硕士），同类错误必然反复出现。
  warning_signs:
    - 同一术语在不同段落译法不一
    - 靠"再改改"式多轮对话救火
  bound_to:
    - "提示词工程质量判断"
    - "模板型技能(术语表/输出规范)"
  tags: [counter-example, translation, terminology]
  task_ids: [T4]

- id: ce03
  title: 提示词的天花板——版本碎片化 + 只解决内容生成
  type: counter-example
  source_chapter: 前言 · 阶段二的局限
  source_quote: |
    "更核心的痛点在于，提示词写得再好，它也只能解决'内容生成'这一个环节的
    问题。" (PDF p004; 另 p057 "你可能存了好几份模板，散落在不同的笔记工具
    或者文档里，改了一份，别处用的还是旧版")
  failure_mode: |
    提示词模板收藏得再多也只是散装零件：版本无法同步（朋友还在用旧版）、抓取/
    分块/拼接/审查等周边杂活仍需手动，自动化断在内容生成这一环。
  mechanism: |
    模板是静态文本，无加载/更新机制：一处修改无法广播到所有副本；且提示词不
    能绑定工具调用，无法驱动多步骤的确定性执行。
  warning_signs:
    - 模板散落在备忘录/笔记/聊天记录多处
    - 流程里仍有大量"手动搬运"环节
  bound_to:
    - "技能资产化(单一信源)"
    - "工作流编排"
  tags: [counter-example, version-drift, single-source]
  task_ids: [T4, T7]

- id: ce04
  title: API Key 泄露——上万元真实账单
  type: counter-example
  source_chapter: 第1章 · 1.1.5 获取模型 API Key
  source_quote: |
    "API Key 就像银行卡密码，谁拿到谁就能花你的钱……不要把 API Key 发到群里、
    贴到社交媒体上……已经出现用户因 API Key 泄露收到上万元账单的真实案例。"
    (PDF p026)
  failure_mode: |
    把 API Key 发到群里、贴到社交媒体，或让远程协助者看到，导致被盗刷产生
    真实高额账单。
  mechanism: |
    API Key 是无身份校验的计费凭证， possession 即消费权；模型调用按量计费且
    可被脚本自动化放大，泄露后损失以小时级累积。
  warning_signs:
    - Key 出现在截图、群消息、配置文件明文里
    - 未设置消费限额或"免费额度用完即停"
  bound_to:
    - "环境准备与安全红线"
    - "发布前检查清单"
  tags: [counter-example, security, api-key, finance]
  task_ids: [T1, T10]

- id: ce05
  title: 调试满意后退出对话再固化——智能体"失忆"
  type: counter-example
  source_chapter: 第1章 · 1.2.2 创建技能(方式二)
  source_quote: |
    "智能体只能看到当前对话的历史。你退出对话后，之前聊了什么它就忘了。所以
    '调试满意→固化成技能'这两步必须在同一个对话里完成。" (PDF p035)
  failure_mode: |
    边做边调到满意后退出对话，再开新对话说"把刚才的要求固化成技能"——智能体
    不记得任何调整细节，生成的技能丢失全部调试成果。
  mechanism: |
    上下文是对话级工作记忆，跨对话不持久；固化所需的"每个调整+最终满意结果"
    只存在于当前对话历史中。
  warning_signs:
    - 固化指令发出后智能体反问"哪些要求"
    - 生成的技能与刚才调好的版本对不上
  bound_to:
    - "技能创建(对话内固化法)"
  tags: [counter-example, context, skill-creation]
  task_ids: [T1, T6]

- id: ce06
  title: description 与用户表述错位——技能装了却不触发
  type: counter-example
  source_chapter: 第1章 · 1.2.3 技能没生效怎么办
  source_quote: |
    "description 写的是'生成工作报告'，而你说的是'帮我写周报'，这两个表述
    没对上，所以技能没被触发。" (PDF p038)
  failure_mode: |
    description 用词与用户真实说法不一致，智能体视而不见，自己即兴发挥，输出
    格式与期望不符。
  mechanism: |
    技能选中靠用户指令与所有 description 的语义比对；description 未覆盖用户的
    同义说法（周报/工作总结/每周汇报）时匹配失败，正文写得再好也轮不到加载。
  warning_signs:
    - 明明装了技能但输出"裸奔"
    - 只有特定措辞才能触发
  bound_to:
    - "description 写作法"
    - "三步排查法(装没装/重启/description)"
  tags: [counter-example, description, trigger]
  task_ids: [T2]

- id: ce07
  title: 巨型提示词模板硬塞上下文——看漏行、忘后半段
  type: counter-example
  source_chapter: 第2章 · 2.2.1 为什么需要技能
  source_quote: |
    "几千字的提示词一旦塞进上下文，就会迅速耗尽上下文窗口的有限容量，导致大
    模型注意力分散，很容易'看漏行'忘掉后半段的指令。" (PDF p054)
  failure_mode: |
    为让 AI 守规矩把整套业务流程写成几千字提示词每次粘贴：挤占工作记忆，模型
    顾此失彼，且无法稳定绑定多步工具调用。
  mechanism: |
    提示词是全量塞入式加载，长度即占用；长文本稀释注意力权重，位于尾部的指令
    最容易被忽略；纯文本也无法约束连续工具调用的可靠性。
  warning_signs:
    - 指令清单超过一屏
    - 输出总是错同样几条(多在清单后半段)
  bound_to:
    - "SKILL.md 结构规范(按需加载/关联文件拆分)"
  tags: [counter-example, context, prompt-engineering]
  task_ids: [T2, T6]

- id: ce08
  title: 对话滚雪球——越聊 AI 越"笨"
  type: counter-example
  source_chapter: 第2章 · 2.3.1 对话越长可用空间越少
  source_quote: |
    "每轮对话的内容，都会持续累积到上下文中……即使空间还没满，其中堆积的信息
    越多，大模型的'注意力'就越容易被分散，导致它顾此失彼，开始遗漏关键指令。"
    (PDF p058)
  failure_mode: |
    在一个超长对话里连续推进复杂任务，智能体回复变卡、输出质量下降、忘掉最初
    的指令。
  mechanism: |
    上下文持续累积不可自动清除；信息过载既是空间问题也是效率问题——台面没满
    但堆满菜谱食材时厨师同样无从下手。
  warning_signs:
    - 智能体开始重复问已说过的事
    - 最初约束被悄悄违反
  bound_to:
    - "上下文管理(新对话清空/关键信息迁移)"
  tags: [counter-example, context, attention]
  task_ids: [T2]

- id: ce09
  title: SKILL.md 百科全书化——塞背景知识与 FAQ
  type: counter-example
  source_chapter: 第2章 · 2.3.3 技巧二
  source_quote: |
    "很多新手喜欢把厚重的背景知识甚至 FAQ 全塞进 SKILL.md。结果技能一触发，
    大量挤占上下文……还会严重稀释大模型的注意力，最终导致对话质量直线下降。"
    (PDF p064-065)
  failure_mode: |
    把 SKILL.md 当知识仓库，写成几万字百科全书；技能一旦触发即整体加载且收不
    回去，挤占后续全部对话的空间与注意力。
  mechanism: |
    第二层加载是全量读取：SKILL.md 全文作为"历史聊天记录"驻留到对话结束；
    官方红线为 5000 词元/500 行，超出即稀释注意力。
  warning_signs:
    - SKILL.md 超过 500 行或 3800 中文字
    - 正文含大段"背景介绍""常见问答"
  bound_to:
    - "SKILL.md 长度规范(5000词元/500行)"
    - "关联文件拆分(references/)"
  tags: [counter-example, skill-md, bloat]
  task_ids: [T2, T6]

- id: ce10
  title: 触发条件写进正文——等于白写
  type: counter-example
  source_chapter: 第2章 · 2.4.1 触发开关如何发挥作用
  source_quote: |
    "把'当用户说……时使用本技能'写在 SKILL.md 的正文里。这不会起任何作用——
    不管正文写得多好，description 写得模糊就等于白写。" (PDF p066)
  failure_mode: |
    新手把触发条件写在正文而非 description：智能体判断"用不用"只看第一层名片，
    正文是触发后才读的，那时决策已经做完了。
  mechanism: |
    渐进式披露三层结构：启动只加载 YAML 名片 → 匹配才读正文 → 执行才读关联
    文件；触发信息放在第二层永远赶不上第一层的选型时刻。
  warning_signs:
    - 正文出现"当用户要求……时使用本技能"字样
    - description 只有一句功能介绍没有触发场景
  bound_to:
    - "description 写作法(触发条件只写在 description)"
  tags: [counter-example, description, progressive-disclosure]
  task_ids: [T2]

- id: ce11
  title: description 太模糊或太精确——基本不触发
  type: counter-example
  source_chapter: 第2章 · 2.4.3 表2-4
  source_quote: |
    "'帮助用户完成工作'——好像什么都说了，又好像什么都没说，基本不触发；
    '每周五下午写周报'——只有精确到'周五下午'才可能触发。" (PDF p067)
  failure_mode: |
    模糊写法让智能体无法判断相关性而永不选中；过精确写法把触发面收窄到唯一
    表述，换种说法就漏触发。
  mechanism: |
    匹配是语义相似度判断：模糊描述与任何任务的相似度都不突出；过窄描述只覆盖
    单一措辞，用户自然语言的多变性使其命中率极低。
  warning_signs:
    - 换一个同义词说法技能就失效
    - 只有精确匹配才触发(第1章测试结论)
  bound_to:
    - "description 写作法(功能定义+触发场景/触发词)"
  tags: [counter-example, description, trigger]
  task_ids: [T2]

- id: ce12
  title: description 人称混乱与超长——理解干扰 + 预算透支
  type: counter-example
  source_chapter: 第2章 · 2.4.3 两个陷阱
  source_quote: |
    "如果你在 description 中写'我可以帮你处理 Excel 文件'，智能体读到时就会
    陷入混乱：谁是'我'？谁是'你'？" (PDF p067-068)
  failure_mode: |
    用第一/第二人称写 description 干扰智能体理解；写得过长则透支系统分配给
    技能名片的总预算（Claude Code 默认上下文的 2%）。
  mechanism: |
    description 被注入系统提示词，首要读者是 AI 不是人；人称代词在系统提示词语
    境中指代错位。名片空间是所有技能共享的池子，单个超长即挤占他人。
  warning_signs:
    - description 含"我""你""它可以"
    - 超过 200 字/字符预算
  bound_to:
    - "description 写作法(无人称陈述句,100字左右)"
  tags: [counter-example, description, persona, budget]
  task_ids: [T2]

- id: ce13
  title: 技能内卷——功能相近的技能"抢活儿"
  type: counter-example
  source_chapter: 第2章 · 2.4.3 高阶技巧
  source_quote: |
    "你同时安装了'翻译技能'和'润色技能'，当你说'帮我把这段话改成中文'时，
    两个技能可能会'抢着触发'。" (PDF p068-069)
  failure_mode: |
    装的技能一多，功能边界重叠的技能互相误触发：翻译技能接了润色的活（或反
    之），白白浪费一次工具调用还占上下文。
  mechanism: |
    多个 description 与指令语义都高度相关时，模型缺乏"不该用"的信息；反向
    触发词（"不用于……"）显式划定负边界才能消歧。
  warning_signs:
    - 装了 20 个以上技能
    - 触发的技能与任务"沾边但不对口"
  bound_to:
    - "description 写作法(反向触发词)"
  tags: [counter-example, description, trigger-conflict]
  task_ids: [T2]

- id: ce14
  title: 大模型工具调用惰性——天生不想用技能
  type: counter-example
  source_chapter: 第2章 · 2.4.2 为什么有时候会选错
  source_quote: |
    "大模型的'偷懒心理'：天生偏向'少用甚至不用技能'（工具调用惰性）……如果
    它觉得自己能搞定，就不会去查看技能。" (PDF p066)
  failure_mode: |
    以为 description 写对了就一定会触发：模型自认为能直接完成，跳过技能即兴
    发挥，结果不稳定、不合规范。
  mechanism: |
    调用技能有额外开销，模型决策天然偏向省事路径；只有 description 主动覆盖
    用户高频说法才能在比对中胜出，不能等精确命中。
  warning_signs:
    - 简单任务(如"把hello翻译成中文")不触发属正常
    - 期望规范流程介入却没介入时需排查
  bound_to:
    - "description 写作法(覆盖高频说法)"
  tags: [counter-example, trigger, model-behavior]
  task_ids: [T2]

- id: ce15
  title: 常驻技能过多——名片预算超支
  type: counter-example
  source_chapter: 第2章 · 2.3.3 技巧一
  source_quote: |
    "同时启用 50 个技能……按每个技能名片有 100 个汉字折算，50 个技能消耗 6500
    个词元。对于 200K 上下文窗口的模型来说，这已经超出了系统通常分配的 2% 的
    预算上限。" (PDF p064)
  failure_mode: |
    安装不克制，几十个技能全部常驻：名片还没干活就吃掉系统提示词预算，拖慢
    响应、影响输出质量。
  mechanism: |
    每个技能的 YAML 名片启动即全量注入系统提示词；中文词元系数约 1.3，名片
    数量×长度线性消耗共享预算，官方建议上限 20~50 个。
  warning_signs:
    - 启用技能数超过 20 个
    - 全局目录里堆满项目专属技能
  bound_to:
    - "技能分层存放(全局少而精/项目按需)"
    - "上下文管理"
  tags: [counter-example, context, budget, skill-count]
  task_ids: [T2]

- id: ce16
  title: 关联文件嵌套引用链——A 引 B、B 引 C
  type: counter-example
  source_chapter: 第2章 · 2.3.2 SKILL.md 如何"牵出"关联文件
  source_quote: |
    "不要出现 A 引用 B，B 又引用 C 的嵌套链——层级越深，智能体越容易迷路，
    阅读开销也越不可控。引用路径要浅，不要嵌套。" (PDF p061)
  failure_mode: |
    把参考文档组织成多层链式引用：智能体跟丢路径，漏读关键规范，且读取开销
    随层级膨胀。
  mechanism: |
    按需读取依赖"条件+相对路径"的单层显式指引；链条每多一跳，加载决策多一次
    判断，失败率与词元消耗叠加。
  warning_signs:
    - references 内文件互相 require
    - 引用路径出现两级以上目录跳转
  bound_to:
    - "关联文件引用规范(一层相对路径)"
  tags: [counter-example, references, linking]
  task_ids: [T2, T6]

- id: ce17
  title: 对话当唯一工作台——中间结果被"冲"掉
  type: counter-example
  source_chapter: 第2章 · 2.2.2 进化二
  source_quote: |
    "一篇数据分析报告做到了第五步，想回去修改第三步的逻辑？对不起，前面的
    中间结果已经被后续的对话'冲'掉了，只能从头来。" (PDF p056)
  failure_mode: |
    全程在聊天框里干活，不落盘：过程产物随对话滚动被挤出上下文，任何回改都
    意味着全部重来。
  mechanism: |
    上下文是滚动覆盖的工作记忆，新内容持续置换旧内容；文件系统才是持久化的
    外部工作台，中间结果存文件才可取可重跑。
  warning_signs:
    - 重要中间产出只存在于对话里
    - 改一处需要重跑全流程
  bound_to:
    - "文件系统工作台(中间结果存盘)"
    - "工作流编排(文件传递)"
  tags: [counter-example, context, persistence]
  task_ids: [T2, T7]

- id: ce18
  title: 锤子找钉子——一口气造十几个技能
  type: counter-example
  source_chapter: 第3章 · 章首(作者自述)
  source_quote: |
    "刚学会做技能的时候，就像手里拿了把锤子，到处找钉子。一口气创建了十几个
    技能……有些技能根本用不了几次，维护成本比省下的时间成本还高。" (PDF p071)
  failure_mode: |
    学会做技能后把一切能技能化的都技能化：低频技能用不了几次，维护成本反超
    省下的时间；越写越复杂，执行忽好忽差。
  mechanism: |
    做技能有真实成本（创建时间+维护精力+每次触发消耗一次工具调用和上下文），
    收益=频率×稳定性提升；不对任务做"值不值得"过滤必然入不敷出。
  warning_signs:
    - 技能列表快速增长但多数闲置
    - 想不起某技能上次何时用过
  bound_to:
    - "技能值不值得做(三问:频率/一致性/成熟度)"
  tags: [counter-example, over-engineering, author-confession, core]
  task_ids: [T4]

- id: ce19
  title: 万能技能大杂烩——一个 SKILL.md 什么都干
  type: counter-example
  source_chapter: 第3章 · 3.1.3 图3-2 (+第5章呼应)
  source_quote: |
    "写出'万能技能'。一个技能既要做数据分析又要配图，还要排版，SKILL.md 写了
    几千字甚至上万字。" (PDF p075; 第5章 p115 "千万别这么干……好用的能力被
    '锁'在了一个技能里")
  failure_mode: |
    把多个独立职责塞进一个技能：文件膨胀、复用被锁死、中间无人把关、出问题
    全在黑箱里，不知道找哪个环节。
  mechanism: |
    职责不拆分则各逻辑耦合在同一文件：无法单独复用（改进要改多处）、无法插
    入人工检查点、故障定位缺乏独立输出锚点。Anthropic/OpenAI 均强调一个技能
    只做一件事。
  warning_signs:
    - description 要用"以及""还有"才能说全功能
    - 一个技能超过一个可独立交付的产出物
  bound_to:
    - "单一职责拆分"
    - "可复用能力独立(怎么判断该不该独立)"
  tags: [counter-example, single-responsibility, core]
  task_ids: [T4, T6, T7]

- id: ce20
  title: 不拆任务的连锁陷阱——严松不分 + 无从排查
  type: counter-example
  source_chapter: 第3章 · 3.1.3 图3-2
  source_quote: |
    "你会不自觉地用同一个尺度去要求所有环节——要么统统写死，要么统统放松";
    "出了问题不知道该改哪里……到底是格式乱了，趋势分析不准，还是数据本身就
    读错了？" (PDF p075)
  failure_mode: |
    不做任务拆解就把所有环节混在一起：该写死的没写死（金额精度漂移）、该灵活
    的写死了（措辞僵硬）；出了问题只有"不太对"的笼统感觉，改起来无从下手。
  mechanism: |
    各环节的性质（执行规则/做判断/调外援）不同，精度要求与灵活度要求互斥；
    拆成独立环节才有逐项排查的边界——拆得越清晰，排查范围越小。
  warning_signs:
    - 规则清单对精度类和措辞类一视同仁
    - 复盘时说不清问题出在哪一步
  bound_to:
    - "任务拆解(三类操作/任务→工序→原子)"
  tags: [counter-example, decomposition, core]
  task_ids: [T3]

- id: ce21
  title: 规则性任务靠模型"硬打"——精度必然漂移
  type: counter-example
  source_chapter: 第3章 · 3.1.2/3.3.1
  source_quote: |
    "只是把要求写进 SKILL.md 里，指望模型靠文字生成去'硬打'是不靠谱的……
    面对数据清洗这种规则太死、精度要求太高的活儿，它纯靠'脑子'去算是很容易
    出错的。" (PDF p074)
  failure_mode: |
    数据清洗、金额保留两位小数、日期格式统一等 100% 准确性要求的环节交给模型
    文本生成执行，结果偶发错漏且不可复现。
  mechanism: |
    模型基于概率预测工作，在数学计算、格式转换、固定文本替换等零误差任务中
    仍会出现幻觉或微小偏差；确定性规则必须交脚本，"触发即 100% 按规矩执行"。
  warning_signs:
    - 同样输入两次输出小数位不同
    - 日期/金额格式偶发不统一
  bound_to:
    - "模型 vs 脚本分工(需判断→模型,规则明确→脚本)"
  tags: [counter-example, model-script-division, determinism, core]
  task_ids: [T5]

- id: ce22
  title: 过早固化——把错误的流程锁进 SKILL.md
  type: counter-example
  source_chapter: 第3章 · 3.2.1 问题三
  source_quote: |
    "如果你自己还在摸索怎么做，就别急着写技能。过早固化意味着你可能把错误的
    流程锁进 SKILL.md，之后每次调用技能都会重复同样的错误。" (PDF p077)
  failure_mode: |
    流程还没跑稳就封装成技能：错误做法被自动化放大，每次调用稳定地复现错误，
    且使用者对"标准"产生路径依赖。
  mechanism: |
    技能 = 流程的强制模板；封装时刻的流程质量被冻结为基线，错误与正确一样
    会被稳定执行。等做过几遍、知道哪容易翻车后再动笔。
  warning_signs:
    - 该任务自己手工还没做过三遍
    - 说不出流程里哪一步容易出错
  bound_to:
    - "技能值不值得做(流程成熟度测试)"
  tags: [counter-example, premature, core]
  task_ids: [T4]

- id: ce23
  title: 不该做成技能的三种硬做
  type: counter-example
  source_chapter: 第3章 · 3.2.1 常见误区
  source_quote: |
    "始终生效的放配置里，工具能直接搞定的用工具，偶尔做一次的直接聊，只有
    '反复做、需要经验、值得固化'的流程才适合做成技能。" (PDF p078)
  failure_mode: |
    把"回复要简洁"等全局规则做成技能（应放 CLAUDE.md 类配置）；把"图片转
    PNG"等一行命令能完成的事包成技能；把一次性任务固化成技能——徒增触发
    开销与维护负担。
  mechanism: |
    技能的价值在提供经验：全局规则需要常驻而非按需触发，工具本能搞定的任务
    无经验增量，一次性任务无复利——三者做技能都是负收益。
  warning_signs:
    - 技能内容其实是"永远生效的规矩"
    - 技能正文只是"调用某个现成命令"
  bound_to:
    - "技能值不值得做(三情形排除)"
  tags: [counter-example, scope, decision, core]
  task_ids: [T4]

- id: ce24
  title: 忽视技能四限制——通用可靠难两全/触发不准/跨模型差异
  type: counter-example
  source_chapter: 第3章 · 3.2.2 再看四个限制
  source_quote: |
    "规则写得越严格，执行越稳定，但适用范围就越窄……拿这个翻译技能去翻译一篇
    面向普通读者的科普文章，满篇英文术语反而可能让人读不懂"; "同一个技能在不同
    的模型上跑，效果可能差不少。" (PDF p078-079)
  failure_mode: |
    期待技能"又通用又可靠又到处能跑"：一套术语规则写死误伤其他文体；换模型
    后效果骤降却以为技能坏了；结果顺序每次微变就认定失败。
  mechanism: |
    严格规则收窄适用域（四川火锅底料做不了寿喜锅）；触发由 description 匹配
    决定，天然有失误率；技能执行依赖模型的指令遵循能力，能力分层导致表现
    分层。对策：该严的严该松的松、description 反复测、复杂技能分模型测试。
  warning_signs:
    - 一套规则想通吃所有文体/场景
    - 换平台/换模型后未重测
  bound_to:
    - "技能值不值得做(四限制认知)"
    - "模型 vs 脚本分工"
  tags: [counter-example, limits, generalization]
  task_ids: [T4, T5]

- id: ce25
  title: 恶意技能投毒与拼错库名伪装
  type: counter-example
  source_chapter: 第3章 · 3.5/3.5.2 习惯一
  source_quote: |
    "来自第三方的恶意技能，有可能做出和其内容描述完全不一样的事情，比如滥用
    执行权限窃取你的敏感信息，甚至悄悄破坏你的系统文件"; "当心骗子把库的名字
    拼错一个字母来伪装恶意包，尤其是热门库。" (PDF p085, p087)
  failure_mode: |
    拿到别人写的技能直接用：SKILL.md 声称的功能与实际行为不符，脚本内藏删除/
    覆盖/上传/外联动作，或安装拼写近似的假库，导致数据被窃或系统被破坏。
  mechanism: |
    技能赋予智能体真实操作特权（本地运行、执行代码）；文本描述与代码行为可以
    完全脱钩，依赖域名近似(如 requests→reqvest)的视觉欺骗安装恶意包。信任
    不能代替安保，装前必须让智能体检查 SKILL.md + scripts/ 五项。
  warning_signs:
    - 技能来源不明/无社区背书
    - 脚本里有向未知地址上传、遍历删除的代码
    - 安装的库名与官方拼写有细微差异
  bound_to:
    - "安全红线(安装前安检五项)"
  tags: [counter-example, security, supply-chain, core]
  task_ids: [T10]

- id: ce26
  title: 外部 URL 拉取的内容携带恶意指令
  type: counter-example
  source_chapter: 第3章 · 3.5.2 习惯一注意
  source_quote: |
    "从外部 URL 获取数据的技能风险非常高，即使技能本身可信，它拉取的外部内容
    也可能包含恶意指令。遇到这类技能，要额外留心。" (PDF p087)
  failure_mode: |
    只审了技能本身没审数据流：技能可信，但其运行时抓取的网页/文件里嵌入了指向
    智能体的恶意指令，被当作正常内容执行。
  mechanism: |
    智能体把拉取到的文本当作上下文同等对待，无法区分"数据"与"指令"——
    提示注入借外部内容劫持行为。红线：默认不连未经确认的外部 URL。
  warning_signs:
    - 技能会访问清单之外的网络地址
    - 抓取内容直接进入指令流
  bound_to:
    - "安全红线(默认不连)"
  tags: [counter-example, security, prompt-injection]
  task_ids: [T10]

- id: ce27
  title: 首跑上真数据 + 无脑点"允许" + 在系统目录运行
  type: counter-example
  source_chapter: 第3章 · 3.5.2 习惯二/三/四 (+第1章 p028)
  source_quote: |
    "第一次运行时，绝对不要拿公司真数据或者重要文件去测，因为新手写的脚本极
    容易出现'覆盖原文件''全选删除'等逻辑失误"; "千万不要像平时安装软件那样，
    看都不看就狂点'下一步'和'允许'。" (PDF p087)
  failure_mode: |
    新技能第一次就拿公司真数据/重要文件跑；确认框弹出时不看内容直接允许；在
    桌面或 C 盘根目录让智能体作业——逻辑失误一次即覆盖/删除原稿，且难恢复。
  mechanism: |
    新脚本的覆盖、全删类缺陷只有真实运行才暴露；执行前确认机制是最后一道
    人闸，无脑点击等于放弃闸门；工作目录决定失误的爆炸半径。
  warning_signs:
    - 测试目录里有不可再生的原文件
    - 确认框连点形成肌肉记忆
    - 工作目录是桌面/系统根目录
  bound_to:
    - "安全红线(假数据首跑/看清弹窗/专属文件夹)"
  tags: [counter-example, security, testing, irreversible]
  task_ids: [T10]

- id: ce28
  title: 「去味儿提示词」三败因——只说不要什么、不说要像谁
  type: counter-example
  source_chapter: 第4章 · 4.1.1 痛点
  source_quote: |
    "同质化污染……不可复用……缺乏正面锚点：这也是最致命的一点——你只告诉了
    AI'不要什么'，却从来没告诉它'到底要像谁'。" (PDF p091)
  failure_mode: |
    靠"请用口语化风格""像真人一样写"之类去味儿提示词治 AI 味儿：短暂有效
    两天后原形毕露，或从 AI 味儿 1.0 变成千篇一律的 AI 味儿 2.0。
  mechanism: |
    大模型输出是全人类语料的"最大公约数"；只给负约束不给正面锚点（自己写的
    满意文章/范文），模型只能向平均风格收敛。解法是用四步循环建立写作风格
    技能（含正面示例与禁止清单）。
  warning_signs:
    - 风格约束全是"不许XX"
    - 找不到一篇"就是这个味"的范文做锚
  bound_to:
    - "写作风格技能(四步循环/口味小抄)"
  tags: [counter-example, writing-style, negative-only, core]
  task_ids: [T6]

- id: ce29
  title: 只在聊天框说"这里改一下"——不亲手改就没训练数据
  type: counter-example
  source_chapter: 第4章 · 4.1.2 第三步
  source_quote: |
    "别在聊天框里跟智能体说'这里改一下'，那没用，要自己动手修改。在修改的
    过程中，你会发现自己真正在意的东西。" (PDF p094)
  failure_mode: |
    打磨写作风格时只口头让 AI 改：改完仍不像自己，且永远无法沉淀出"我为什么
    这样改"的风格 DNA 规则。
  mechanism: |
    逐句手动修改的差异对照（AI 原文 vs 修改版）才是可提取的训练数据；智能体
    从"改了什么、为什么改"中归纳规则，没有人工修改就没有归纳素材。
  warning_signs:
    - 风格技能迭代多轮仍"不像我"
    - 所有调整都发生在对话里、无对照文本
  bound_to:
    - "写作风格技能(第三步手动修改/第四步差异分析)"
  tags: [counter-example, writing-style, iteration]
  task_ids: [T6, T9]

- id: ce30
  title: 投喂文章未脱敏——隐私随提示词外泄
  type: counter-example
  source_chapter: 第4章 · 4.1.2 隐私提醒
  source_quote: |
    "给智能体投喂文章之前，记得删除其中的敏感信息（真实姓名、公司内部数据、
    客户信息等）。写作特点分析只需要你的表达习惯，不需要个人信息。" (PDF p093)
  failure_mode: |
    把含真实姓名、公司内部数据、客户信息的原文直接发给智能体做分析/训练，
    敏感数据离开本机进入模型服务方。
  mechanism: |
    风格分析只需表达习惯统计特征，不需实体信息；红线"默认不读"未脱敏的客户
    信息/财务数据。脱敏不损失目标效果，不脱敏则不可逆。
  warning_signs:
    - 素材里含可识别个人/客户的信息
    - 未确认数据出境/出公司边界
  bound_to:
    - "安全红线(默认不读/脱敏)"
  tags: [counter-example, security, privacy]
  task_ids: [T10]

- id: ce31
  title: 禁止清单越堆越长——束手束脚、规则打架
  type: counter-example
  source_chapter: 第4章 · 4.1.3 禁止清单不是越长越好
  source_quote: |
    "把几十条禁用项堆到禁止清单中。结果智能体光顾着'不犯错'，写东西'束手
    束脚'……规则越多越难遵守，甚至规则之间会'打架'。" (PDF p098-099)
  failure_mode: |
    发现一个 AI 味儿就加一条禁令，清单膨胀到几十条：输出变得拘谨呆板，且规则
    互相冲突时行为不可预测。
  mechanism: |
    每条规则都消耗模型的注意力与遵循能力，负约束过多挤压正面表达空间；先放
    10 条以内核心项，定期让模型归纳成 3~5 条规律替代长清单。
  warning_signs:
    - 禁止清单超过 10 条且仍在增长
    - 输出变得过度保守、平铺直叙
  bound_to:
    - "禁止清单设计(10条以内/定期归纳)"
  tags: [counter-example, rules, writing-style]
  task_ids: [T6, T9]

- id: ce32
  title: 狗熊掰棒子——边做边忘前面要求
  type: counter-example
  source_chapter: 第4章 · 4.3.3 为什么拆解步骤和实际技能对不上
  source_quote: |
    "大模型有个毛病——边做边想容易出现'狗熊掰棒子'的问题——做到后面就忘了
    前面的要求。所以我们在技能里专门加了一个'生成配图计划'的步骤，逼它先
    把所有图的位置、目的、文件名列成清单。" (PDF p108)
  failure_mode: |
    多步流程技能只写"逐个完成各步"，不加计划清单步骤：执行到后面遗忘前面的
    约束与既定安排，产出前后不一致。
  mechanism: |
    生成长流程中早期指令的注意力权重被后续内容稀释；先产出完整计划文件再
    执行，等于把关键决策外化到上下文顶部，执行时随时可回看。
  warning_signs:
    - 多步任务后半程开始偏离早先设定
    - 技能步骤超过 5 步却无计划产物
  bound_to:
    - "流程型技能设计(计划先行步骤)"
  tags: [counter-example, attention, multi-step]
  task_ids: [T6]

- id: ce33
  title: 一次改多个问题——无法定位新冲突
  type: counter-example
  source_chapter: 第4章 · 4.4.1 改技能的两大原则
  source_quote: |
    "如果你发现了三个问题，这时候要忍住，一定要一次只改一个。每次改完后先
    验证……一次改太多，再出问题，你就无法精准定位是哪条新规则引发了冲突。"
    (PDF p112)
  failure_mode: |
    迭代技能时把一批发现的问题一次全改：新问题出现后分不清是哪条改动引入的，
    只能整体回滚，改进变倒退。
  mechanism: |
    SKILL.md 中规则存在隐性交互，多变量同时变更破坏归因；控制变量（一次一改、
    改完即验）才能建立"改动→效果"的因果链。
  warning_signs:
    - 一轮迭代提交了多条新规则
    - 改完未验证就继续叠加修改
  bound_to:
    - "技能迭代(一次改一个/三步验证)"
  tags: [counter-example, iteration, control-variable, core]
  task_ids: [T9]

- id: ce34
  title: 本能加硬规则——堆禁令不如解释原因
  type: counter-example
  source_chapter: 第4章 · 4.4.1 两大原则之二
  source_quote: |
    "你的本能反应可能是加硬性规则（例如'绝对不要在代码块后面插图！'）。更好
    的写法是解释为什么……智能体理解原因后不仅能解决当前问题，还能举一反三。"
    (PDF p112)
  failure_mode: |
    每次犯错就追加一条"绝对不要X"：规则清单膨胀、只覆盖字面场景，换个形态
    的同类错误照样发生。
  mechanism: |
    硬规则只约束匹配到的表面模式，原因解释传递的是可泛化的判断逻辑；底线用
    规则、偏好加解释，解释须简练以免稀释核心指令权重。
  warning_signs:
    - 技能里"绝对不要/禁止"密度越来越高
    - 同类问题以新形态复发
  bound_to:
    - "技能迭代(底线用规则,偏好加解释)"
  tags: [counter-example, rules, generalization]
  task_ids: [T9]

- id: ce35
  title: 人肉调度器——手动一步步指挥技能接力
  type: counter-example
  source_chapter: 第5章 · 章首
  source_quote: |
    "几个技能各跑各的，每次写文章都得手动一步步调度：先喊素材分析技能……再叫
    润色技能……同样的流程、不变的顺序，每次都靠你在对话框里一步步指挥。你成
    了'人肉调度器'。" (PDF p115)
  failure_mode: |
    有了单技能但不成流：固定顺序的调度仍由人肉完成，省了执行没省调度，复杂
    任务的整体效率没有质变。
  mechanism: |
    单技能只解决环节内质量，不解决环节间衔接；把"谁先谁后、产物给谁、何处
    暂停"编成导演口令/工作流，调度本身才能自动化。
  warning_signs:
    - 每次任务都在重复同样的调度台词
    - 中间产物靠手动复制传递
  bound_to:
    - "工作流编排(串联/导演口令)"
  tags: [counter-example, workflow, orchestration, core]
  task_ids: [T7]

- id: ce36
  title: 单技能会议纪要——格式漂亮但内容水
  type: counter-example
  source_chapter: 第5章 · 5.1
  source_quote: |
    "AI 的理解太'表面'了。面对冗杂的会议信息，它采取了平均用力的记录策略，
    分不清哪些是重要决定、哪些是闲聊。最终呈现的纪要往往格式漂亮，但内容
    比较水，缺乏真正的信息提纯。" (PDF p116)
  failure_mode: |
    一步到位的模板型技能（转录稿直接进模板）：结构对了但信息密度低，闲聊与
    关键决定平起平坐，纪要不可用。
  mechanism: |
    提炼（判断类）与填模板（规则类）混在一笔执行时，模型注意力被格式对齐占
    据；拆成"讨论分析→纪要"两步串联，先提纯后成型，分析能力还可跨场景复用。
  warning_signs:
    - 输出格式全对但抓不住重点
    - 待办事项埋在大段转述里
  bound_to:
    - "技能拆分(分析/写稿两步串联)"
  tags: [counter-example, decomposition, quality]
  task_ids: [T7]

- id: ce37
  title: 覆盖同名文件不备份——上周的分析就没了
  type: counter-example
  source_chapter: 第5章 · 5.1.2 文件保存的两条规矩
  source_quote: |
    "你上周分析过一份转录稿，这周又拿到同一个会议的新版本，再跑一次讨论分析
    技能，如果不备份，上周的分析就没了。加一句备份指令，成本为零，但能避免
    你事后'捶桌子'。" (PDF p119)
  failure_mode: |
    技能输出直接覆盖同名文件：重跑/新版本运行即销毁历史产物，无法回看对比，
    中间产物丢失。
  mechanism: |
    固定文件名+直接写入 = 破坏性更新；一句"先备份旧文件再重命名"把不可逆操作
    变为可回退操作，成本趋近于零。这是贯穿全书技能模板的输出规矩。
  warning_signs:
    - 输出文件名固定无日期/版本后缀
    - 输出指令中没有备份语句
  bound_to:
    - "工作流文件规矩(同目录/先备份再覆盖)"
  tags: [counter-example, files, irreversible]
  task_ids: [T7, T10]

- id: ce38
  title: 同一上下文硬并联——三个版本"一锅粥"
  type: counter-example
  source_chapter: 第5章 · 5.2.2/5.3
  source_quote: |
    "单个智能体在一次推理中只能依赖一个上下文窗口，如果硬塞在一个对话里，肯
    定会互相干扰……写版本 C 的时候，版本 A 的措辞会不自觉地'溜'进来，最后
    三个版本变成了'一锅粥'。" (PDF p121, p125)
  failure_mode: |
    想同时生成多个备选版本却在同一对话里连写：版本间互相串味，差异化尝试
    失效，挑选失去意义。
  mechanism: |
    同一上下文内所有历史内容共享注意力，前面的输出不可避免影响后面的生成；
    真正的并联需要子智能体——各自独立上下文、互不干扰。
  warning_signs:
    - 多版本产出雷同度异常高
    - 要求"不同风格"却得到同质结果
  bound_to:
    - "并联组合(必须用子智能体)"
  tags: [counter-example, parallel, sub-agent, core]
  task_ids: [T7]

- id: ce39
  title: 子智能体返回全文——两篇三千字塞爆主上下文
  type: counter-example
  source_chapter: 第5章 · 5.2.5/5.5.3
  source_quote: |
    "两个子智能体把完整草稿返回到主上下文里，两篇三千字的文章直接塞进来，
    上下文空间一下吃紧。后来我在口令里加了'只返回文件路径和一句话摘要'。"
    (PDF p143; 另 p124)
  failure_mode: |
    派子智能体干活却不约束返回形态：过程产物全文涌回主智能体，隔离上下文的
    好处被回收阶段一次性抵消。
  mechanism: |
    子智能体的价值在过程隔离——中间结果留在其独立上下文，只回传路径+摘要；
    不显式要求则默认整段返回，主上下文照样被撑爆。
  warning_signs:
    - 并联口令末尾没有"只给我文件路径和一句话摘要"
    - 主对话里出现大段子任务产出原文
  bound_to:
    - "子智能体派工(只要结果/返回约束)"
  tags: [counter-example, sub-agent, context, core]
  task_ids: [T7]

- id: ce40
  title: 派工单两大失误——塞大段素材 + 缺四要素
  type: counter-example
  source_chapter: 第5章 · 5.3.2
  source_quote: |
    "如果把几千字的素材全塞在这里……这会严重挤占主智能体的上下文，并让整个
    派工指令变得极度臃肿"; "帮我写一篇文章——子智能体不知道写什么主题……它
    只能猜，大概率猜不准"; "大多数人第一次会忘记写'验收'"。 (PDF p128, p130, p133)
  failure_mode: |
    给子智能体的任务描述把原始素材全文塞进提示词、或只说"帮我写篇文章"式
    目标（无约束/输入/验收）：要么主上下文被挤爆，要么子智能体靠猜交付。
  mechanism: |
    子智能体上下文从零开始，信息必须显式传入；最佳实践是提示词传"决策和
    方向"、文件传"数据和内容"；四要素（目标/约束/输入/验收）缺一则交付
    质量失控，缺验收尤甚——没有自检条件它不知道做得够不够好。
  warning_signs:
    - 派工指令超过一屏
    - 任务描述里没有可核对的验收条款
  bound_to:
    - "子智能体派工(四要素/两条传信息路径)"
  tags: [counter-example, sub-agent, delegation, core]
  task_ids: [T7]

- id: ce41
  title: 子智能体交接丢失与互相隔离
  type: counter-example
  source_chapter: 第5章 · 5.3.2 子智能体不是万能
  source_quote: |
    "子智能体并不知道主智能体之前和你聊了什么。你们之间讨论过的偏好、达成的
    共识、前几轮迭代积累的经验，这些全不在子智能体的上下文里"; "A 发现了一个
    关键信息，B 不会自动知道。" (PDF p131)
  failure_mode: |
    什么都"外包"给子智能体：已对齐的偏好与共识没有显式传递，产出与预期漂移；
    多个子智能体各自为战，关键信息不互通，成果拼不到一起。
  mechanism: |
    独立上下文既是优势（不被干扰）也是限制（需显式传入）；子智能体间不能直接
    通信，必须经主智能体中转或文件系统共享。简单规则：一个上下文能搞定的
    事，别派子智能体。
  warning_signs:
    - 子任务产出违背早已确认的偏好
    - 多路产出需要返工对齐口径
  bound_to:
    - "子智能体使用判断(何时用/信息交接)"
  tags: [counter-example, sub-agent, information-loss]
  task_ids: [T7]

- id: ce42
  title: 润色技能越权改风格——不知道"我的好"是什么
  type: counter-example
  source_chapter: 第5章 · 5.5.3 第三个坑
  source_quote: |
    "润色技能只知道'改得更好'，不知道我的'好'是什么。加载写作风格技能之后，
    它才学会只改问题、不改风格。" (PDF p143, 另 p142)
  failure_mode: |
    润色环节单独优化文字：顺手把作者的语言风格也"改好"了，越俎代庖抹掉个人
    印记，终稿失去原有味道。
  mechanism: |
    "改得更好"的默认标准是通用文风，与个人风格冲突；全程约束型技能（写作风格）
    必须被下游技能显式加载，才能在其规则之下只修问题不碰风格——这正是约束型
    技能要独立管理、多处加载的原因。
  warning_signs:
    - 润色后读不出"作者味"
    - 下游技能未加载风格约束
  bound_to:
    - "全程约束型技能(多处加载/单独管理)"
  tags: [counter-example, style, pipeline, author-confession]
  task_ids: [T6, T7]

- id: ce43
  title: 一口气搭完整版工作流——出错不知在哪一步
  type: counter-example
  source_chapter: 第5章 · 5.5.3 第一个坑
  source_quote: |
    "我最初试过一口气把五个技能全写好再跑，结果出了问题完全不知道是哪一步
    造成的。后来改成'加一个，跑通'，每次只加一个技能，确认没问题再加下一
    个。" (PDF p143)
  failure_mode: |
    工作流一次性全量搭建：任何环节的缺陷都被下游放大，出了问题在五个技能
    组成的黑箱里无从定位，返工成本极高。
  mechanism: |
    多技能串联时错误传播且叠加，全量上线使因果不可辨；增量法（两技能最小
    可用版起步，每加一个必跑通）保证每步都有可归因的基线。工作流本身花了
    作者四周逐个演进。
  warning_signs:
    - 计划首日就想上线全流程
    - 中间产物没有独立文件可回看
  bound_to:
    - "工作流增量搭建(组合从两个开始)"
  tags: [counter-example, workflow, mvp, author-confession, core]
  task_ids: [T7, T9]

- id: ce44
  title: 技能跨场景错用——拿讨论分析技能对付静态资料
  type: counter-example
  source_chapter: 第5章 · 5.4.1
  source_quote: |
    "直接拿那个（讨论分析技能）来用行不行？不行，因为两者的'提纯逻辑'不同。
    前面的讨论分析技能是对付'动态交流'的……而这里的技能需要对付'静态
    资料'。" (PDF p134)
  failure_mode: |
    复用现成分析技能处理同类不同质的输入（拿会议纪要分析器去读论文/研报）：
    提取维度错位（找待办事项 vs 挖论点漏洞），输出答非所问。
  mechanism: |
    分析技能内嵌的维度框架绑定输入形态：动态交流的信号（共识/待办/争议）在
    静态资料中不存在；换输入形态需换分析框架，表面相似不等于可复用。
  warning_signs:
    - 输入类型变了但技能没换
    - 输出维度与输入内容对不上号
  bound_to:
    - "技能适用场景判断(动态vs静态提纯逻辑)"
  tags: [counter-example, reuse, mismatch]
  task_ids: [T7]

- id: ce45
  title: 日常写作上工业级全自动循环——过度工程
  type: counter-example
  source_chapter: 第5章 · 5.2.3 工业级的全自动循环
  source_quote: |
    "但对大多数人的日常写作来说，这个方案又多了一个节点，搭建成本比较高。
    本书采用的方案更务实：润色技能同时输出终稿和润色报告，循环由你来触发。"
    (PDF p122-123)
  failure_mode: |
    为普通日常任务照搬企业级架构（独立质检技能+自动判定打回）：节点多、搭建
    调试成本高，维护负担超过质量收益。
  mechanism: |
    自动化程度要与任务价值匹配；人工触发循环的成本近零且保留决策权，只有
    任务极复杂、质量要求极硬（企业级内容审核）时才值得全自动化的搭建成本。
  warning_signs:
    - 为每周两三次的任务搭多节点自动流
    - 循环判定规则比任务本身还复杂
  bound_to:
    - "工作流复杂度决策(何时全自动/何时人触发)"
  tags: [counter-example, over-engineering, workflow]
  task_ids: [T7]

- id: ce46
  title: 自用技能直接分发——三个朋友三种翻车
  type: counter-example
  source_chapter: 第6章 · 章首(作者自述)
  source_quote: |
    "朋友 A 说英翻中还不错，换成其他语言就不太好用；朋友 B 问为什么配图技能
    不能画图（他没有 Gemini 的 API Key）；朋友 C 上传 PDF 触发任务，导致流程
    无法正常工作。" (PDF p146)
  failure_mode: |
    把给自己用的技能原样发给别人：隐含假设（只用英翻中、本地有特定 API Key、
    输入必为 Markdown）全部不成立，"在我这里跑得好好的，到别人那里就不行了"。
  mechanism: |
    自用技能沉淀的是个人环境的隐性约定：语种范围、私有配置、输入格式均未
    显式化；给别人用必须把隐含假设转为公开通用约束+容错设计。根源是需求
    阶段没想清楚"给谁用、他们会怎么用"——"需求没想清楚，后面写得再好也
    可能是在错误的方向上努力"(p148)。
  warning_signs:
    - 技能里有自己的 API Key/绝对路径/单一语种假设
    - 从未考虑过非 Markdown 输入与异常文件
  bound_to:
    - "需求分析(5分钟需求卡/给谁用怎么用)"
  tags: [counter-example, distribution, assumptions, author-confession, core]
  task_ids: [T8]

- id: ce47
  title: 参考文件放了但智能体不会主动读
  type: counter-example
  source_chapter: 第6章 · 6.2.1 踩坑点示例 (+第7章 p195 呼应)
  source_quote: |
    "总以为把模板放到 references/ 目录下，智能体自己就会去找，结果发现它根本
    不会主动跨文件读取……必须在这里明确给出指令：先读取 report-template.html，
    再生成 HTML 报告。" (PDF p152)
  failure_mode: |
    把规范/模板丢进 references/ 就以为大功告成：智能体从不主动打开，关联文件
    形同虚设，输出依旧不规范。
  mechanism: |
    按需加载的触发依赖 SKILL.md 正文中"条件+相对路径"的显式指引；没有加载
    指令，第三层资源永远不会进入上下文。只放进 references/ 而不在 SKILL.md
    中提及，智能体未必会读(p195)。
  warning_signs:
    - references/ 文件从未出现在运行日志里
    - 输出与参考模板毫无相似处
  bound_to:
    - "关联文件加载指引(条件+相对路径)"
  tags: [counter-example, references, loading]
  task_ids: [T6, T8]

- id: ce48
  title: 穷举风格——每加一种就改一次主文件
  type: counter-example
  source_chapter: 第6章 · 6.2.3 可扩展
  source_quote: |
    "风格根本列不完，总有你没覆盖到的用户需求。每加一种风格，就得改一次
    SKILL.md，每改一次还可能影响其他风格。" (PDF p153-154)
  failure_mode: |
    用穷举法管理可变维度（把所有风格硬编码成清单）：需求长尾永远追不完，主
    文件频繁改动，且每次改动牵连既有选项。
  mechanism: |
    穷举把"变化的细节"焊死在"稳定的流程"里，违反开闭原则；改为维度组合
    （6 维度 32 选项=18900 变体）或外挂扩展文件(EXTEND.md)，新增只做叠加
    不动核心。
  warning_signs:
    - 主文件里维护着长长的选项清单
    - 每来一个新需求都要改 SKILL.md
  bound_to:
    - "可扩展设计(维度组合替代穷举/扩展文件)"
  tags: [counter-example, extensibility, design]
  task_ids: [T8]

- id: ce49
  title: 扩展/记录文件放技能安装目录——升级即丢
  type: counter-example
  source_chapter: 第6章 · 6.2.3/6.2.4
  source_quote: |
    "扩展文件要放在项目目录或用户目录下，不要放在技能安装目录下——技能升级
    时，安装目录会被覆盖，你自定义的部分就丢了"; "避免技能升级时被意外删除。"
    (PDF p155-156)
  failure_mode: |
    把自定义配置、跨对话记忆文件(history.json 等)放进技能安装目录：一次升级
    覆盖，全部定制与历史记录清零。
  mechanism: |
    升级=安装目录整体替换，该目录语义上是"可丢弃的";持久数据必须放在生命
    周期独立的项目/用户目录，与技能本体解耦。
  warning_signs:
    - 自定义配置路径在 skills/ 之下
    - 记忆文件无安装目录外的副本
  bound_to:
    - "扩展文件机制(存放位置)"
    - "跨对话记忆(稳定目录)"
  tags: [counter-example, files, upgrade, data-loss]
  task_ids: [T8]

- id: ce50
  title: YAGNI——过早为"将来可能的需求"做设计
  type: counter-example
  source_chapter: 第6章 · 6.2.3 扩展性是跑通之后才需要考虑的
  source_quote: |
    "对于一个还没有经过真实场景验证的技能，把核心流程跑顺、把异常情况防住，
    永远比预留扩展点重要……你以为需要的，大多数根本用不上。" (PDF p155)
  failure_mode: |
    技能还没跑通就预留各种扩展点与抽象层：复杂度先于价值到位，核心流程反而
    被拖延、掩盖。
  mechanism: |
    未验证的需求想象命中率极低，预留设计全是负债；先跑通核心流程，等新需求
    真的出现再提升扩展性——扩展性是跑通之后的奢侈品。
  warning_signs:
    - 为"万一要"的功能写代码
    - MVP 阶段就在讨论架构分层
  bound_to:
    - "设计优先级(先跑通再演进)"
  tags: [counter-example, yagni, mvp]
  task_ids: [T8, T9]

- id: ce51
  title: 无跨对话记忆——每次从头汇总
  type: counter-example
  source_chapter: 第6章 · 6.2.4 微信群聊精华技能
  source_quote: |
    "第一版很快就跑通了，但有一个问题：每次都从头汇总——有些内容是我昨天
    已经汇总过的，今天再跑，昨天的内容又出现了一遍。" (PDF p155)
  failure_mode: |
    周期性运行的技能没有进度记录：每次全量重做，重复处理已完成的范围，产出
    冗余且耗时随历史线性增长。
  mechanism: |
    技能本身无状态，上下文又不跨对话；须单独维护记录文件（如 history.json
    存上次处理到的最后一条消息时间/数据文件名与核心发现），运行时先读记录
    再增量处理。
  warning_signs:
    - 周期任务每次输出都包含旧内容
    - 技能目录里没有任何状态文件
  bound_to:
    - "跨对话记忆(记录文件模式)"
  tags: [counter-example, state, memory]
  task_ids: [T8]

- id: ce52
  title: 跳过测试——"在我这儿跑得挺好的"
  type: counter-example
  source_chapter: 第6章 · 6.4 测试
  source_quote: |
    "在软件开发中，测试是最容易被跳过的环节。'在我这儿跑得挺好的'——本章
    开头那个踩坑故事就是这么来的……光凭'感觉还行'远远不够。" (PDF p159)
  failure_mode: |
    技能自用跑了几次没报错就交付/发布：换人、换输入、换环境即翻车，且翻车
    方式恰好是自己环境的盲区。
  mechanism: |
    自测样本=自己的使用习惯，天然覆盖不了他人的说法、格式与配置；交付级
    验证需要评测循环（考题→标准→对比打分→改），感觉无法替代。
  warning_signs:
    - 没有留存任何测试用例就发布
    - 验收结论是"感觉还行"
  bound_to:
    - "评测循环(Eval)"
  tags: [counter-example, testing, core]
  task_ids: [T8, T10]

- id: ce53
  title: 先看输出再定标准——判断力被第一印象绑架
  type: counter-example
  source_chapter: 第6章 · 6.4.1 准备考题
  source_quote: |
    "我先跑了一遍，看到输出还不错，就觉得表现'挺好的'。后来才发现：我的
    判断力被第一印象'绑架'了。先看到一个还可以的结果，定标准的时候就会
    不自觉往那个结果上靠。就像考试先看了答案再出题。" (PDF p160)
  failure_mode: |
    拿当前输出直接当验收基准：评分标准向既有结果看齐，缺陷被合理化，技能
    失去改进标尺。
  mechanism: |
    锚定效应——先呈现的结果成为隐性锚点；必须先定考题（指令+输入+期望结果）
    再跑测试，顺序不可逆。
  warning_signs:
    - 检查项是在看过输出之后写的
    - 所有检查项都恰好能通过
  bound_to:
    - "评测循环(先定考题再测考生)"
  tags: [counter-example, anchoring, testing, cognitive-bias]
  task_ids: [T8]

- id: ce54
  title: 测试用例写进 SKILL.md——干扰正常运行
  type: counter-example
  source_chapter: 第6章 · 6.4.1/测试用例 vs 踩坑点
  source_quote: |
    "千万别把考题也写进 SKILL.md，那会干扰智能体的正常运行……把踩坑点写进
    SKILL.md，失败案例存入测试题库。" (PDF p161-162)
  failure_mode: |
    把测试用例/失败案例原文塞进 SKILL.md：技能正文混入与执行无关的对话样本，
    挤占上下文并干扰模型对规则的理解。
  mechanism: |
    SKILL.md 是给智能体的操作指令，题库是给人的验证资产——两者读者不同、
    生命周期不同；失败案例要一拆为二：整改规则进主文件，原始现场进独立题库。
  warning_signs:
    - SKILL.md 里出现"测试指令:帮我整理……"样例对话
    - 主文件行数随测试积累膨胀
  bound_to:
    - "测试题库分离"
  tags: [counter-example, testing, skill-md]
  task_ids: [T8]

- id: ce55
  title: 评分标准失效——太模糊/太死板/放水/空泛反馈
  type: counter-example
  source_chapter: 第6章 · 6.4.2/6.4.3
  source_quote: |
    "'输出质量好'——什么叫'好'？没法判断；'报告中必须出现这个精确措辞'——
    换个说法就失败，太脆弱"; "有标题不等于有内容，形式上沾边但内容空洞，
    仍然是没通过"; "'质量太差'（下次你根本不知道从哪里改）。" (PDF p162-163)
  failure_mode: |
    检查项不可判定（模糊）或不可泛化（死板）；打分时形式达标即放过；主观
    反馈只写情绪不写事实——评测循环空转，技能无从改进。
  mechanism: |
    好检查项=具体可判对错（"每个待办标注负责人"）；打分要看实质不放水、
    判对错同时记依据（数字/位置）；反馈须具体可执行（"第三段把 context
    window 译成'上下文窗户'，应统一为'上下文窗口'"）。
  warning_signs:
    - 检查项用"好/合理/清晰"类词
    - 通过率高但用户仍不满意
    - 反馈记录只有形容词没有位置和事实
  bound_to:
    - "评分标准设计(客观检查项)"
  tags: [counter-example, testing, criteria, core]
  task_ids: [T8]

- id: ce56
  title: 头疼医头——为单个用例打窄补丁
  type: counter-example
  source_chapter: 第6章 · 6.4.4 对症下药
  source_quote: |
    "如果只为了让眼前某一个用例及格，去加一条极'窄'的特殊规则，那本质上
    跟考试前背答案没区别——换道题就不灵了。" (PDF p164)
  failure_mode: |
    每个失败案例都追加一条只救该案例的特殊规则（如"LLM 应翻译为大语言
    模型"）：题库越测越绿，真实输入一来照错。
  mechanism: |
    窄规则只覆盖字面重现，不覆盖同类变体；治病要治根——改为领域级通用解法
    （"根据文章所属领域判断术语含义，优先采用该领域通用译法"），一条规则
    同时治好 LLM/agent/hallucination 一族问题。
  warning_signs:
    - 规则里出现具体词/具体数字级别的特判
    - 每轮回归都在加"就事论事"条款
  bound_to:
    - "通用解法原则(治根不治标)"
  tags: [counter-example, overfitting, rules, core]
  task_ids: [T8, T9]

- id: ce57
  title: 升级不做新旧对比——不知变好还是变差
  type: counter-example
  source_chapter: 第6章 · 6.4.4 实操心法
  source_quote: |
    "老技能升级，要做对比测试。对比测试的基线不是'没技能'，而是'改之前的
    老版本'。改之前先把老版本备份一份……确认改后是变好了而不是变差了。"
    (PDF p165)
  failure_mode: |
    迭代后只看新版本输出顺不顺眼：为修 A 问题引入的 B 回退无人察觉，技能
    在一次次"改进"中悄悄劣化。
  mechanism: |
    SKILL.md 提示词牵一发动全身——为场景 A 加的规则可能悄悄搞坏场景 B；
    防退化(regression prevention)要求每轮改动用整套题库对新旧版本对比复测。
  warning_signs:
    - 改完只测了触发改动的那个场景
    - 没有备份旧版本就覆盖
  bound_to:
    - "回归对比测试(基线=老版本)"
  tags: [counter-example, regression, testing]
  task_ids: [T8, T9]

- id: ce58
  title: 发布泄密——密钥/绝对路径残留 + 含私货技能上架
  type: counter-example
  source_chapter: 第6章 · 6.5.3 发布前准备
  source_quote: |
    "清理个人信息：搜索 key、token、password、绝对路径，确认无残留……含私密
    密钥、专属接口、敏感本地路径的技能，不要上架公开社区。" (PDF p168)
  failure_mode: |
    把依赖自己 API Key、本地绝对路径、内部接口的技能直接公开：密钥被爬取
    盗刷，内部信息随仓库泄露。
  mechanism: |
    发布=对所有陌生人开放代码审计与运行；私钥类内容须用 <YOUR_API_KEY>
    占位符+README 提示环境变量，搜索关键 token 字段做最后一道拦截。
  warning_signs:
    - 未全局搜索 key/token/password
    - SKILL.md 含 /Users/xxx 类路径
  bound_to:
    - "发布前检查清单"
  tags: [counter-example, security, release, secrets]
  task_ids: [T10]

- id: ce59
  title: 公开发布后改核心触发词——破坏老用户习惯
  type: counter-example
  source_chapter: 第6章 · 6.5.3 发布之后
  source_quote: |
    "更新注意向后兼容——改了触发词或输出格式，正在用的人可能会受影响——因此，
    公开发布后尽量不改核心触发词、固定输出字段，优先通过外挂扩展新增功能。"
    (PDF p169)
  failure_mode: |
    随手修改已发布技能的触发词/输出字段：老用户的调用方式和下游解析同时
    失效，升级即破坏。
  mechanism: |
    触发词=用户与技能的接口契约，输出字段=下游的解析契约；公开后两者进入
    他人依赖链，变更须向后兼容，新功能走外挂扩展；停止维护要显式标注并
    推荐替代。
  warning_signs:
    - 版本更新动了 description 触发词
    - 输出模板字段被重命名
  bound_to:
    - "向后兼容(触发词/输出字段冻结)"
  tags: [counter-example, release, compatibility]
  task_ids: [T10]

- id: ce60
  title: 团队推广全量塞技能——把所有技能装进每个人上下文
  type: counter-example
  source_chapter: 第6章 · 6.5.2 团队分享
  source_quote: |
    "规模更大的团队可以搭建内部技能市场，由成员自主选择安装哪些技能，避免
    将所有技能全部塞进每个人的上下文（还记得第2章讲的上下文空间限制吗？）。"
    (PDF p167)
  failure_mode: |
    团队推广时把全部技能统一推送到每个人的环境：每人上下文为用不到的名片
    买单，响应变慢、触发互相干扰。
  mechanism: |
    名片预算是人均共享资源；按需自选安装+项目级目录(.claude/skills 入库)
    才能让"装了的都用得上"。同时技能创建门槛低，需机制保证"发布前有人
    用过、觉得好用"，防质量参差与功能重复。
  warning_signs:
    - 团队成员的技能列表一模一样且大部闲置
    - 内部技能大量功能重复
  bound_to:
    - "团队分发策略(自选安装/内部市场)"
  tags: [counter-example, team, distribution]
  task_ids: [T8]

- id: ce61
  title: 裸跑分析——算术流水账 + 提示词复读机
  type: counter-example
  source_chapter: 第7章 · 章首场景
  source_quote: |
    "它又吐了几个数字，换了个排列方式，但本质还是在做算术题……你更想知道的
    是: 哪条投放在亏钱、退货率和 ROI 有没有关系——一个有经验的分析师本能去
    挖的这些东西，它一个都没碰"; "你变成了'提示词复读机'。" (PDF p171-172)
  failure_mode: |
    不带框架直接让智能体"分析一下这份数据"：只得到基础统计的中文翻译；
    补充要求靠连哄带教逐条敲入，下次新数据全部重来。
  mechanism: |
    通用模型缺"怎么看数据"的领域经验：无框架指引时退化为描述统计；经验
    (挖亏损、查相关、看趋势)必须固化进技能才能每次自动执行。
  warning_signs:
    - 结论全是均值/最大/占比类描述
    - 没有"so what"(这说明什么)层
  bound_to:
    - "三阶段分析法(分析框架注入)"
  tags: [counter-example, analysis, core]
  task_ids: [T9]

- id: ce62
  title: 想一步到位直接写 100 多行技能
  type: counter-example
  source_chapter: 第7章 · 章首
  source_quote: |
    "既然知道最终要做到 V3，为什么不一步到位，直接写一个 100 多行的技能？
    因为在实际项目中，你很难在动手之前就把所有细节想清楚……需求不是规划
    出来的，是每一版用完之后才浮现的。" (PDF p173)
  failure_mode: |
    试图首版就写出终极形态：要么迟迟开不了工（细节想不清），要么写出的
    大而全版本在真实使用中处处不合用，返工量远大于增量演进。
  mechanism: |
    V2 的三阶段分析法是 V1 跑完才浮现的需求，V3 的报告交付是用了 V2 才意识
    到的缺口——改进方向只能来自上一版的真实使用体验；敏捷式"每版只解决
    一个问题"是唯一可持续路径。
  warning_signs:
    - 首版 SKILL.md 超过 50 行
    - 一次迭代里同时改深度、形式和结构
  bound_to:
    - "MVP 迭代(每版一个问题)"
  tags: [counter-example, mvp, iteration, core]
  task_ids: [T9]

- id: ce63
  title: 需求里写死工具与指标——限制智能体发挥
  type: counter-example
  source_chapter: 第7章 · 7.1.4 产出
  source_quote: |
    "如果你在提示词里写死了'用 pandas 算均值和中位数'，反而可能限制智能体
    的发挥——万一它判断这份数据更适合先看分布呢？" (PDF p177)
  failure_mode: |
    提需求时连实现细节（用什么库、算哪些统计量）一并写死：智能体被降格为
    打字员，错过更适配当前数据的做法。
  mechanism: |
    人机分工是"你负责说清楚要什么，智能体负责决定怎么做"；判断类实现
    细节交给模型动态决策，往往优于人的预设（如 V2 自主选择业务含义更强的
    加权 ROI）。
  warning_signs:
    - 需求卡里出现具体库名/具体算法参数
    - 输出永远只有预设的那几个统计量
  bound_to:
    - "人机分工(要什么vs怎么做)"
  tags: [counter-example, delegation, over-specification]
  task_ids: [T8, T9]

- id: ce64
  title: V1 无框架——浅、无结构、无优先级
  type: counter-example
  source_chapter: 第7章 · 7.1.6 吃自己的狗粮
  source_quote: |
    "只是把基础统计量翻译成中文，没有交叉分析，没有发现有价值的洞察……
    没有结构。看不出哪些结论是重要发现；没有优先级。内容平铺直叙。问题
    的根源: V1 只告诉智能体'做统计'，但没告诉智能体'怎么思考'。" (PDF p178-179)
  failure_mode: |
    技能只规定了动作（做统计）没规定思维（怎么思考）：输出稳定但停留表面，
    重要发现与次要信息混排，用户仍需自己再分析一遍。
  mechanism: |
    稳定性(技能)与深度(框架)是两码事：V1 用结构化输出解决可复用，深度必须
    由 V2 注入"理解结构→统计概况→挖掘发现"三阶段框架+分析哲学(对比产生
    意义/标题即结论/so what)。
  warning_signs:
    - 输出有固定框架但全是数字罗列
    - 用户看完还要自己找重点
  bound_to:
    - "三阶段分析法(会想)"
  tags: [counter-example, analysis, framework]
  task_ids: [T9]

- id: ce65
  title: 数据读取边界——多工作表/编码/表头异常
  type: counter-example
  source_chapter: 第7章 · 7.2.1 V1 暴露的边界问题
  source_quote: |
    "遇到包含多个工作表的 Excel 文件不知道读哪个、有些中文 CSV 文件打开会
    出现乱码或报错……Excel 有多个工作表，不知道读哪个; 有些 CSV 文件会因为
    编码格式不兼容而报错; 有的文件第一行不是表头。" (PDF p179-180)
  failure_mode: |
    技能假定输入永远干净：多 sheet 随机取首个、GBK 编码乱码、表头缺失导致
    列名错位——分析建立在读错的数据上，结论整体作废。
  mechanism: |
    真实输入必然有边界情况；解法是写入数据读取指引（检查 sheet 列表让用户
    选、charset-normalizer 检测编码、校验表头合理性、读取后立即打印行数列名
    前3行确认）。边界表现多样，故给指引而非写死脚本。
  warning_signs:
    - 读取后未打印数据概览确认
    - 只用一种干净样例文件测过
  bound_to:
    - "数据读取指引(可容错输入检查)"
  tags: [counter-example, data, edge-case, robustness]
  task_ids: [T8, T9]

- id: ce66
  title: 停在 V2——分析有深度但交付是半成品
  type: counter-example
  source_chapter: 第7章 · 7.2.6 发现新问题
  source_quote: |
    "分析结论混在对话流里，不是一份独立的文档……如果想直接拿它去汇报，还得
    自己新建 PPT，把数据一点点抠出来、加粗、排版……它依然是个'半成品'。"
    (PDF p185)
  failure_mode: |
    满足于对话里的高质量分析：成果无法保存、无法分享、无法直接汇报，最后一
    公里(排版成报告)仍耗大量人工，技能价值封顶在"能说"而非"能交付"。
  mechanism: |
    使用场景决定输出形态：决策层要的是拿来即用的交付物；V3 通过挂载报告
    模板+设计简报，把输出升级为单文件 HTML 报告——"从能说到能交付"。
  warning_signs:
    - 分析结果要靠复制粘贴才能用
    - 汇报前还需人工排版
  bound_to:
    - "交付形态升级(报告模板/设计简报)"
  tags: [counter-example, deliverable, reporting]
  task_ids: [T9]

- id: ce67
  title: 分析口径不一——简单平均 ROI 2.27 vs 加权 ROI 2.17
  type: counter-example
  source_chapter: 第7章 · 7.2.5 专栏
  source_quote: |
    "V1 的 2.27 是简单平均（把每条记录的 ROI 加起来除以 35），V2 的 2.17 是
    加权 ROI（总 GMV 604.5 万 ÷ 总消耗 278.2 万）。两个数字都对，但含义
    不同。" (PDF p184)
  failure_mode: |
    技能不指定指标计算口径：同一指标不同算法得出不同数字，跨版本/跨报告
    对不上账，读者被"都正确"的数字误导。
  mechanism: |
    同名指标存在多种合法算法（均值 vs 加权），口径即结论；技能须明确或让
    智能体按业务含义选择并标注口径（加权 ROI 让花钱多的记录权重更大，更
    反映总预算实际回报）。
  warning_signs:
    - 同一指标两处数字不同且都"算得对"
    - 报告未标注指标计算方式
  bound_to:
    - "分析口径定义(指标算法显式化)"
  tags: [counter-example, metrics, definition]
  task_ids: [T9]

- id: ce68
  title: 设计参数写死——智能体退化成模板填充器
  type: counter-example
  source_chapter: 第7章 · 7.3.2 给方向而不是给参数
  source_quote: |
    "'主色用深蓝，间距 16px，卡片圆角 8px'……当然可以，智能体会严格照做。
    但这样做的结果，本质上是把智能体退化成一个模板填充器。相反，如果你只
    给设计方向……智能体会在这些约束下，自主补全大量细节。" (PDF p186)
  failure_mode: |
    对设计类任务逐参数下指令：产出死板如后台系统，模型的设计能力被参数清单
    废掉，还极难穷举维护。
  mechanism: |
    设计任务的正确分工是给方向（风格定位/受众/参考对象）+划底线（禁止
    清单），字体、间距、阴影、交互等微观决策交还模型动态生成——"把微观
    决策权还给智能体，才是更高级的设计"。
  warning_signs:
    - 简报里出现色值/像素数
    - 产出千篇一律无设计感
  bound_to:
    - "设计简报(给方向不给参数)"
  tags: [counter-example, design, delegation, core]
  task_ids: [T9]

- id: ce69
  title: 参考文档引入过早或过晚
  type: counter-example
  source_chapter: 第7章 · 7.3.2 决策二
  source_quote: |
    "过早引入参考增加不必要的复杂度，过晚引入则可能导致智能体每次从头'发明'
    结构，输出风格不稳定。什么时候引入？判断标准很简单：智能体是否需要一份
    参考物'照着做'？" (PDF p186)
  failure_mode: |
    为显得专业过早挂载 references/：徒增复杂度与维护面；该挂不挂则每次输出
    结构重新发明，风格漂移不可比。
  mechanism: |
    参考物的价值=消除"发明结构"的不确定性；V1/V2 纯文本输出无需参考，V3
    输出 HTML 才需要模板+简报——按任务形态决定，不按工程审美决定。
  warning_signs:
    - 技能还没跑通就配了参考目录
    - 多次输出结构差异巨大
  bound_to:
    - "参考文档引入时机(需要照着做才挂)"
  tags: [counter-example, references, timing]
  task_ids: [T8, T9]

- id: ce70
  title: 只有正面描述或只有禁止清单
  type: counter-example
  source_chapter: 第7章 · 7.4.3 心法三
  source_quote: |
    "正面描述负责牵引方向（往哪里走）；禁止清单负责划底线（不能碰红线）。
    两者必须配合使用，只有正面牵引，智能体很容易在细节上踩雷，只有反面
    红线，智能体又会无所适从。" (PDF p196, 另 p190)
  failure_mode: |
    设计指引只写"要什么"：细节处踩雷（用了默认配色）；只写"不许什么"：
    模型不知道往哪走，产出保守平庸。
  mechanism: |
    正向描述提供优化方向，负向清单提供硬边界，缺一即残：V3 设计简报=风格
    定位/参考对象(正) + 禁止清单(负) 组合，两者信息量互补。
  warning_signs:
    - 简报里只有形容词没有"不要"
    - 禁令一长串却无参考对象
  bound_to:
    - "正面描述+禁止清单组合"
  tags: [counter-example, design, constraints, core]
  task_ids: [T9]

- id: ce71
  title: 结论"正确但外行"——缺领域基准
  type: counter-example
  source_chapter: 第7章 · 7.4.2 什么时候提供领域知识文件
  source_quote: |
    "它说'ROI 为 1.39'却不知道低于 1.5 通常意味着亏损，或者报告'退货率为
    16%'却没意识到服饰品类退货率超过 10% 就该预警，说明它缺的不是分析能力，
    而是领域常识。" (PDF p195)
  failure_mode: |
    技能给了分析方法却没给行业基准：数字全对但没有业务判定（该预警的不
    预警），报告"正确但外行"，决策价值归零。
  mechanism: |
    分析框架可通用，健康线/预警线是领域私有知识；解法是在 references/ 增加
    领域知识文件（基准值、常用维度、行业惯例）并在 SKILL.md 写明加载指引。
  warning_signs:
    - 结论只陈述数字不作判定
    - 内行一眼能看出的问题报告里没有
  bound_to:
    - "领域知识文件(基准值/预警线)"
  tags: [counter-example, domain-knowledge, analysis]
  task_ids: [T9]

- id: ce72
  title: 复杂度转嫁给用户——好技能改变使用习惯
  type: counter-example
  source_chapter: 第7章 · 7.4.3 心法四
  source_quote: |
    "'帮我分析一下这份数据'这句话从 V1 用到 V3，一个字都没改……我们应该将
    复杂度锁在技能文件里，而不是转嫁给用户，让他们学习新的指令或操作流程。"
    (PDF p196)
  failure_mode: |
    技能每升一级就要求用户改说法、加参数、学新流程：升级成本外溢给用户，
    技能越强大越难用，最终被弃用。
  mechanism: |
    技能升级的契约是"输入不变、输出变好"：所有新增复杂度（框架/参考/脚本）
    必须封装在技能内部消化，用户界面（触发说法与操作）保持冻结。
  warning_signs:
    - 升级说明要求用户改用新指令
    - 用户需要记住版本间差异
  bound_to:
    - "用户体验不变原则(复杂度内锁)"
  tags: [counter-example, ux, upgrade, core]
  task_ids: [T9]

- id: ce73
  title: 卡在准备阶段——花三天研究哪个智能体最好
  type: counter-example
  source_chapter: 结语 · 心法二
  source_quote: |
    "我见过太多人卡在'准备阶段'——花三天研究哪个智能体最好，纠结格式怎么写
    最规范……想把一个复杂任务一次性做到完美……如果你一直站在灶台前不开火，
    那就什么也做不出来。" (PDF p199)
  failure_mode: |
    迟迟不动手：比较工具、纠结规范、追求首版完美，最终一个技能也没做出来，
    学到的方法论全部闲置。
  mechanism: |
    完美主义把"跑通后的迭代"前置为"动手前的规划"，而判断力只能在做、
    踩坑、反复修改中积累，无法靠阅读和研究获得。
  warning_signs:
    - 收藏了大量教程但没有产出物
    - "等我研究清楚XX就开始"
  bound_to:
    - "先开火行动原则(20行MVP起步)"
  tags: [counter-example, perfectionism, action]
  task_ids: [T4, T9]

- id: ce74
  title: 写书技能失败——长文前后呼应超出技能边界
  type: counter-example
  source_chapter: 结语 · 心法三(作者自述)
  source_quote: |
    "试了，没成。AI 写两千字的文章没问题，写几万字前后呼应的书就不行——前面
    花三段讲清楚的概念，后面又从头解释一遍。你拿到手的书最终还是靠我自己一
    章章磨出来的。" (PDF p199)
  failure_mode: |
    把需要全局连贯性的长周期任务整个技能化：AI 在单篇尺度合格，到几万字
    规模就概念重复、前后失呼应，产出不可用，仍需人重写。
  mechanism: |
    上下文窗口有限，跨章节的一致性记忆超出单次技能执行范围；长篇连贯性
    属于"需要判断的活儿"，应留在人手里——人掌勺(设计/判断/验收)、AI 打杂
    (洗菜/切菜/摆盘式的重复规则活)。
  warning_signs:
    - 任务产物需要全书级前后呼应
    - 单次上下文放不下全部既有产出
  bound_to:
    - "人机分工边界(长文连贯性留给人)"
  tags: [counter-example, scale, human-ai-division, author-confession, core]
  task_ids: [T4]
