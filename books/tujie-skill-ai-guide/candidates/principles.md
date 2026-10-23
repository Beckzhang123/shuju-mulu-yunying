# 原则/清单/规则/公式/指标口径/工作模板候选 — 《图解 Skill——AI 提效实战指南》
# 提取器: principle-extractor | 扫描范围: 00_前言~08_结语 全部正文 (逐章全量扫描)
# 统计注释: 见文件末尾"统计汇总"区 (随提取进度更新)
# OCR 噪声说明: 授清楚/返清楚→捋清楚、看站]道→看门道、迁代/欠代→迭代、抑清楚→捋清楚, source_quote 已按语境校正并标注 PDF 页码

## 第 0 部分 · 前言 (p003-p010)

```yaml
- id: p01
  title: 技能的本质与形式定义
  type: rule
  source_chapter: 前言
  source_quote: |
    "本质上，它就是把你的个人经验浓缩为一份可执行、可复用的操作手册；形式上，它就是一个普通的文件夹，
    放了一份核心说明书 (SKILL.md，核心描述文件)，再配上一些可选的脚本、参考文档等。" (PDF p006)
  summary: |
    判定一个东西是不是技能的双重口径: 本质口径=个人经验的可执行可复用操作手册; 形式口径=文件夹+必选
    SKILL.md+可选脚本/参考文档。两者同时满足才是完整的技能。制作技能不需要编程基础, 熟悉业务、
    清楚任务从头到尾的步骤即具备基础。
  tags: [skill, definition, structure]
  task_ids: [T1, T6]

- id: p02
  title: 从提示词到技能的三阶段进化路径
  type: principle
  source_chapter: 前言
  source_quote: |
    "这三个阶段是一条自然的进化路径: 从随性对话到提示词工程，再到做成技能，每一步都在解决上一步的痛点。" (PDF p005)
  summary: |
    AI 使用进化的三阶段模型: ①随性对话(结果好坏全凭运气)→②提示词工程(质量提升但手工活儿多、版本
    无法同步)→③做成技能(自动化、可复用、可升级)。每阶段解决的痛点: 提示词解决"内容生成"单一环节,
    技能解决整套流程自动化与版本同步。判断自己所处阶段可据此决定升级方向。
  tags: [evolution, prompt, skill, principle]
  task_ids: [T1, T2]

- id: p03
  title: 做成技能的对象是步骤流程经验而非事情本身
  type: rule
  source_chapter: 前言 (脚注)
  source_quote: |
    "我们做成技能的是做事的步骤、流程和经验，而非事情本身。为了表达简洁，后文经常会说成'将某事、
    某任务做成技能'，大家心领神会即可。" (PDF p004 脚注)
  summary: |
    技能封装对象的精确口径: 封装的是"怎么做"(步骤/流程/经验), 不是"做什么"(事情/任务本身)。这是
    区分技能与普通任务交付物的边界规则, 混淆二者会导致把一次性产物当成技能。
  tags: [skill, scope, definition]
  task_ids: [T3, T6]

- id: p04
  title: 提示词的版本同步痛点规则
  type: principle
  source_chapter: 前言
  source_quote: |
    "我一直在迭代优化，但很多朋友还在用早期的版本，我们之间的版本没法同步更新。更核心的痛点在于，
    提示词写得再好，它也只能解决'内容生成'这一个环节的问题。" (PDF p004)
  summary: |
    提示词作为经验载体的两条结构性缺陷: ①版本无法随迭代同步给使用者; ②只覆盖内容生成环节, 无法
    覆盖抓取/分块/拼接/审查等周边手工环节。技能通过"升级即全员可用"和"全流程封装"分别解决。
  tags: [prompt, limitation, skill]
  task_ids: [T2]

- id: p05
  title: 平台无关原则
  type: principle
  source_chapter: 前言
  source_quote: |
    "本书教的是底层能力，跟具体平台或产品无关。" / "你在本书中写好的一套技能……可以无损迁移到任何
    支持 Agent Skills 开放标准的智能体中，真正做到'一次编写，到处运行'。" (PDF p009-p010)
  summary: |
    技能方法的可迁移性原则: description 写法、正文组织、脚本使用、工作流编排均基于 Agent Skills
    开放标准 (2025-12 于 agentskills.io 发布), 跨平台通用。写技能时不应绑定单一平台特性; 实操界面
    与安装命令以官方文档为准 (时效性内容不下沉到方法层)。
  tags: [platform, portability, standard]
  task_ids: [T1, T2]
```

## 第 1 部分 · 第1章 先用用 (p018-p043)

```yaml
- id: p06
  title: 智能体选择规则——选能顺利跑起来的
  type: rule
  source_chapter: 第1章 1.1
  source_quote: |
    "支持智能体的智能体产品很多，你不用纠结选哪个'最好'，选你能顺利跑起来的就对了: 云端智能体操作
    简单、上手快，本地智能体需要多几步配置，上手门槛稍高。" (PDF p018)
  summary: |
    平台选型决策规则: 不选"最好的", 选"能跑起来的"。云端智能体 (扣子) = 零安装浏览器即用; 本地智能体
    (Claude Code/OpenClaw) = 配置门槛高但能力更强 (能访问本地文件、执行脚本)。前置条件: 智能体需连接
    大模型才能工作 (扣子自带豆包模型; Claude Code 需订阅或 API Key; OpenClaw 需自配 API Key)。
  tags: [platform, selection, rule]
  task_ids: [T1]

- id: p07
  title: API Key 保密规则
  type: rule
  source_chapter: 第1章 1.1.5
  source_quote: |
    "API Key 就像银行卡密码，谁拿到谁就能花你的钱 (调用模型会产生费用)。不要把 API Key 发到群里、
    贴到社交媒体上……建议在模型平台上设置消费限额或开启'免费额度用完即停'的功能。" (PDF p026)
  summary: |
    API Key 安全红线: ①不外发 (群聊/社交媒体/远程协助过程可见); ②主动设置消费限额或"免费额度用完
    即停"。书中给出真实案例: 已有用户因 Key 泄露收到上万元账单。
  tags: [security, api-key, rule]
  task_ids: [T1]

- id: p08
  title: 智能体执行前确认机制的使用规则
  type: rule
  source_chapter: 第1章 1.2 (安全提醒)
  source_quote: |
    "主流工具都内置了执行前确认机制——每当要执行命令或修改文件时，会先询问你是否允许。新手请记住
    一条: 智能体弹出确认框时，先看清它要执行什么，再决定是否允许。" (PDF p028)
  summary: |
    本地智能体安全操作的基本规则: 确认框弹出时先读内容再决定, 不盲目允许。完整安全习惯与检查清单
    在第3章展开 (见安全红线清单条目)。
  tags: [security, confirmation, rule]
  task_ids: [T1]

- id: p09
  title: 创建技能的两种方式及适用场景
  type: principle
  source_chapter: 第1章 1.2.2
  source_quote: |
    "方式一适合你已经有明确标准的情况，即需求清晰，一句话直接创建技能；方式二适合你还在摸索的情况，
    先做出满意的结果，再让智能体把最佳实践固化成技能。" (PDF p035)
  summary: |
    技能创建路径选择规则: 需求清晰→方式一 (直接用大白话向 skill-creator 描述需求一步创建); 需求
    摸索中→方式二 (先对话调试到满意再固化)。两种方式产出的技能文件格式与效果完全一样。
  tags: [creation, workflow, principle]
  task_ids: [T1, T6]

- id: p10
  title: 对话调试固化技能必须在同一对话完成
  type: rule
  source_chapter: 第1章 1.2.2
  source_quote: |
    "智能体只能看到当前对话的历史。你退出对话后，之前聊了什么它就忘了。所以'调试满意→固化成技能'
    这两步必须在同一个对话里完成。" (PDF p035)
  summary: |
    固化技能的硬性约束: 智能体仅能访问当前对话历史, 调试过程与"固化成技能"指令必须发生在同一对话
    内, 否则调试中的调整细节无法被提炼进技能文件。让智能体基于完整调试过程自动提炼规则, 比自己
    从零描述需求更准确。
  tags: [creation, context, rule]
  task_ids: [T1, T6]

- id: p11
  title: 技能核心价值——只说一次、改一处处处生效
  type: principle
  source_chapter: 第1章 1.2.2
  source_quote: |
    "这就是技能的核心价值: 把你脑子里的要求变成文件里的规则，从'每次都说'变成'只说一次'，从'到处改'
    变成'改一处，处处生效'。" (PDF p036)
  summary: |
    技能价值的三维口径: ①下指令维度 (只说做什么, 规则技能替你记着); ②改需求维度 (直接改 SKILL.md,
    后续所有对话自动用新版, 无旧版本散落问题); ③换对话窗口维度 (一切归零 vs 规则自动加载)。
  tags: [skill, value, principle]
  task_ids: [T1, T2]

- id: p12
  title: 技能不生效三步排查法
  type: checklist
  source_chapter: 第1章 1.2.3
  source_quote: |
    "第一步: 确认技能已安装……第二步: 确认智能体已重启……第三步: 检查 description……对于大部分技能
    不生效的问题，用这三步就能解决。" (PDF p037-p038)
  summary: |
    技能不触发时的标准排查清单 (顺序执行): ①问智能体"你有哪些可用技能"确认已安装, 没有则回上一步
    重新创建; ②确认智能体已重启 (智能体在启动时扫描技能; Claude Code 输入 /exit 重启, 扣子刷新页面,
    Manus 开新对话); ③让智能体展示并分析 description, 找出表述不匹配处 (如"生成工作报告"对不上
    "帮我写周报"), 把"周报""工作总结""每周汇报"等常见说法补进去, 修改后重启再测。
  tags: [troubleshooting, checklist, description]
  task_ids: [T1, T2]

- id: p13
  title: 排查技能问题让智能体自己来做
  type: principle
  source_chapter: 第1章 1.2.3
  source_quote: |
    "在整个排查过程中，每一步都是让智能体来做的——它知道技能装在哪里，description 写的是什么，你
    说了什么话，比你自己翻文件高效得多。以后排查技能问题也是这个思路。" (PDF p038)
  summary: |
    技能运维的通用思路: 排查/检查类操作优先委托给智能体执行, 因为它掌握技能安装位置、description
    内容、对话历史三项信息优势, 效率高于人工翻文件。
  tags: [troubleshooting, delegation, principle]
  task_ids: [T1, T2]

- id: p14
  title: 最简技能结构与命名规则
  type: rule
  source_chapter: 第1章 1.3.1
  source_quote: |
    "weekly-report/ ←技能文件夹，名称用小写字母和连字符；SKILL.md ←核心描述文件 (.md 文件)，名称
    必须全大写……这是最简单的技能结构。" (PDF p040)
  summary: |
    技能命名的硬性规则: ①文件夹名称用小写字母和连字符 (kebab-case, 如 weekly-report); ②核心描述
    文件名必须全大写 SKILL.md。最简技能 = 一个文件夹 + 一个 SKILL.md; 脚本/参考文档/静态资源均为
    可选扩展。
  tags: [naming, structure, rule, skill]
  task_ids: [T1, T6]

- id: p15
  title: SKILL.md 三部分结构 (name/description/正文)
  type: template
  source_chapter: 第1章 1.3.2
  source_quote: |
    "name——技能的名称，也是文件夹的名称……description——技能的简介，一两句话说清楚'技能是干什么
    的，以及什么时候使用'……正文——第二个 --- 之后的内容，具体的操作步骤和规则。" (PDF p041)
  summary: |
    SKILL.md 的工作模板: ①name (技能 ID, 与文件夹同名); ②description (简介+触发时机, 一两句话);
    ③正文 (--- 之后, 含执行流程/输出要求/检查清单)。两个 --- 之间叫 YAML frontmatter (技能名片),
    必需字段仅 name 与 description。正文可含"检查清单"节, skill-creator 会自动判断易错环节并补上
    检查项。
  tags: [skill-md, structure, template, frontmatter]
  task_ids: [T1, T2, T6]

- id: p16
  title: 名片扫描与按需阅读机制
  type: rule
  source_chapter: 第1章 1.3.2
  source_quote: |
    "智能体启动时不会立刻阅读技能的完整内容，而是只扫描每个技能的名片，也就是名称和简介，用来判断
    当前任务该调用哪个技能……只有智能体判断要调用某个技能时，才会去读技能正文里的详细指令。" (PDF p041)
  summary: |
    技能加载的两级机制: 启动时只扫描 name+description (名片层), 判断调用后才读正文 (指令层)。推论:
    description 决定技能能否被发现, 正文决定执行质量——两者职责分离。这是第2章按需加载机制的初阶
    表述。
  tags: [loading, description, mechanism, rule]
  task_ids: [T2]

- id: p17
  title: 技能存放层级与优先级规则
  type: rule
  source_chapter: 第1章 1.3.3
  source_quote: |
    "OpenClaw 的技能分三层存放……名称冲突时，技能的优先级为: 工作区技能 > 全局技能 > 内置技能，
    也就是说，你自己写的技能放在工作区或全局目录下，就能覆盖同名的内置技能。" (PDF p024)
  summary: |
    技能存放的两层 (Claude Code 口径): 全局技能 ~/.claude/skills/ (跟电脑走, 个人百宝箱) 与项目技能
    <项目根目录>/.claude/skills/ (跟项目走, 可随代码库团队共享)。OpenClaw 三层优先级: 工作区 > 全局
    > 内置, 同名时高优先级覆盖低优先级。多数采纳开放标准的智能体用统一 .agents/skills/ 路径。路径
    无需记忆, 可随时问智能体"我的技能装在哪里"。
  tags: [storage, priority, rule, directory]
  task_ids: [T1]

- id: p18
  title: 技能文件格式跨平台一致规则
  type: rule
  source_chapter: 第1章 1.3.3
  source_quote: |
    "虽然路径不同，但技能文件本身的格式完全一样——都是一个文件夹里放着一个必选的 SKILL.md 和一些
    可选的脚本、参考文档等。你在 Claude Code 上写的技能，复制到 OpenCode 的目录下就能直接用。" (PDF p043)
  summary: |
    技能可移植性判定规则: 各智能体仅存放路径不同, 技能文件格式 (文件夹+必选 SKILL.md+可选脚本/
    参考文档) 完全一致, 目录间复制即可跨平台使用。
  tags: [portability, format, rule]
  task_ids: [T1]

- id: p19
  title: 新技能可能需重启生效
  type: rule
  source_chapter: 第1章 1.2.2
  source_quote: |
    "为保险起见，新创建的技能可能需要重新启动智能体才能生效……扣子、Manus 这类云端智能体一般不需要
    重新启动，打开新对话即可生效。" (PDF p037)
  summary: |
    技能生效时机规则: 本地智能体 (Claude Code 等) 在启动时扫描技能, 新建技能后需退出重启 (/exit 或
    Ctrl+c 两次) 才保险; 云端智能体 (扣子/Manus) 开新对话即可。例外: OpenClaw 默认开启文件监听,
    改 SKILL.md 不需重启, 下一轮对话自动用新版。
  tags: [restart, effectiveness, rule]
  task_ids: [T1]

- id: p20
  title: 安装报错交给智能体排查
  type: principle
  source_chapter: 第1章 1.1.6 / 1.2.4
  source_quote: |
    "在大部分情况下，你不需要自己查 Stack Overflow，告诉 AI'报错了，帮我看看'就行。实在不行，先用
    扣子跟着做，回头再搞定终端工具。总之，别卡在这一步。" (PDF p027)
  summary: |
    安装/报错处理策略: ①本机有可用智能体→直接把报错发给它排查; ②本机没有→复制报错给在线 AI 聊天
    工具; ③Claude Code 先试 claude doctor; ④仍不行→降级用扣子先跟上课, 回头再补终端环境。核心:
    不让人力硬啃报错信息, 不卡在环境步骤。
  tags: [troubleshooting, installation, principle]
  task_ids: [T1]
```

## 第 2 部分 · 第2章 看门道 (p044-p070)

```yaml
- id: p21
  title: 智能体极简公式与六大要素
  type: calculation
  source_chapter: 第2章 2.1
  source_quote: |
    "AI 聊天机器人 = 大模型 + 上下文 (有脑子和记忆，但只能纸上谈兵)；智能体 = 大模型 + 上下文 + 工具 +
    技能 (不仅有脑子和记忆，还配齐了工具和操作说明，能真正动手干活)。" (PDF p045)
  summary: |
    智能体构成公式。核心四要素 (大模型/上下文/工具/技能) 加一头一尾两个外围要素 (触发指令=提示词、
    接入标准=MCP) 合成六大要素。配套对照表 2-1: 提示词=指令(临时性, 无法跨对话生效)、大模型=大脑
    (思考推理下达指令)、上下文=信息集合、工具=可调用能力(内置+扩展)、技能=操作手册、MCP=统一对接
    标准。与翁荔权威定义 agent=LLM+memory+planning+tool use 工程落地层面基本对应。
  inputs: [产品形态]
  formula: "智能体 = 大模型 + 上下文 + 工具 + 技能 (+ 提示词触发 + MCP 接入)"
  output: [产品是否为智能体的判定]
  missing_conditions: 六要素为教学模型, 非严格学术定义 (作者已声明比喻不对应真实技术细节)
  tags: [formula, agent, six-elements]
  task_ids: [T2]

- id: p22
  title: 词元估算口径 (中文 1 汉字≈1.3 词元)
  type: calculation
  source_chapter: 第2章 2.3.1 (脚注)
  source_quote: |
    "在中文环境中，1 个汉字消耗 0.5~2 个词元，具体取决于模型使用的分词器。为了估算方便，在本书中，
    我们取 1.3 个词元。" (PDF p058 脚注)
  summary: |
    本书通用的词元换算口径: 1 汉字 = 0.5~2 词元 (因分词器而异), 估算统一取 1.3 词元/汉字。配套
    参照: 主流上下文窗口 200K~1M 词元; 1M 词元 ≈ 77 万汉字长篇小说。用于上下文预算类计算。
  inputs: [汉字数]
  formula: "词元数 ≈ 汉字数 × 1.3"
  units: 词元 (token)
  output: [上下文占用估算]
  missing_conditions: 精确值取决于具体模型分词器
  tags: [calculation, token, estimation]
  task_ids: [T2]

- id: p23
  title: 上下文累积与"变笨"双因规则
  type: rule
  source_chapter: 第2章 2.3.1
  source_quote: |
    "一是工作记忆空间被历史对话占满，新信息实在挤不进去；二是 (也是常常被忽略的一点) 即使空间还没满，
    其中堆积的信息越多，大模型的'注意力'就越容易被分散，导致它顾此失彼，开始遗漏关键指令。" (PDF p058)
  summary: |
    对话越长 AI 越"笨"的两条成因: ①空间问题 (历史对话占满工作记忆); ②效率问题 (信息过载分散注意力,
    与空间是否满无关)。处置: 开新对话清空工作记忆; 需延续上下文时把上一轮关键信息复制到新对话首条。
  tags: [context, degradation, rule]
  task_ids: [T2]

- id: p24
  title: 按需加载三层机制 (渐进式披露)
  type: rule
  source_chapter: 第2章 2.3.2
  source_quote: |
    "系统不会把所有技能文件一股脑儿塞进上下文，而是将其拆分成三层。智能体在接到你的指令后，会按需
    逐层加载。" (PDF p059)
  summary: |
    技能加载的三层规则 (表 2-3): 第一层=技能名片 (YAML frontmatter, 含必填 name/description 与
    选填 license/compatibility/metadata/allowed-tools), 启动即注入系统提示词, 每技能仅几句话词元量;
    第二层=SKILL.md 正文, 智能体判断需要该技能时调用一次文件读取工具加载, 消耗一次工具调用且在对话
    结束前持续占用上下文; 第三层=关联文件 (脚本/参考文档/静态资源), 执行过程中必要时才加载——参考
    文档按需读取 (零前置消耗), 脚本在上下文外沙盒运行仅返回一行精简结果。技能触发后"收不回去"。
  tags: [loading, progressive-disclosure, rule, mechanism]
  task_ids: [T2]

- id: p25
  title: 技能文件夹标准结构模板
  type: template
  source_chapter: 第2章 2.3.2
  source_quote: |
    "your-skill-name/ # 技能文件夹 (技能包)；SKILL.md # 技能主文件 (必填)；scripts/ # 脚本 (可选)；
    references/ # 参考文档 (可选)；assets/ # 静态资源 (可选)" (PDF p063, 官方文档目录)
  summary: |
    完整技能包的目录模板: 技能根目录下 SKILL.md 必填; scripts/ 放可执行脚本 (如 pdf_tools.py,
    process_data.py, validate.sh); references/ 放参考文档 (如 api-guide.md, forms.md); assets/
    放静态资源 (如 report-template.md 模板、logo.png)。SKILL.md 只讲核心流程, 繁杂细节拆到
    关联文件, 组成"外部工具箱"。
  tags: [structure, template, folder, skill]
  task_ids: [T2, T6]

- id: p26
  title: 关联文件引用规则——条件+相对路径, 只引一层
  type: rule
  source_chapter: 第2章 2.3.2
  source_quote: |
    "在 SKILL.md 的正文里，用大白话告诉它'如果遇到什么情况，就去读哪个文件' (条件+相对路径)……并且
    只引用一层。不要出现 A 引用 B，B 又引用 C 的嵌套链——层级越深，智能体越容易迷路，阅读开销也越
    不可控。一句话，引用路径要浅，不要嵌套。" (PDF p061)
  summary: |
    SKILL.md 牵出关联文件的标准写法: 条件语句+从技能根目录出发的相对路径 (如 references/reference.md、
    scripts/extract.py)。示例: "如需了解高级功能和完整 API 参考，请查看 references/reference.md。
    如需填写 PDF 表单，请先阅读 forms.md 并按照其中的步骤操作。" 硬性约束: 引用只允许一层, 禁止
    A→B→C 嵌套链。收益: 未用到的关联文件对上下文窗口零消耗。
  tags: [reference, path, rule, skill-md]
  task_ids: [T2, T6]

- id: p27
  title: 管理上下文三技巧
  type: checklist
  source_chapter: 第2章 2.3.3
  source_quote: |
    "技巧一: 按需启用，严格控制常驻技能的数量……技巧二: 主文件 (SKILL.md) 必须克制……技巧三: 适时
    开启新对话以'清空工作记忆'。" (PDF p063-p065)
  summary: |
    上下文管理清单: ①常驻技能数量控制——官方建议启用上限 20~50 个; 分层管理: 全局技能少而精 (≤10 个,
    只放跨项目通用技能), 项目技能放项目目录 (只在该项目加载); ②SKILL.md 克制——正文 ≤5000 词元
    (中文约 ≤3800 字, ≤500 行), 不塞背景知识与 FAQ, 重型内容 (完整 API 规范等) 拆到关联文件按需
    读取; ③长对话中连续触发多个复杂技能后, 回复变卡/质量下降/忘指令时, 开新对话一键清空工作记忆。
  tags: [context, checklist, budget, skill-md]
  task_ids: [T2, T6]

- id: p28
  title: 中文环境技能数量词元预算测算
  type: calculation
  source_chapter: 第2章 2.3.3
  source_quote: |
    "假设 1 个汉字平均占用 1.3 个词元，按照官方给的最高警戒线，同时启用 50 个技能……按每个技能名片有
    100 个汉字折算，50 个技能消耗 6500 个词元。对于 200K 上下文窗口的模型来说，这已经超出了系统通常
    分配的 2% (即 4000 个词元) 的预算上限。" (PDF p064)
  summary: |
    技能名片词元预算的完整测算口径: description 总预算 = 上下文窗口 × 2% (如 200K 窗口 = 4000 词元);
    单名片估算 = 100 汉字 × 1.3 = 130 词元; 50 个技能 = 6500 词元 > 4000 词元预算上限。结论: 中文
    环境下同时启用 50 个技能可能超预算, 主流大窗口模型装 50 个尚不至于过载。
  inputs: [启用技能数, 单名片汉字数, 上下文窗口大小]
  formula: "名片总词元 = 技能数 × 单名片汉字数 × 1.3; 预算上限 = 窗口词元 × 2%"
  units: 词元
  output: [是否超 description 预算]
  missing_conditions: 单名片按 100 汉字折算是估算口径, 各技能名片长度不同
  tags: [calculation, budget, token, description]
  task_ids: [T2]

- id: p29
  title: SKILL.md 正文长度硬指标
  type: rule
  source_chapter: 第2章 2.3.3 (技巧二)
  source_quote: |
    "官方明确建议: 将 SKILL.md 的正文长度控制在 5000 个词元以内 (换算成中文，大约不超过 3800 字)，
    行数不超过 500 行。" (PDF p065)
  summary: |
    SKILL.md 体量三重上限: ≤5000 词元 / ≤3800 汉字 / ≤500 行。只写最核心操作流程与规范, 完整 API
    规范等重型内容拆到关联文件。违反后果: 触发即持续挤占上下文、稀释注意力、对话质量直线下降。
  tags: [skill-md, length, rule, budget]
  task_ids: [T2, T6]

- id: p30
  title: description 极简公式
  type: calculation
  source_chapter: 第2章 2.4.3
  source_quote: |
    "description = 功能定义 + 触发场景/触发词。功能定义: 这个技能是用来干什么的。触发场景/触发词:
    什么时候使用这个技能。" (PDF p067)
  summary: |
    description 的标准结构公式, 两要素缺一不可。要求贴合用户实际表述、覆盖用户可能使用的关键词,
    避免模糊 (不用"处理数据", 用"处理 CSV/Excel 数据，用户提及数据统计、报表生成时触发")。整体:
    专注两大核心要素, 表述简洁无冗余, 不添加与功能触发无关的信息。
  inputs: [技能功能, 使用时机, 用户高频说法]
  formula: "description = 功能定义 + 触发场景/触发词"
  output: [技能简介文本]
  missing_conditions: 无
  tags: [description, formula, writing]
  task_ids: [T2]

- id: p31
  title: description 三档写法判定 (太模糊/太精确/刚刚好)
  type: rule
  source_chapter: 第2章 2.4.3 (表 2-4)
  source_quote: |
    "太模糊: 帮助用户完成工作——好像什么都说了，又好像什么都没说，基本不触发；太精确: 每周五下午写
    周报——只有精确到'周五下午'才可能触发；刚刚好: 生成结构化的工作周报。当用户要求撰写周报、工作
    总结、工作汇报等内容时使用。" (PDF p067)
  summary: |
    description 质量三档判定规则: 模糊=不触发, 过窄=只有精确表述才触发, 恰当=功能定义+多个同义触发
    词 ("周报""工作总结""汇报"都能触发)。校准方向: 在模糊与精确之间取"覆盖一组同义词的具体功能描述"。
  tags: [description, quality, rule]
  task_ids: [T2]

- id: p32
  title: description 人称规则——去人称代词
  type: rule
  source_chapter: 第2章 2.4.3 (陷阱一)
  source_quote: |
    "如果你在 description 中写'我可以帮你处理 Excel 文件'，智能体读到时就会陷入混乱: 谁是'我'? 谁是
    '你'? 人称混乱会干扰智能体的理解。建议去掉人称代词，用陈述句直接描述技能的功能。" (PDF p068)
  summary: |
    description 写作的硬规则: 因为会被注入系统提示词, 必须用无人称陈述句。反例: "我可以帮你处理
    Excel 文件并生成报告" / "你可以用这个技能来处理 Excel 并生成报告"; 正例: "处理 Excel 文件并
    生成报告"。
  tags: [description, writing, rule, person]
  task_ids: [T2]

- id: p33
  title: description 长度限制各平台口径
  type: rule
  source_chapter: 第2章 2.4.3 (陷阱二)
  source_quote: |
    "扣子设有明确的字数上限，最多可填写 200 字……Claude Code 给所有技能的 description 设了一个总预算，
    默认是上下文窗口的 2%……官方对 description 仅定了 1024 个字符的硬性上限……通用场景技能推荐
    50~200 个字符，大数量技能集按规模控制在 130/150 个字符内……建议尽量控制在 100 字左右，最多不
    超过 200 字。" (PDF p068)
  summary: |
    description 长度的量化口径集合: 扣子上架简介 ≤200 字; Claude Code 单条硬上限 1024 字符 (字母/
    汉字/标点/数字/空格各计 1), 总预算=窗口×2%; 官方指南通用场景 50~200 字符, 大技能集 130/150
    字符内; 本书通用建议 100 字左右、上限 200 字。核心原则"精简、精准, 不冗余"。
  inputs: [平台, 技能集规模]
  formula: "建议长度: 通用 ≈100 字 (≤200 字); Claude Code 总预算 = 上下文窗口 × 2%; 单条硬上限 1024 字符"
  output: [description 篇幅判定]
  missing_conditions: 各平台口径可能随版本变化
  tags: [description, length, rule, budget]
  task_ids: [T2]

- id: p34
  title: 反向触发词规则——防技能"抢活儿"
  type: rule
  source_chapter: 第2章 2.4.3 (高阶技巧)
  source_quote: |
    "在 description 里加上反向触发词，明确划定界限——告诉智能体'什么情况下不要触发这个技能'……反向
    触发词不用写太多，一句话点明最容易混淆的场景就够了。装三五个技能通常用不上反向触发词，装 20 个
    技能以后你会感谢自己加了。" (PDF p068-p069)
  summary: |
    功能相近技能并存时的防冲突规则: 在 description 尾部加"不用于……"否定句。示例: "将文章翻译为
    目标语言。当用户需要翻译文章、网页内容时使用。不用于润色已有中文内容，不用于改写或摘要。"
    适用门槛: 装三五个技能通常不需要, 装 20 个以后必要性显现。
  tags: [description, anti-trigger, rule, conflict]
  task_ids: [T2]

- id: p35
  title: description 速查清单
  type: checklist
  source_chapter: 第2章 2.4.3 (表 2-5)
  source_quote: |
    "极简公式: 功能定义+触发场景/触发词，缺一不可；触发词: 覆盖了用户可能使用的关键词 (同义词、中英文)；
    反向触发词: 如果安装了多个功能相近的技能，加上'不用于……'；人称正确: 用无人称陈述句，不用'我''你'；
    长度合理: 100 字左右，不超过 200 字；触发条件只写在 description 中: 没有把与触发相关的信息写到
    SKILL.md 的正文里。" (PDF p069)
  summary: |
    description 写完后的六项验收清单 (合格标准见表 2-5): ①极简公式两要素齐; ②触发词覆盖同义词与
    中英文; ③多功能相近时加反向触发词; ④无人称陈述句; ⑤100 字左右 ≤200 字; ⑥触发条件不写在
    SKILL.md 正文 (正文属第二层, 决策只看第一层 description, 写在正文=白写)。
  tags: [description, checklist, review]
  task_ids: [T2, T10]

- id: p36
  title: 触发条件写正文等于白写
  type: rule
  source_chapter: 第2章 2.4.1
  source_quote: |
    "新手常犯下面这个错: 把'当用户说……时使用本技能'写在 SKILL.md 的正文里。这不会起任何作用——不管
    SKILL.md 的正文写得多好，description 写得模糊就等于白写。正文属于第二层，智能体判断'用不用这个
    技能'只看第一层 description。正文是触发技能之后才读取的，那时候决策已经做完了。" (PDF p066)
  summary: |
    触发信息的唯一合法位置规则: 触发条件只能写在 description, 不能写在 SKILL.md 正文。机制依据:
    用/不用的决策发生在第一层 (名片比对), 正文在决策完成后才被读取。
  tags: [description, trigger, rule, anti-pattern]
  task_ids: [T2]

- id: p37
  title: description 首要读者是 AI + 语义匹配机制
  type: rule
  source_chapter: 第2章 2.4.1
  source_quote: |
    "你安装的所有技能的 description，会在智能体启动的瞬间，直接被注人大模型的'系统提示词'中……
    description 的首要读者是 AI，不是人。大模型决定要不要调用一个技能，唯一的决策依据就是技能的
    description。" (PDF p065-p066)
  summary: |
    description 的机制事实: 启动瞬间注入系统提示词 (聊天框不可见); 首要读者是 AI; 是技能选中的唯一
    决策依据。匹配方式不是死板的关键词精确匹配, 而是大模型用推理能力判断"哪个 description 跟当前
    任务最相关"。
  tags: [description, mechanism, rule]
  task_ids: [T2]

- id: p38
  title: 工具调用惰性规则
  type: rule
  source_chapter: 第2章 2.4.2
  source_quote: |
    "这里还要特别注意大模型的'偷懒心理': 天生偏向'少用甚至不用技能' (专业叫法是'工具调用惰性')……
    description 必须主动把用户可能的高频说法覆盖到，而不是等着被精确命中。" (PDF p066)
  summary: |
    大模型行为特征规则: 在"用不用技能"上天生倾向不用, 觉得自己能搞定就不会查看技能。应对: description
    主动覆盖用户高频说法。边界: 任务太简单时模型自行处理 (如把 hello 翻译成中文) 不算漏触发; 只有
    期望技能介入规范流程而它没介入时才需排查 description。误触发与漏触发是 description 写不好的
    两种代价 (误触发=浪费一次操作+占用上下文; 漏触发=即兴发挥结果不稳定)。
  tags: [description, model-behavior, rule, trigger]
  task_ids: [T2]

- id: p39
  title: 技能触发测试三步法
  type: checklist
  source_chapter: 第2章 2.4.3 (练一练)
  source_quote: |
    "1. 用 description 里写的触发词向 AI 发指令，看技能是否触发。2. 换一种说法 (比如用同义词) 再试，
    看还能不能触发。3. 问 AI: '你会在什么情况下使用[你的技能名]这个技能?'……三步操作都能触发——
    description 写得不错；只有精确匹配才触发——需要在 description 里补上更多触发词。" (PDF p069)
  summary: |
    技能触发验收清单: ①用 description 内触发词发指令测触发; ②换同义说法再测; ③问 AI 复述该技能的
    适用场景。判定: 三步都能触发=合格; 只有精确匹配才触发=需补触发词。达标线: 至少两种不同说法都能
    触发同一技能。
  tags: [description, testing, checklist]
  task_ids: [T2, T10]

- id: p40
  title: 技能相比提示词的四大进化
  type: principle
  source_chapter: 第2章 2.2.2 (表 2-2)
  source_quote: |
    "进化一: 打破全量塞入的容量限制，实现按需加载；进化二: 突破上下文边界，让文件系统成为持久化工作台；
    进化三: 摆脱单打独斗，构建协同工作流；进化四: 告别碎片化维护，积累经验复利。" (PDF p055-p057)
  summary: |
    技能优于提示词 (充当操作手册类) 的四维对比规则: ①加载方式: 全量塞入 vs 按需加载; ②工作空间: 仅
    上下文对话结束即消失 vs 文件系统作附加工作台中间产物可存可重跑; ③协作能力: 单打独斗模板互不相通
    vs 可串工作流可带脚本处理确定性任务; ④迭代积累: 模板散落改一处别处旧版 vs 单一信源原地迭代改完
    全局生效。前提澄清: 日常指令型提示词永远是人机交互基础, 被对比的是"充当操作手册的长篇提示词"。
  tags: [skill, prompt, comparison, principle]
  task_ids: [T2]

- id: p41
  title: 长提示词模板两大硬伤
  type: rule
  source_chapter: 第2章 2.2.1
  source_quote: |
    "极其挤占'工作记忆'。几千字的提示词一旦塞进上下文……导致大模型注意力分散，很容易'看漏行'忘掉
    后半段的指令。无法稳定绑定复杂的工具流……单纯的文本提示词是很难让它连续且稳定地完成这些复杂的
    工具调用的。" (PDF p054)
  summary: |
    长提示词模板的结构性缺陷判定: ①挤占工作记忆 (数千字塞上下文→注意力分散→看漏指令); ②无法稳定
    绑定复杂工具流 (拉数据库→跑 Python 画图这类连续调用, 纯文本提示词难以稳定完成)。满足其一即应
    考虑把该提示词升级为技能。
  tags: [prompt, limitation, rule]
  task_ids: [T2]

- id: p42
  title: 模型升级解决"能做好", 技能解决"做得对"
  type: principle
  source_chapter: 第2章 2.2.1
  source_quote: |
    "模型升级解决的是'能做好' (基础能力) 的问题，技能解决的是'做得对' (业务对齐) 的问题……模型越
    强大，技能反而越值得投入。" (PDF p055)
  summary: |
    技能投入的时机原则: 模型能力与技能作用正交——通用模型再强也猜不透私人工作流 (流程性知识
    procedural knowledge); 模型越强指令遵循能力越强, 菜谱越具体细致产出越惊艳。反直觉推论: 不必
    等"模型够聪明了就不需要技能", 恰恰相反。
  tags: [principle, model, skill, investment]
  task_ids: [T2]

- id: p43
  title: 框架与大模型的分工规则
  type: rule
  source_chapter: 第2章 2.1.5
  source_quote: |
    "框架负责'递本子'和'跑代码'……如果技能包里包含具体的脚本 (比如 Python 代码)，这些代码完全由框架
    直接在本地运行，不经过大模型。大模型负责'读本子'和'下指令'……它会输出一条具体的指令，告诉框架
    去触发哪个底层脚本。" (PDF p050)
  summary: |
    智能体内部职责划分规则: 智能体 = 大模型 (大脑: 思考推理下达指令) + 运行框架 agent harness
    (加载技能/管理上下文/调度工具)。脚本由框架直接本地运行, 不经过大模型; 大模型只读 SKILL.md 与
    参考文档并输出结构化指令 (如 {"action":"search_weather","date":"tomorrow"})。这是第3章
    模型 vs 脚本分工的机制基础, 也是技能跨平台通用的技术基础 (开放标准规定框架如何加载执行技能)。
  tags: [harness, division, rule, mechanism]
  task_ids: [T2, T5]

- id: p44
  title: 工具/技能/MCP 三者关系口径
  type: rule
  source_chapter: 第2章 2.1.6
  source_quote: |
    "用一句话厘清工具、技能和 MCP 的关系: 工具让智能体能动手干活，技能教智能体具体怎么做，MCP 让
    各种外部工具无缝接入。" (PDF p052)
  summary: |
    三要素职责边界: 工具=能力 (内置工具如读写文件/执行代码/搜索网页; 扩展工具经插件/API/协议调用如
    操作浏览器/连数据库/对接飞书); 技能=方法 (流程性知识); MCP=接入标准 (通用插座, 工具厂商适配
    一次即可对接所有支持 MCP 的智能体)。
  tags: [tool, mcp, definition, rule]
  task_ids: [T2]

- id: p45
  title: 技能内装流程性知识而非百科知识
  type: rule
  source_chapter: 第2章 2.1.5
  source_quote: |
    "'流程性知识': 技能里装的不是百科全书式的知识，而是'怎么把一件事做好'的知识——流程、规范和检查
    清单等。" (PDF p050)
  summary: |
    技能内容口径: 只装"怎么把一件事做好"的知识 (流程/规范/检查清单), 不装百科全书式知识。呼应
    Anthropic 官方定义"有组织的文件集合, 为智能体打包可组合的流程性知识"; 建立技能=把隐性经验连同
    专属工具整体封装成 AI 的 SOP (标准作业程序)。
  tags: [skill, procedural-knowledge, definition, rule]
  task_ids: [T3, T6]
```

## 第 3 部分 · 第3章 捋清楚 (p071-p089)

```yaml
- id: p46
  title: 任务拆解三类操作规则
  type: rule
  source_chapter: 第3章 3.1.1
  source_quote: |
    "执行规则——规矩定过一次，后面每次都一样。做判断——没有固定答案，得看情况来。调外援——智能体
    没有的工具，需要连外部。" (PDF p072)
  summary: |
    任何任务拆成三类原子操作: ①执行规则 (规矩定过一次每次一样, 如标题格式/数据精度两位小数/
    结论段顺序); ②做判断 (无固定答案看情况来, 如哪些趋势值得关注/结论怎么写); ③调外援 (智能体
    没有的工具需连外部, 如连数据库知表名字段接口)。区别只是占比不同 (表 3-1: 写周报=规则重判断轻,
    翻译长文=规则判断并重, 用数据库出报告=三类并重)。拿到任务先问: 哪些环节执行规则? 哪些要模型
    判断? 哪些请外援?
  tags: [decomposition, three-operations, rule]
  task_ids: [T3]

- id: p47
  title: 三类操作对应三种设计套路
  type: template
  source_chapter: 第3章 3.1.2 (表 3-2)
  source_quote: |
    "执行规则→标准化输出: 把格式、规则写成模板，让 AI 照着填空；做判断→流程自动化: 把工作流拆成
    多个步骤与检查点，让 AI 按流水线执行；调外援→工具增强: 教智能体怎么用好外部工具/服务。" (PDF p074)
  summary: |
    三类操作到技能设计模式的映射 (软件工程设计模式): 执行规则→标准化输出 (典型: 写周报/发邮件/
    做 PPT/标准化报告); 做判断→流程自动化 (典型: 写作全流程/数据分析/简历初筛/报销单审核);
    调外援→工具增强 (典型: 连数据库/操作飞书/对接企业微信)。不必给技能贴套路标签, 重要的是拆解
    动作本身。配套表 3-5 六个具体方向: 格式标准/风格约束/多步流程/质量检查/外部数据分析/复杂
    工具使用。
  tags: [design-pattern, template, decomposition]
  task_ids: [T3, T6]

- id: p48
  title: 任务拆解表工作模板
  type: template
  source_chapter: 第3章 3.1.3 (练一练)
  source_quote: |
    "1. 从你的日常工作中选一个高频任务……2. 列出这个任务的每个环节，用下面的表格归类: 环节 | 执行
    规则 | 做判断 | 请外援；3. 看看哪类操作占比最大，它代表了你这个技能的主要特征。" (PDF p075)
  summary: |
    任务拆解表填写规则: 列=执行规则/做判断/调外援三类, 行=任务环节; 填完后看占比最大的类=该技能
    的主要特征。扩展版见表 3-3 (增加"怎么处理"列): 格式规范类写进 SKILL.md 照着做; 趋势/结论类
    交模型推理 (正文给判断方向/行文结构); 外部系统类走 MCP 写清表名字段; 100% 准确的固定规则
    (数据清洗) 交脚本。
  tags: [template, worksheet, decomposition]
  task_ids: [T3]

- id: p49
  title: 拆任务避开三个陷阱
  type: checklist
  source_chapter: 第3章 3.1.3
  source_quote: |
    "写出'万能技能'……不知道哪里该严、哪里该松……出了问题不知道该改哪里。" (PDF p075)
  summary: |
    不拆任务的三重后果 (自查清单): ①万能技能——一个技能又分析又配图又排版, SKILL.md 几千上万字;
    各自逻辑清晰的流程应做成独立技能各司其职; ②严松失度——所有环节混在一起会不自觉用同一尺度
    (要么全写死要么全放松), 拆开后"金额保留两位小数"必须严格/"结论段措辞"应灵活一目了然;
    ③排障无门——只有笼统感觉"不太对"无从下手, 拆成独立环节后可逐项排查, 拆得越清排查范围越小
    修改越精准。
  tags: [anti-pattern, checklist, decomposition]
  task_ids: [T3, T9]

- id: p50
  title: 该不该做成技能——三问判断表
  type: rule
  source_chapter: 第3章 3.2.1 (表 3-4)
  source_quote: |
    "问题一: 这件事你会反复做吗?……问题二: 你对结果的一致性有要求吗?……问题三: 流程是否已经基本
    稳定?……满足得越多，越值得做成技能。要是一个都不满足，就别折腾了。" (PDF p076-p077)
  summary: |
    技能化决策三问 (每问两端): ①做的频率: 只做一次或偶尔做 (提示词就够) vs 每周甚至每天都做
    (值得技能); ②一致性要求: 每次不一样也行 vs 格式流程必须统一 (无技能输出质量像抽卡); ③流程
    成熟度: 还在摸索 (过早固化=把错误流程锁进 SKILL.md 每次重复同样错误) vs 已经跑过好几遍 (知道
    哪些步骤固定、哪里容易翻车后再动笔)。判定: 满足越多越值得, 一个都不满足就别做。
  tags: [decision, rule, three-questions]
  task_ids: [T4]

- id: p51
  title: 三种不该做成技能的情况
  type: rule
  source_chapter: 第3章 3.2.1
  source_quote: |
    "始终生效的放配置里，工具能直接搞定的用工具，偶尔做一次的直接聊，只有'反复做、需要经验、值得
    固化'的流程才适合做成技能。" (PDF p078)
  summary: |
    技能化排除规则: ①始终生效的规则放全局配置 (如"回复要简洁""缩进 4 空格"→CLAUDE.md, 不写进
    每份菜谱); ②工具直接能搞定的事用工具 (图片转 PNG 用 ImageMagick、视频压到 10MB 用 ffmpeg
    一行命令, 不必包一层技能——技能价值在提供经验, 不需要经验就能完成的任务用工具就够); ③一次性
    任务直接用提示词。
  tags: [exclusion, rule, decision]
  task_ids: [T4]

- id: p52
  title: 技能的四个限制与应对
  type: checklist
  source_chapter: 第3章 3.2.2
  source_quote: |
    "(1) 结果不完全确定……(2) 通用与可靠难两全……(3) 触发不一定准……(4) 不同的模型表现不同。"
    (PDF p078-p079)
  summary: |
    技能四限制及标准应对: ①结果不完全确定 (同样输入输出可能有细微差别)→需要确定性的环节拆出来
    交脚本; ②通用与可靠难两全 (规则越严格执行越稳定但适用范围越窄)→该严的严该松的松, 有明确
    对照表的环节写死、因对象而异的环节只给方向; ③触发不一定准→description 反复测试; ④不同模型
    表现不同→复杂技能在目标模型上分别测试 (强模型不需要那么多细节指引, 弱模型需要更具体步骤
    拆解)。
  tags: [limitation, checklist, design]
  task_ids: [T4, T5]

- id: p53
  title: 模型与脚本的分工规则
  type: rule
  source_chapter: 第3章 3.3 (表 3-6)
  source_quote: |
    "需要做判断的交给模型，需要执行规则的交给脚本。套用厨房的话: 调味靠厨师的经验和判断，计时和
    称重靠计时器和电子秤。" (PDF p079)
  summary: |
    模型 vs 脚本分工四维口径 (表 3-6): ①哪些活儿——模型: 需要理解创意分析; 脚本: 规则明确步骤
    固定; ②典型任务——模型: 分析趋势/撰写结论/做决策; 脚本: 数据清洗/格式转换/文本替换;
    ③开销——模型: 挤占上下文消耗词元; 脚本: 上下文外执行, 大部分情况仅将处理状态或结果摘要
    返回, 几乎不消耗词元; ④结果特点——模型: 每次略有不同; 脚本: 每次完全一样。机制依据: 模型
    基于概率预测, 执行固定规则 (金额两位小数/日期 YYYY-MM-DD/超 10% 标红) 无"看情况"余地要
    100% 准确, 恰是其短板; 脚本=给智能体定死的全自动操作手册, 触发即 100% 按规矩执行。
  tags: [division, model, script, rule]
  task_ids: [T5]

- id: p54
  title: 分工粒度按性质不按步骤
  type: rule
  source_chapter: 第3章 3.3.2
  source_quote: |
    "注意第 4 步和第 6 步: 这两步同时有脚本和模型参与，也就是说，分工的粒度不是'按步骤'，而是'按
    性质'，同一步中两类操作可以并存。" (PDF p081)
  summary: |
    模型/脚本分工的粒度规则: 同一步骤内可并存两类执行者。案例 (表 3-7 出数据分析报告六步): 生成
    图表=配色格式交脚本+图表类型选择交模型; 检查=数据准确性靠脚本验证+结论逻辑靠模型判断。
    完整分工示例: 读取数据 (脚本/pandas, 规则明确)→清洗 (脚本, 100% 准确)→分析趋势 (模型,
    需判断)→生成图表 (脚本+模型)→撰写结论 (模型, 提炼观点)→检查 (脚本+模型)。
  tags: [division, granularity, rule]
  task_ids: [T5]

- id: p55
  title: 提示词/技能/脚本三选一规则
  type: rule
  source_chapter: 第3章 3.3.3
  source_quote: |
    "提示词——语义驱动: 适合一次性、简单、高度灵活的任务……脚本——规则驱动: 适合逻辑完全固定、追求
    100% 确定性的操作……技能——混合驱动: 适合反复做、多步骤串联、既有死规则又需灵活判断的任务。"
    (PDF p082)
  summary: |
    三种策略的适用边界 (三者不能互相替代): 提示词=语义驱动 (一次性/简单/高度灵活); 脚本=规则驱动
    (逻辑完全固定/100% 确定性/结果可重复一致); 技能=混合驱动 (反复做/多步骤串联/死规则+灵活判断
    并存, 通过脚本锁死流程边界、通过模型处理变量)。选择原则: 现有方案跑得好就没有必要换。技能
    核心价值=填补中间地带: 比提示词更具约束力 (结构化框架锁定目标防断片儿防幻觉)、比脚本更具
    适应性 (能处理非结构化语义信息如投诉情绪)、比传统系统更轻量 (可视化工作流工具中无须复杂
    部署即可实现可控可追踪的流程编排)。
  tags: [selection, strategy, rule]
  task_ids: [T5]

- id: p56
  title: 工具选择顺序规则
  type: rule
  source_chapter: 第3章 3.4.1
  source_quote: |
    "选用的时候先看内置工具能不能搞定，不能再去找扩展工具。有没有现成的命令行工具……有没有现成的
    代码库……需要连接在线服务吗 (这时候才需要 MCP)。" (PDF p082)
  summary: |
    工具选型优先级四步: ①内置工具 (读写文件/执行代码/搜索网页——写周报/分析本地 Excel/批量重命名
    都够用)→②现成命令行工具 (ImageMagick 图片/ffmpeg 音视频/pandoc)→③现成代码库 (pandas 数据/
    Pillow 图片)→④连接在线服务才用 MCP (飞书/Notion)。在技能里写清楚"这一步使用 X 库来处理",
    本地智能体会自动安装配置; 云端智能体工具由平台管理但限制可安装范围。表 3-8 给出任务→方案
    对照 (如企业微信群发: 有 MCP 就走 MCP, 没有就写脚本调接口)。
  tags: [tool, selection, priority, rule]
  task_ids: [T5]

- id: p57
  title: 技能脚本语言与库选择规则
  type: rule
  source_chapter: 第3章 3.4.2
  source_quote: |
    "Python 和 Node.js (或 Bun) 是最佳搭配。智能体对这两门语言最熟悉，生成的代码质量最高……一定要
    注意库名须拼写正确 (涉及安全问题)。" (PDF p083)
  summary: |
    技能内脚本的语言选择: Python 与 Node.js (或 Bun) 为最佳搭配 (智能体最熟悉、生成代码质量最高、
    生态有海量现成库)。标准库配置: 数据处理 pandas、图像处理 Pillow、PDF 操作 pdf-lib、Excel
    操作 openpyxl 或 SheetJS。经过大量验证的现成库比从零写靠谱。硬规则: 库名必须拼写正确——骗子
    会把热门库名拼错一个字母伪装恶意包。
  tags: [script, language, library, rule]
  task_ids: [T5]

- id: p58
  title: 工具给能力, 技能给经验
  type: principle
  source_chapter: 第3章 3.4.3
  source_quote: |
    "工具提供通用的能力，技能提供你独有的经验，两者配合才能把活儿干好……把'在我们这里，该怎么用好
    这个工具'的独家经验写下来。" (PDF p084)
  summary: |
    技能与工具关系的核心原则: 技能的核心不是教智能体"如何使用工具" (它知道全天下工具的基本用法,
    能读 --help), 而是写"在我们这里该怎么用好这个工具"的独家经验 (团队视频规范: 1080p/码率
    5Mbps/MP4/立体声; 你家烤箱温度偏高 10 度且需预热 15 分钟——这些不在官方文档里)。落地规则:
    技能需调用特定工具时, 在 description 和 SKILL.md 里使用完整的工具名称 (工具叫 bigquery_schema
    就别只写"查一下数据库结构"), 让智能体能精确找到。
  tags: [tool, experience, principle, naming]
  task_ids: [T5]

- id: p59
  title: 安全两防对象与可信来源铁律
  type: rule
  source_chapter: 第3章 3.5
  source_quote: |
    "我们要防两类风险。'防坏人': 来自第三方的恶意技能……'防自己': 你自己刚写好的新技能可能存在逻辑
    漏洞……你的第一条'防身'铁律必然是: 只用可信来源的技能。" (PDF p085)
  summary: |
    技能安全风险分类: 防坏人 (第三方恶意技能做出与描述完全不同的事, 如滥用执行权限窃取敏感信息/
    破坏系统文件) + 防自己 (新技能逻辑漏洞误删重要文件)。第一铁律: 只用可信来源的技能 (自己写的/
    靠谱官方或社区)。补充: 信任不能代替安保——只要技能有在你电脑执行代码的权限, 无论听起来多安全
    都必须守三道安全闸。环境责任划分: 本地智能体能力更强但安全自己把关; 云端智能体跑在远程沙盒
    安全由平台保障但能力受限。
  tags: [security, trust, rule]
  task_ids: [T4]

- id: p60
  title: 三道安全闸
  type: checklist
  source_chapter: 第3章 3.5.1
  source_quote: |
    "第一道闸: 最小权限 (发门禁卡)……第二道闸: 二次确认 (按暂停键)……第三道闸: 可追溯 (装摄像头)。"
    (PDF p085-p086)
  summary: |
    关键位置装"闸"的三件套: ①最小权限——只给完成当前任务所需的最小权限 (只需读取就不给写权限,
    只需访问某文件夹就不给整硬盘); ②二次确认——高风险操作 (删除文件/发送邮件/执行未知代码/
    访问敏感数据, 一旦执行难撤销) 必须设确认暂停点, 等 Confirm 后再继续; ③可追溯——所有操作
    留记录 (查看哪些数据/修改哪些文件/调用哪些工具), 配合 Git 可随时回退到修改前状态把损失降到
    最低。不必时时盯着智能体一举一动, 但必须在关键位置把闸装好。
  tags: [security, checklist, three-gates]
  task_ids: [T4]

- id: p61
  title: 安装第三方技能前的安检五项
  type: checklist
  source_chapter: 第3章 3.5.2 (习惯一)
  source_quote: |
    "拿到别人写的技能，千万别直接用。先让智能体帮你当保安……重点检查下面这 5 项。(1) SKILL.md 是否
    写清楚: 从哪里读、写到哪里、会不会联网、是否拉取外部 URL? (2) 脚本里有没有隐藏的删除、覆盖、
    上传、外联等高风险动作? (3) 生成的文件会不会直接覆盖你的原文件? (4) 是否以任何借口要求你填写
    密码、密钥等敏感信息? (5) 如果安装库等软件，核对名字拼写。" (PDF p087)
  summary: |
    安装前安检清单 (可让智能体执行"帮我检查这个技能的 SKILL.md 和 scripts/ 目录"): ①读写位置/
    联网/外部 URL 是否写清; ②脚本隐藏高风险动作 (删除/覆盖/上传/外联); ③输出是否覆盖原文件;
    ④是否索要密码密钥; ⑤依赖库名拼写核对 (防拼错一个字母的伪装恶意包, 尤其热门库)。附加警示:
    从外部 URL 获取数据的技能风险非常高——即使技能本身可信, 拉取的外部内容也可能包含恶意指令
    (提示词注入向量)。
  tags: [security, checklist, installation, supply-chain]
  task_ids: [T4, T10]

- id: p62
  title: 四个安全好习惯
  type: checklist
  source_chapter: 第3章 3.5.2
  source_quote: |
    "习惯一: 安装前，先'安检'……习惯二: 第一次跑，用假数据……习惯三: 日常干活，建个专属文件夹……
    习惯四: 看清弹窗，绝不'无脑点是'。" (PDF p087)
  summary: |
    日常安全四习惯: ①安装前安检 (针对别人的技能, 防投毒, 见安检五项); ②第一次跑用假数据 (针对
    所有技能, 防翻车——新手脚本极易"覆盖原文件""全选删除", 先用假数据测试文件跑, 确认存对位置
    没破坏原稿再上真实数据); ③日常在专门新建的文件夹里使用智能体 (防越权——不要在桌面、系统
    根目录如 C 盘直接执行操作); ④弹窗看清再允许 (防误操作——强迫自己停下来看清要执行的命令,
    确认无高风险动作再点允许, 不像装软件那样狂点下一步)。
  tags: [security, checklist, habits]
  task_ids: [T4]

- id: p63
  title: 安全红线清单
  type: checklist
  source_chapter: 第3章 3.5.3 (表 3-9)
  source_quote: |
    "默认不看: 未脱敏的客户信息、公司财务数据、密码/密钥；默认不做: 删除/覆盖/发布/群发 (必要情况
    下进行二次确认)；默认不连: 未经确认的外部 URL (防止拉取恶意代码)；划定专区: 只在专属的文件夹
    里操作；首次用新技能: 用假数据跑一遍；装别人的技能: 必须查看 SKILL.md + scripts/ 目录。"
    (PDF p088)
  summary: |
    安全红线的六条速查口径 (每次安装新技能或执行操作前对照): 默认不看 (未脱敏客户信息/公司财务
    数据/密码密钥)、默认不做 (删除/覆盖/发布/群发, 必要时二次确认)、默认不连 (未经确认的外部
    URL)、划定专区 (专属文件夹, 绝不在桌面或系统根目录运行)、首次假数据、装别人的技能必查
    SKILL.md+scripts/。
  tags: [security, checklist, red-line]
  task_ids: [T4, T10]

- id: p64
  title: 最稳的起步方式——先裸跑再补短板
  type: principle
  source_chapter: 第3章 3.2.3
  source_quote: |
    "先让智能体裸跑一遍真实任务，观察哪里不对，再针对短板写技能，边用边改。就像你先让厨师自由发挥，
    看看做出来的菜哪里不合你的口味，然后针对那些问题改写菜谱。" (PDF p079)
  summary: |
    技能起步策略: 先无技能裸跑真实任务观察短板, 再针对短板写技能, 边用边改。避免一开始就写大而全
    的 SKILL.md。呼应第1章方式二 (先对话调试再固化)。
  tags: [iteration, startup, principle]
  task_ids: [T4, T6, T9]
```

## 第 4 部分 · 第4章 动手做 (p090-p114)

```yaml
- id: p65
  title: 去味儿提示词不管用的三原因
  type: rule
  source_chapter: 第4章 4.1.1
  source_quote: |
    "(1) 同质化污染: 所有人都在用同一套'去味儿提示词'……(2) 不可复用: 提示词是一次性的……(3) 缺乏
    正面锚点: 这也是最致命的一点——你只告诉了 AI'不要什么'，却从来没告诉它'到底要像谁'。" (PDF p091)
  summary: |
    "去 AI 味儿"提示词失效机理三条: ①同质化污染 (人人同套提示词→"AI 味儿 1.0"变"AI 味儿 2.0");
    ②不可复用 (换任务类型即被打回原形); ③缺乏正面锚点 (只说不要什么, 没说要像谁——最致命)。
    AI 味儿本质: 大模型输出全人类语料的"最大公约数" (标准工整无可指摘但无个性); 解法=提供"唯一解"
    式的正面样本 (口味小抄)。
  tags: [writing-style, ai-flavor, rule, diagnosis]
  task_ids: [T6]

- id: p66
  title: 写作风格技能四步循环法
  type: template
  source_chapter: 第4章 4.1.2
  source_quote: |
    "第一步: 分析写作特点……第二步: 用技能写文章……第三步: 审阅并手动修改……第四步: 分析差异，
    更新技能……每一次修改都是训练数据。" (PDF p093-p094)
  summary: |
    写作风格技能的标准工作流: ①把自己最满意的 3~5 篇原创文章 (必须自己写的非 AI 代写) 发给智能体,
    按四维度分析并创建技能 (标准提示词: "分析这几篇文章的写作风格，从以下四个维度总结我的写作
    特点: 用词偏好、句式习惯、结构特点、语气风格。然后帮我创建一个写作风格技能"); ②用技能写一篇
    文章; ③亲手逐句手动修改 (别在聊天框里让 AI 改——修改过程暴露真正在意的风格 DNA); ④把修改版
    与 AI 原文一起发回, 让智能体分析改动原因并更新进技能 (如"老兵"→"从业者"入禁止清单"拒绝
    军事化用语")。循环迭代, 每纠正一次手册精确一分。
  tags: [writing-style, workflow, template, iteration]
  task_ids: [T6]

- id: p67
  title: 写作特点分析四维度
  type: rule
  source_chapter: 第4章 4.1.2
  source_quote: |
    "用词偏好: 喜欢哪些词、不用哪些词，偏好口语表达还是书面表达。句式习惯: 长句多还是短句多，节奏
    快还是慢，爱不爱用排比。结构特点: 开头怎么引人入胜，中间怎么论证，结尾怎么收束。语气风格: 整体
    给人稳重、犀利、亲切还是幽默的感觉。" (PDF p093)
  summary: |
    写作风格的分析口径 (四个维度): 用词偏好 (选词/口语 vs 书面)、句式习惯 (长短句/节奏/排比)、
    结构特点 (开头引人/中间论证/结尾收束)、语气风格 (稳重/犀利/亲切/幽默)。此四维无须放进提示词,
    是理解自己写作特点的框架。
  tags: [writing-style, dimensions, rule]
  task_ids: [T6]

- id: p68
  title: 写作风格技能迭代里程碑
  type: calculation
  source_chapter: 第4章 4.1.2
  source_quote: |
    "第一次使用技能写作，你可能要修改一半以上的内容。这很正常。大概到第三次，内容的核心风格开始
    对味儿了。到了第五次，内容的大方向已经不需要动了……到第十次左右……AI 写的东西比你自己写的
    更贴合'你的风格'。" (PDF p094)
  summary: |
    写作风格技能的熟化曲线 (次数→修改量预期): 第 1 次=修改一半以上; 第 3 次=核心风格开始对味;
    第 5 次=大方向不用动只改个别用词; 第 10 次≈AI 执行得比本人更好 (人会手抖偏离习惯, AI 不会)。
    用于设定迭代预期, 判断技能是否按正常速度收敛。
  inputs: [迭代次数]
  formula: "1 次→改 >50%; 3 次→核心对味; 5 次→只改用词; 10 次→超越本人"
  output: [迭代进度是否正常的判定]
  missing_conditions: 里程碑为作者经验值, 因人/任务而异
  tags: [writing-style, iteration, milestone, calculation]
  task_ids: [T6, T9]

- id: p69
  title: 写作风格技能四段式结构模板
  type: template
  source_chapter: 第4章 4.1.3
  source_quote: |
    "第一部分: 角色定位——我是【你的身份]，写给【你的读者]看。口吻像【什么感觉]，不像【什么感觉]；
    第二部分: 风格要点 (3~5 条，每条带正反例)；第三部分: 禁止清单；第四部分: 参考资料 (可选，术语
    表+范文链接)。" (PDF p096-p097)
  summary: |
    写作风格技能 (writing-style) 的四段式工业级模板: ①角色定位 (我是谁/写给谁/口吻像什么不像
    什么——定写作方向); ②风格要点 (3~5 条核心原则, 每条配好的例子+不好的例子——大模型看例子
    比看规则学得快); ③禁止清单 (不想要的表达全列出, 越具体越好, 发现一个加一个; 分类组织如
    刻板开场白→删除/行业黑话→替换/公式化结尾→删除); ④参考资料 (术语对照表如 AI agent→智能体/
    prompt→提示词, 防乱翻译; 代表作品链接=告诉智能体"这就是我想要的味道")。重构指令: 把初版
    技能连同四段式模板发给智能体让其重排。
  tags: [writing-style, template, four-parts, skill-md]
  task_ids: [T6]

- id: p70
  title: 禁止清单长度与优先级规则
  type: rule
  source_chapter: 第4章 4.1.3
  source_quote: |
    "禁止清单中的内容可以跟风格要点重复，它的优先级高于风格要点。不过，禁止清单也别太长。规则越多
    越难遵守，甚至规则之间会'打架'……先放 10 条以内最核心的禁用项。用了几次之后，发现新问题再加。
    定期让智能体帮你归纳合并: '把这些禁用项总结成 3~5 条规律'。" (PDF p098-p099)
  summary: |
    禁止清单管理三规则: ①优先级高于风格要点 (可与风格要点重复, 冲突时禁止清单胜); ②先放 ≤10 条
    最核心禁用项, 用后渐增 (堆几十条会让智能体光顾着不犯错, 写东西束手束脚); ③定期让智能体归纳
    合并成 3~5 条规律 (大模型擅长找规律, 有规律就不需要长清单——规则越多越难遵守且规则间会打架)。
  tags: [writing-style, prohibition, length, rule]
  task_ids: [T6]

- id: p71
  title: 会议纪要技能写作原则与输出规范
  type: template
  source_chapter: 第4章 4.2.2
  source_quote: |
    "每个议题的讨论概括不超过 3 句话；结论用粗体，一眼能看到；待办事项必须有负责人和截止日期，缺失
    则标注【待确认】；人名保留原文，不翻译、不简写；保持客观，不加评价；不确定的信息标注【信息不
    完整】，不编造……保存为 meeting-minutes-{YYYY-MM-DD}-{会议主题}.md。" (PDF p100-p101)
  summary: |
    会议纪要技能 (meeting-minutes) 的规则集: 写作原则六条 (议题概括 ≤3 句/结论粗体/待办必有负责人
    与截止日期缺失标待确认/人名保留原文不翻译不简写/客观不加评价/不确定标信息不完整不编造)。
    输出模板结构: 会议概况 (主题/日期 YYYY-MM-DD/参会人从内容提取/记录人 AI 辅助+确认人审核)→
    议题 (标题+讨论要点 2~3 句+结论粗体)→待办事项表 (序号/事项/负责人/截止日期)→遗留问题。
    文件命名: meeting-minutes-{YYYY-MM-DD}-{会议主题}.md。模糊日期 (如"下周三") 保持原文不转换。
  tags: [meeting-minutes, template, rules, naming]
  task_ids: [T6]

- id: p72
  title: 约束型/模板型/流程型三种技能类型
  type: rule
  source_chapter: 第4章 4.3.5 (表 4-3)
  source_quote: |
    "约束型 (写作风格技能): 定义偏好和禁用项，约束输出质量——写作风格、代码规范、品牌人设；模板型
    (会议纪要技能): 固定输出格式，一步到位——周报、纪要、简历模板、合同范本；流程型 (文章配图
    技能): 流程多步，涉及调用外部工具——自动配图、PPT 生成、数据分析。" (PDF p110)
  summary: |
    技能设计三类型判定 (表 4-3): 约束型=管调性 (建立隐性准则, 不规定内容长相但规范语气人设过滤
    禁用项, 如全局滤镜可叠加在任何创作任务上); 模板型=管结构 (锁定显性框架, 语义归类填入预设
    固定板块, 输出框架运行前定型); 流程型=管工序 (拆解执行步骤规定先后, 特定环节调用外部工具;
    核心逻辑=分步执行+调用外部工具)。与第3章三种套路 (标准化输出/流程自动化/工具增强) 角度
    不同互为补充。大多数技能是混合型 (模板+约束, 流程+模板等), 起步偏一种后可叠加。
  tags: [skill-type, classification, rule, design]
  task_ids: [T6]

- id: p73
  title: 配图位置判定规则
  type: rule
  source_chapter: 第4章 4.3.2
  source_quote: |
    "适合配图的内容: 抽象概念需要可视化、流程/步骤需要图解、对比关系需要可视化、核心观点需要强化；
    不需要配图的内容: 代码示例、简单列表、已经很直观的描述。" (PDF p105)
  summary: |
    文章配图的位置判定四要三不要: 需要=抽象概念可视化/流程步骤图解/对比关系可视化/核心观点强化;
    不需要=代码示例/简单列表/已经很直观的描述 (不凑数)。数量原则: 宁可少而关键, 不要多而分散,
    默认每个重要主题 1 张, 只在确实需要辅助理解时添加。大图服务于内容, 避免为了配图而配图。
  tags: [illustration, placement, rule]
  task_ids: [T6]

- id: p74
  title: 文章配图五步工作流
  type: template
  source_chapter: 第4章 4.3.2 / 4.3.3
  source_quote: |
    "第一步，分析文章……第二步，选择风格……第三步，写提示词……第四步，生成图片……第五步，插入
    文章。" (PDF p105)
  summary: |
    文章配图技能 (article-illustrator) 五步模板: ①分析文章定配图位置 (按配图判定规则); ②选择统一
    风格 (科技感=AI/算法/数据, 手绘涂鸦=轻松思考类, 极简扁平=流程对比通用, 信息图表=数据流程
    对比; 同一篇文章内保持一致); ③生成配图计划 (每位置列: 插入位置/配图目的/视觉内容/文件名——
    两位编号+连字符+英文描述如 01-concept-comparison); ④生成图片 (提示词存 imgs/prompts/ 目录,
    调用图像工具, 失败自动重试一次, 存 imgs/ 目录); ⑤插入文章 (格式 ![简洁描述](imgs/01-文件
    名.png), 图片前后各留一个空行, alt 文本用中文简洁描述)。注意事项: 敏感人物用卡通形象替代。
  tags: [illustration, workflow, template, five-steps]
  task_ids: [T6]

- id: p75
  title: 生成文件命名与目录管理规则
  type: rule
  source_chapter: 第4章 4.3.2 (第四步)
  source_quote: |
    "一是把生成的图片统一存放到专属目录，这样后续插入文章时路径不会乱；二是给文件起个能看懂的名称，
    比如 01-concept-comparison.png，而不是一串随机字符，方便你日后查找和替换。" (PDF p105)
  summary: |
    技能产物文件管理两规则: ①生成物统一存放专属目录 (如 imgs/, 插入时路径不乱); ②文件名人类可读
    且可排序: 两位编号+连字符+英文描述 (01-concept-comparison), 不用随机字符, 便于查找替换和
    定位。配套目录结构: article-folder/{article.md, imgs/{prompts/, *.png}}。
  tags: [file-management, naming, rule]
  task_ids: [T6]

- id: p76
  title: 技能步骤设计——先列计划再动手 (对抗狗熊掰棒子)
  type: rule
  source_chapter: 第4章 4.3.3 (避坑)
  source_quote: |
    "大模型有个毛病——边做边想容易出现'狗熊掰棒子'的问题——做到后面就忘了前面的要求。所以我们在
    技能里专门加了一个'生成配图计划'的步骤，逼它在动手画图之前，先把所有图的位置、目的、文件名列
    成清单。这一步人脑不需要，但对 AI 来说，对于保证结果稳定很关键。" (PDF p108)
  summary: |
    SKILL.md 步骤设计规则: 人的任务拆解步骤与写进技能的执行步骤可以不同——前者为想清楚, 后者
    为让模型执行不出错。当任务多步且易忘时, 在动手步骤前插入"先生成计划清单"步骤 (列出全部
    位置/目的/文件名), 对抗大模型边做边忘的缺陷, 保证结果稳定。此步骤人不需要, AI 需要。
  tags: [skill-md, planning, anti-forgetting, rule]
  task_ids: [T6, T9]

- id: p77
  title: 技能迭代互动模式——人指挥智能体动手
  type: rule
  source_chapter: 第4章 4.4.1
  source_quote: |
    "你发现问题→你告诉智能体→智能体修改技能→你验证结果……你不需要自己去打开文件，找到对应位置，
    手动加规则。你只需要告诉智能体问题是什么，让它帮你改。尽量在使用技能的同一个对话里完成修改，
    这样智能体拥有最完整的上下文，修改效果最好。" (PDF p111-p112)
  summary: |
    技能迭代的职责与时机规则: 职责——人指挥 (发现并描述问题), 智能体动手 (改技能文件), 人不手动
    编辑文件; 时机——尽量在使用技能的同一对话内完成修改 (智能体拥有最完整上下文, 修改效果最好)。
    示例指令: "代码块后面不需要配图。更新文章配图技能，加上这条规则。"
  tags: [iteration, delegation, rule]
  task_ids: [T9]

- id: p78
  title: 改技能两大原则
  type: principle
  source_chapter: 第4章 4.4.1
  source_quote: |
    "一次别改太多 (控制变量，改多少)……解释原因比堆规则有效 (对齐逻辑，怎么改)……一句话总结: 底线
    用规则，偏好加解释。" (PDF p112)
  summary: |
    技能修改两原则: ①一次只改一个——发现三个问题也要忍住, 每次改完先验证确认再改下一个 (与调
    代码 bug 同理, 改多了无法定位哪条新规则引发冲突); ②解释原因优于堆硬规则——"代码块是精确
    信息，插图会打断阅读节奏"优于"绝对不要在代码块后面插图!" (智能体理解原因后能举一反三;
    解释应简练, 过度冗长会稀释核心指令权重)。例外: 确实不能违反的 (如"人名保留英文原文") 保留
    硬性约束。总纲: 底线用规则, 偏好加解释。
  tags: [iteration, principle, rules-vs-reasons]
  task_ids: [T9]

- id: p79
  title: 三步验证法
  type: checklist
  source_chapter: 第4章 4.4.2 (表 4-4)
  source_quote: |
    "第一步: 触发测试，该来的来吗? 写 5 条'应该触发'的说法，3 条'不应该触发'的说法……第二步: 功能
    测试，输出稳不稳? 同一个输入跑 3 遍……第三步: 对比测试，比没技能好多少? 同一个任务，有技能跑
    一遍，没技能跑一遍。对比交互轮数、出错次数、输出质量。如果差别不大，说明技能还不够好。" (PDF p112-p113)
  summary: |
    技能改完后的标准验证清单: ①触发测试——写 5 条应触发+3 条不应触发的说法逐条测 (技巧: 直接问
    智能体"你什么时候会用这个技能?"看回答与预期是否一致); ②功能测试——同一输入跑 3 遍, 看结构/
    关键信息/核心逻辑是否稳定 (模型输出有随机性, 不要求完全一致, 结构与关键信息稳定即可; 重点:
    格式统一/关键信息无遗漏/无编造); ③对比测试——同任务有技能 vs 无技能各跑一遍, 对比交互轮数/
    出错次数/输出质量, 差别不大=技能不够好需继续改。
  tags: [testing, checklist, three-step, validation]
  task_ids: [T9, T10]

- id: p80
  title: 改技能比改软件快三原因
  type: principle
  source_chapter: 第4章 4.4.3
  source_quote: |
    "智能体既可以是执行者，也可以是修复者……智能体拥有完整的上下文……文本配置天然好改。" (PDF p113-p114)
  summary: |
    技能迭代效率优势的结构性三因: ①执行者即修复者 (刚执行完整个流程, 在现场不需复现问题, 基于
    当前上下文锁定哪步出错当场改); ②完整上下文 (输入输出中间过程全可见, 不需写 bug 报告和截图;
    前提: 历史对话未超出上下文窗口词元上限); ③文本配置天然好改 (Markdown/纯文本, 加规则改步骤
    删段落几秒完成, 不需重新编译部署审批)。
  tags: [iteration, advantage, principle]
  task_ids: [T9]

- id: p81
  title: 投喂文章前删除敏感信息
  type: rule
  source_chapter: 第4章 4.1.2 (隐私提醒)
  source_quote: |
    "给智能体投喂文章之前，记得删除其中的敏感信息 (真实姓名、公司内部数据、客户信息等)。写作特点
    分析只需要你的表达习惯，不需要个人信息。" (PDF p093)
  summary: |
    样本投喂的隐私红线: 分析用途只需表达习惯, 个人信息 (真实姓名/公司内部数据/客户信息) 投喂前
    必须删除。是安全红线清单"默认不看"在样本准备环节的具体化。
  tags: [privacy, security, rule]
  task_ids: [T6]

- id: p82
  title: 多试试智能体的能力边界
  type: principle
  source_chapter: 第4章 4.3.2 (提示)
  source_quote: |
    "结果智能体自己就把图片放到了正确的位置，还自动加上了图片描述。这也提醒我们: 多试试智能体的
    能力边界。随着新模型的发布，很多以前做不到的事情现在已经能做了。" (PDF p106)
  summary: |
    技能写作的节俭原则: 指令可以先写得简略 (如只写"将生成的图片插入文章对应位置"), 智能体往往
    能自行完成超预期细节; 试过能力边界后再决定哪些步骤需要写细。模型能力随版本演进, 以前做不到
    的现在可能做得到——规则不应写死在过低的能力假设上。
  tags: [capability, minimal-instruction, principle]
  task_ids: [T6]
```

## 第 5 部分 · 第5章 组合用 (p115-p145)

```yaml
- id: p83
  title: 别做万能技能——三痛点
  type: rule
  source_chapter: 第5章 开篇
  source_quote: |
    "好用的能力被'锁'在了一个技能里……中间环节缺失你的把关……出了问题不知道找谁……三个痛点指向
    了同一个方向: 让不同的技能配合起来。一个技能只做一件事。" (PDF p115-p116)
  summary: |
    用一个无所不包的技能解决所有问题的三重代价: ①好用的能力被锁死 (如写作风格只在写文章场景用,
    会议纪要/周报/邮件用不上; 类似逻辑写好几遍, 改进得改好几处); ②中间环节缺失人的把关 (从素材
    一口气到成稿无暂停无确认, 方向跑偏全白费——失去掌控权); ③出问题不知道找谁 (只看到最终结果,
    中间过程全在黑箱)。结论: 一个技能只做一件事, 复杂任务让多技能打配合 (Anthropic 与 OpenAI
    文档共识: 别写"万能"技能)。
  tags: [anti-pattern, decomposition, rule, single-responsibility]
  task_ids: [T7]

- id: p84
  title: 技能该不该独立拆分的两问判定
  type: rule
  source_chapter: 第5章 5.1.1
  source_quote: |
    "这个技能的输出，是不是一个完整的、有独立价值的交付物? '分析报告'是一个完整的交付物，'写了一
    半的分析报告'不是。这个技能中的任何一个步骤，会不会在别的场景下被单独使用?" (PDF p117)
  summary: |
    技能拆分判定两问: ①输出是否为完整、有独立价值的交付物 (是→可拆; "写了一半的分析报告"不是);
    ②任一步骤是否会在别的场景被单独使用 (如讨论分析可服务会议纪要/项目复盘/客户访谈提炼→该独立)。
    拆分附加好处: 省上下文空间 (用到才加载)、出错好排查 (每步有独立输出)、改动不牵连 (各有独立
    文件)。核心理由: 把可复用的能力独立出来统一维护 (万能高汤别锁在炖排骨菜谱里)。
  tags: [decomposition, decision, rule, reuse]
  task_ids: [T7]

- id: p85
  title: 文件保存两条规矩
  type: rule
  source_chapter: 第5章 5.1.2
  source_quote: |
    "第一条: 产出文件和输入文件放同一个目录。这样一个项目的所有中间产物聚在一起，不会散落各处……
    第二条: 已有同名文件时，先备份再覆盖……加一句备份指令，成本为零。" (PDF p119)
  summary: |
    工作流技能输出文件的两条硬规矩 (贯穿第5章所有技能模板): ①产出文件与输入文件放同一目录 (项目
    中间产物聚合, 一眼看清工作流脉络: analysis.md/outline-a.md/draft-outline-a.md/final.md);
    ②已有同名文件先备份再覆盖 (备份名如 discussion-analysis-backup-20260315.md), 防重跑覆盖
    上次成果, 成本为零。
  tags: [file-management, backup, rule]
  task_ids: [T7]

- id: p86
  title: 讨论分析技能五维度提取框架
  type: template
  source_chapter: 第5章 5.1.2
  source_quote: |
    "1.关键决定 (谁提议、谁支持、谁反对、谁保留意见)；2.待办事项 (每条必须包含: 事项、负责人、
    截止日期，没提到的标注【待确认】)；3.争议点 (记录各方立场)；4.背景信息；5.过滤 (闲聊、重复
    发言、跑题内容不记录)。" (PDF p118)
  summary: |
    discussion-analyzer 技能的分析框架: 从会议转录稿/笔记/复盘记录/访谈笔记按五维度逐段提取:
    关键决定 (明确共识+标注提议/支持/反对/保留者)、待办事项 (事项+负责人+截止日期三件套, 缺期
    标待确认)、争议点 (有分歧无结论+各方立场)、背景信息 (提到但无需行动, 帮助理解上下文)、过滤
    (闲聊/重复/跑题不记录)。输出按五部分存 discussion-analysis.md。适用动态交流类素材; 静态
    资料 (论文/报告) 需另配素材分析技能 (提纯逻辑不同: 论点/论据/结论 vs 共识/待办)。
  tags: [analysis, template, five-dimensions, meeting]
  task_ids: [T7]

- id: p87
  title: 串联/并联/循环三组合方式选型
  type: rule
  source_chapter: 第5章 5.2 (表 5-1)
  source_quote: |
    "串联 (先后做): 有明确先后顺序；并联 (同时做): 需要探索多个方向或者多个备选方案；循环 (打回
    重做): 需要解决单次生成质量不高的问题。" (PDF p123)
  summary: |
    技能组合三方式选型规则 (表 5-1): 串联=A 的输出是 B 的输入, 流水线前后工位, 中间可检查半成品;
    适用有明确先后顺序 (分析→大纲→初稿→润色)。并联=基于同一素材多技能 (或同技能不同方向) 同时
    开工, 从多结果中挑选; 适用需探索多方向/多备选; 好处是速度快选择多, 避免一条路死磕; 真正"同时"
    需子智能体 (单智能体一个上下文硬塞会互相干扰)。循环=B 处理完输出成品+报告, 你看报告发现 B
    解决不了的问题 (如论据站不住/结构要大改), 带着报告打回 A 针对性重做; 适用单次生成质量不高;
    好处是质量逐轮提升。实际项目三种经常混用。
  tags: [workflow, selection, rule, serial-parallel-loop]
  task_ids: [T7]

- id: p88
  title: 循环触发者是人不是技能
  type: rule
  source_chapter: 第5章 5.2.3
  source_quote: |
    "注意，循环的触发者是你，不是润色技能。润色技能只管自己的一件事——润色文章并输出报告，它不越权
    替你判断'要不要打回'。这和前面大纲那一步的人工检查点是一个道理: 让技能各做各的事，让人来做
    决策。" (PDF p122)
  summary: |
    循环的职责边界规则: 润色技能只输出终稿+报告, 不越权判断要不要打回; 打回决策由人做。升级路径
    (工业级全自动循环): 拆出独立质检技能 (只列问题不动手改), 由它自动判定达标与否, 不达标自动
    打回写作技能; 代价是节点多、搭建调试成本高, 适合企业级内容审核等对质量有硬性标准的场景。日常
    方案: 润色技能同时输出终稿和报告, 人触发循环。任务极复杂、质量要求极高时再毫不犹豫拆质检技能。
  tags: [loop, responsibility, rule, automation-level]
  task_ids: [T7]

- id: p89
  title: 导演口令模板——说清顺序/中间产物/暂停点
  type: template
  source_chapter: 第5章 5.2.5
  source_quote: |
    "你就像导演指挥演员走位一样，把每一步的顺序、中间产物和暂停点说清楚就行……口令的关键是说清楚
    中间产物和暂停点。你不需要一开始就写得很精确，先说个大概方向，智能体会追问细节。" (PDF p123-p125)
  summary: |
    指挥智能体执行工作流的口令三要素: 步骤顺序、中间产物 (文件名)、暂停点 (人工检查位置)。示例:
    串联口令 "先用 discussion-analyzer 读取转录稿，输出到 discussion-analysis.md。分析完暂停，
    把'待办事项'列给我确认。确认后再用 meeting-minutes 读取 discussion-analysis.md，按模板生成
    会议纪要并保存"; 循环口令 "把 polish-report.md 交给写作技能，按报告中的问题重写 draft.md，
    然后再跑一次润色"。写法: 不必一开始精确, 说大概方向智能体会追问。
  tags: [directive, template, workflow, checkpoint]
  task_ids: [T7]

- id: p90
  title: 并联口令必须限制子智能体返回内容
  type: rule
  source_chapter: 第5章 5.2.5
  source_quote: |
    "并联口令最后那句'你只给我三份文件的文件路径和每份文件的一句话摘要'，这不是客气，而是在控制主
    上下文空间。如果不加这句，子智能体默认会把三篇草稿的完整内容全返回给主智能体，可能导致上下文
    窗口一下子就塞满了。" (PDF p124)
  summary: |
    并联口令的硬性收尾规则: 要求子智能体"只返回文件路径和一句话摘要", 草稿全文留在文件里, 想看哪篇
    单独去读。不加此句, 子智能体默认返回完整内容, 多篇长文会瞬间塞满主上下文窗口 (作者踩坑实录:
    两篇三千字草稿直接返回导致上下文吃紧)。
  tags: [parallel, context-control, rule, sub-agent]
  task_ids: [T7]

- id: p91
  title: 技能间传数据三方式
  type: rule
  source_chapter: 第5章 5.2.5
  source_quote: |
    "文件路径: 告诉 A 把文件写到哪个目录，B 去这个目录读取，大块数据一般用这种方式。上下文共享:
    在同一对话里，后面直接用前面的输出，这种方式适合短对话。格式约定: A 输出 outline-x.md，B
    读取 outline-x.md，名字对上就能自动衔接。这三种方式经常混用。" (PDF p125)
  summary: |
    技能间数据传递三通道及适用: ①文件路径 (大块数据, 串联标准方式); ②上下文共享 (同一对话内后面
    直接用前面输出, 适合短对话); ③格式约定 (输出/输入文件名对上即自动衔接)。三种经常混用。
  tags: [data-transfer, workflow, rule]
  task_ids: [T7]

- id: p92
  title: 子智能体三个关键特性
  type: rule
  source_chapter: 第5章 5.3.1
  source_quote: |
    "独立上下文……过程隔离……同时开工。子智能体执行任务过程中的所有工具调用、中间结果、思考过程，
    全部留在自己的上下文里。主智能体可以只接收子智能体的最终结果的摘要或文件路径 (需在指令中明确
    要求)。" (PDF p126)
  summary: |
    子智能体特性口径: 主智能体派出的专项助手, 拥独立上下文+自己的系统提示词+可限定工具。三特性:
    ①独立上下文 (对话从零开始, 不知主智能体之前聊了什么——优势是不被无关信息干扰, 限制是需要的
    信息必须显式传入); ②过程隔离 (工具调用/中间结果/思考全留自己上下文, 主智能体只收摘要或文件
    路径——上下文窗口快满时比清空更优雅的解法); ③同时开工 (并联的实现基础)。Claude Code 触发
    方式: 自动委派 (Agent 工具, 内置 Explore/Plan/general-purpose) 或显式点名 (@名称)。
  tags: [sub-agent, characteristics, rule]
  task_ids: [T7]

- id: p93
  title: 给子智能体传信息两路径——提示词传决策, 文件传数据
  type: rule
  source_chapter: 第5章 5.3.2 (表 5-2)
  source_quote: |
    "路径一: 在任务描述里直接写……适合传方向性的指令、少量关键信息和约束条件，不适合传大段原始素材。
    路径二: 传文件路径，让子智能体自己去读……最佳实践: 提示词传'决策和方向'，文件传'数据和内容'。"
    (PDF p128-p129)
  summary: |
    子智能体信息传递两路径 (表 5-2): ①任务描述直写——传方向/少量关键信息/约束; 优点立即可用不依赖
    文件, 缺点同时挤占主与子的上下文 (几千字素材塞这里会挤爆主上下文且派工指令臃肿); ②传文件
    路径——传大段素材/分析报告/原始数据; 优点大块数据绕过主智能体保护主上下文+磁盘持久多子共享,
    缺点子智能体需有文件读取权限。总纲: 提示词传决策和方向, 文件传数据和内容。
  tags: [sub-agent, information-transfer, rule, best-practice]
  task_ids: [T7]

- id: p94
  title: 子智能体任务描述四要素
  type: template
  source_chapter: 第5章 5.3.2 (表 5-3)
  source_quote: |
    "目标: 交付物是什么 (文件名/格式)，如输出 draft-a.md，Markdown 格式；约束: 必须遵循的风格
    (可以包含禁止清单)；输入: 要读取哪些文件；验收: 交付前自检 3 条——①字数>2000，②引用了素材中
    的数据，③保存成功。" (PDF p130)
  summary: |
    子智能体派工单 (任务描述) 四要素模板: ①目标 (交付物+文件名+格式); ②约束 (风格+禁止清单, 如
    "加载 writing-style 技能，禁止使用'综上所述'""只审查，不修改"——后者还对应工具权限控制);
    ③输入 (要读取的文件清单); ④验收 (交付前自检条目, 通常 3 条硬性指标)。反例 "帮我写一篇文章"
    (子智能体只能猜)。注意: 大多数人第一次会漏写"验收"——没有自检条件, 子智能体不知道自己做得
    够不够好。四要素齐全则不需追问即可开工。
  tags: [sub-agent, task-description, template, four-elements]
  task_ids: [T7]

- id: p95
  title: 子智能体两大限制与使用底线
  type: rule
  source_chapter: 第5章 5.3.2
  source_quote: |
    "信息在交接时会丢失……子智能体之间信息隔离……它们之间不能直接通信，必须通过主智能体中转，或者
    通过文件系统间接共享。简单规则: 一个上下文能搞定的事，别派子智能体。拆分带来隔离优势，也带来
    信息传递成本。" (PDF p131)
  summary: |
    子智能体两限制: ①交接信息丢失 (主对话中的偏好/共识/迭代经验不在子上下文, 重要信息须显式写入
    任务描述或存文件); ②子间信息隔离 (A 的发现 B 不自动知道, 须经主智能体中转或文件系统间接
    共享)。使用底线: 一个上下文能搞定的事别派子智能体。
  tags: [sub-agent, limitation, rule]
  task_ids: [T7]

- id: p96
  title: 技能 vs 子智能体选择规则
  type: rule
  source_chapter: 第5章 5.3.3 (表 5-4)
  source_quote: |
    "一个简单的判断标准: 对于复杂任务拆出来的子任务，你需不需要了解其执行的中间过程? 如果只要结果、
    不看过程，就用子智能体。" (PDF p132)
  summary: |
    技能/子智能体选型 (表 5-4): 技能=主智能体学会新能力, 共用主上下文, 中间过程全在主上下文,
    信息天然互通——适合轻任务、需要看过程 (如会议纪要分析); 子智能体=派独立助手, 独立上下文,
    过程留在子端只返回结果, 信息需任务描述或文件交接——适合重任务、多路并行、只要结果 (如三千字
    文章多轮思考修改, 过程产物上万字)。判断标准: 子任务需不需要了解中间过程。
  tags: [selection, skill-vs-subagent, rule]
  task_ids: [T7]

- id: p97
  title: 子智能体 vs 智能体团队选择
  type: rule
  source_chapter: 第5章 5.3.3
  source_quote: |
    "问一个问题: 子任务之间需要互相通信吗? 需要——智能体团队，不需要——子智能体。子智能体方案简单
    又省资源。" (PDF p133)
  summary: |
    多执行体选型一问: 子任务间需要互相通信吗? 需要→智能体团队 (成员直接发消息共享任务列表, 不需
    主智能体当传话筒, 适合工程开发等多角色紧密协作; 多数平台仍实验性功能); 不需要→子智能体
    (简单省资源, 写作场景够用)。
  tags: [selection, agent-team, rule]
  task_ids: [T7]

- id: p98
  title: 大纲技能多方案规则与人工检查点
  type: rule
  source_chapter: 第5章 5.4.2
  source_quote: |
    "生成三到五个差异化大纲方案……至少有一个方案采用故事驱动策略……生成完毕后，列出方案摘要，等待
    用户选择。注意最后一句中的'等待用户选择'，这是一个人工检查点，工作流在这里暂停，由你来拍板。
    并不是所有步骤都要自动化。" (PDF p136-p137)
  summary: |
    大纲技能 (outliner) 输出规则: 生成 3~5 个差异化方案 (每方案: 明确切入角度不能只换标题/标注
    叙事策略——故事驱动/观点先行/对比论证/教程式/各部分标题+一两句概要/预估字数; 至少一个故事
    驱动), 存 outline-a.md 起, 生成后列摘要"等待用户选择"。原则: 不是所有步骤都要自动化——
    你挑方向比智能体替你选好得多。
  tags: [outline, human-checkpoint, rule, automation-boundary]
  task_ids: [T7]

- id: p99
  title: 写作技能两关键设计——加载约束+验收自检
  type: rule
  source_chapter: 第5章 5.4.3
  source_quote: |
    "需要加载写作风格技能。在技能里写一句'加载 writing-style 技能作为风格约束'……需要内置验收规则。
    完稿后让智能体从几个硬性指标 (字数是否在范围内、是否引用了素材中的关键数据、文件是否保存成功)
    做一次基础自检。" (PDF p137)
  summary: |
    流程型技能的两个标准配置: ①风格约束引用 ("加载 writing-style 技能作为风格约束"——另一套规则
    文件作为当前全局约束; 加载与串联不同, 同时生效不分先后); ②验收自检 (交付前"出厂检验": 字数
    范围/关键数据引用/保存成功等硬性指标, 不达标自行修正再交付)。边界: 自检查的是交付物完整性,
    不审文笔——文笔归下一环节润色技能。与任务描述四要素的"验收"同一概念。配套写作纪律: 严格按
    大纲展开 (大纲没提的不写)、不确定细节标【待确认】、不编造人名数据引用。
  tags: [writer, acceptance, style-loading, rule]
  task_ids: [T7]

- id: p100
  title: 润色技能三步流程——诊断/修改/终检
  type: template
  source_chapter: 第5章 5.4.4
  source_quote: |
    "第一步: 诊断。站在目标读者的角度通读全文，列出问题清单: 哪里读不懂、哪里太啰嗦、哪里逻辑断裂、
    哪里有 AI 味儿。第二步: 修改。按问题清单逐项修改。每处修改标注原因。第三步: 终检。加载
    writing-style 技能，检查是否符合既定的写作风格。" (PDF p138-p139)
  summary: |
    article-polish 技能流程模板: ①诊断 (目标读者视角通读列问题清单: 读不懂/太啰嗦/逻辑断裂/
    AI 味儿); ②修改 (按清单逐项改, 每处标注原因); ③终检 (加载 writing-style 技能核对风格,
    不符合逐一修改)。输出双文件: polish-report.md (改了什么为什么改) + final.md。要点: 终检
    加载风格约束保证润色只改逻辑语病, 不越俎代庖改掉语言风格 (作者踩坑: 未加载时润色技能改了
    他的风格)。
  tags: [polish, template, three-steps, style-guard]
  task_ids: [T7]

- id: p101
  title: 技能互调——写死名字还是描述能力
  type: rule
  source_chapter: 第5章 5.4.4 (避坑)
  source_quote: |
    "问自己一个问题: 如果用户把目标技能换成同类的另一个，我的技能还能正常工作吗? 能——描述能力；
    不能——写死名字。在大多数情况下，我们倾向于通过描述能力实现技能互调，只有你明确控制整条链路、
    强依赖特定行为时才写死名字。" (PDF p139)
  summary: |
    技能引用方式判定一问: 换成同类另一个目标技能还能正常工作吗? 能→描述能力 (如配图技能写"调用
    图像生成工具", 不关心具体工具能出图就行); 不能→写死名字 (如润色技能写死 writing-style,
    依赖其具体风格要点与禁止清单)。默认倾向描述能力 (松耦合), 仅在明确控制整条链路、强依赖特定
    行为时写死名字。
  tags: [coupling, reference, rule, skill-interop]
  task_ids: [T7]

- id: p102
  title: 工作流渐进搭建法——最小可用版起步
  type: principle
  source_chapter: 第5章 5.5.1
  source_quote: |
    "先跑通两个技能串联的最小可用版写作工作流。如果素材分析技能+写作技能的效果已经让你很满意，再
    考虑加别的技能。总之，不着急加新技能，等哪个环节成了瓶颈，再有针对性地加入技能。" (PDF p142)
  summary: |
    工作流搭建节奏原则 (作者四周路径): 第 1 周最小可用版 (素材分析+写作两技能串联)→第 2 周加大纲
    +写作风格→第 3 周加润色→第 4 周加配图+并行子智能体。规则: 加一个跑通再下一个; 不提前加技能,
    等环节成瓶颈再有针对性加入。反例教训: 一口气写好五个技能再跑, 出问题完全不知道哪一步造成。
  tags: [workflow, incremental, principle, mvp]
  task_ids: [T7, T8]

- id: p103
  title: 体力活交出去, 脑力活自己干
  type: principle
  source_chapter: 第5章 5.5.2 (表 5-5)
  source_quote: |
    "省下来的不是思考时间，是体力活——读原文、写初稿、逐段改措辞、找配图，这些重复劳动全交给了智能体。
    留在我手里的是定选题、判断方向和终审把关，这些才是一篇文章真正关键的部分。" (PDF p142)
  summary: |
    人机分工总原则 (表 5-5 内容导演工作台分工): 人管脑力活 (选题/看分析确认方向/选大纲方案/挑
    更好版本/看润色报告决定是否重写/终审微调), 智能体管体力活 (获取翻译/深度分析/生成方案/并行
    写作/诊断修改终检/全自动配图)。效果口径: 一篇文章从三四小时缩短到四十分钟左右。
  tags: [division, human-ai, principle]
  task_ids: [T7]

- id: p104
  title: 文件就是日志
  type: rule
  source_chapter: 第5章 5.5.3 / 表 5-6
  source_quote: |
    "文件就是日志: 每步产出一个文件，随时可以回查……每一步的产出都是一个文件，草稿质量不行? 对比
    draft-outline-a.md 和 analysis.md，就能判断是写作环节的问题还是分析环节的问题。" (PDF p144-p145)
  summary: |
    工作流可追溯性规则: 每步产出一个文件, 形成完整留痕 (标准目录: posts/日期/主题/下 source.md/
    analysis.md/outline-a.md/outline-b.md/draft-outline-a.md/final.md/imgs/)。排障用法:
    对比相邻两步文件即可定位问题环节 (草稿差→对比 draft 与 analysis 判断是写作问题还是分析
    问题)。
  tags: [traceability, logging, rule, debugging]
  task_ids: [T7, T9]

- id: p105
  title: 组合技能最佳实践七条
  type: checklist
  source_chapter: 第5章 表 5-6
  source_quote: |
    "一个技能做一件事: 拆开好调试、好复用、好维护；串联用文件传递: A 写文件，B 读文件，传路径不传
    内容；并联用子智能体: 子智能体各做各的，互不干扰；提示词传'决策和方向'，文件传'数据和内容'；
    约束型技能单独管理: 写作风格技能不在工作流上，但约束多个环节；文件就是日志: 每步产出一个文件，
    随时可以回查；组合从两个开始: 别想一步到位，使用过程中不够了再加。" (PDF p145)
  summary: |
    多技能组合的最佳实践总表 (表 5-6 七条): 单一职责/串联文件传递/子智能体支撑并联/信息传递
    分工 (提示词传决策方向, 文件传数据内容)/约束型技能单独管理 (不在流程主线上但约束多个环节)/
    文件即日志/渐进组合 (从两个开始, 不够再加)。
  tags: [best-practice, checklist, workflow]
  task_ids: [T7]

- id: p106
  title: 写作工作流三坑教训
  type: checklist
  source_chapter: 第5章 5.5.3
  source_quote: |
    "一开始就想搭完整版……后来改成'加一个，跑通'，每次只加一个技能，确认没问题再加下一个。子智能体
    返回了全文……后来我在口令里加了'只返回文件路径和一句话摘要'，问题解决。润色技能改了我的风格……
    加载写作风格技能之后，它才学会只改问题、不改风格。" (PDF p143)
  summary: |
    搭工作流三大坑及修法: ①一口气搭完整版→排障无从下手; 修法: 加一个跑通 (与 p102 呼应);
    ②子智能体返回全文→上下文吃紧; 修法: 口令加"只返回文件路径和一句话摘要" (与 p90 呼应);
    ③润色技能改掉个人风格 (只知"改得更好"不知你的"好"是什么); 修法: 润色技能加载 writing-style
    技能; 推论: 写作风格技能要独立管理, 不属于任何环节但用得最多。
  tags: [pitfall, lesson, checklist, workflow]
  task_ids: [T7, T9]
```

## 第 6 部分 · 第6章 工程化 (p146-p170)

```yaml
- id: p107
  title: 自用技能与交付技能要求不同
  type: principle
  source_chapter: 第6章 开篇
  source_quote: |
    "给自己用的技能……和给别人用的技能……要求完全不一样。给自己用，基于你的大量使用经验，你知道
    该跟智能体说什么、该给什么格式的文件、要绕开哪些坑; 给别人用，这些隐含假设大部分不成立。"
    (PDF p146-p147)
  summary: |
    技能受众分级原则: 自定义技能建立在大量隐含假设上 (用户知道说什么/给什么格式/绕开哪些坑),
    交付他人时假设大部分不成立。三类典型断供: 多语种/多样化触发需求未覆盖 (只测过英翻中)、私有
    环境配置未转公开通用约束 (自己有 Gemini Key 别人没有)、异常输入无容错 (只传过 Markdown,
    别人传 PDF 流程卡死)。这是引入五阶段工程流程的动因。
  tags: [audience, assumption, principle, engineering]
  task_ids: [T8]

- id: p108
  title: 技能开发五阶段流程
  type: template
  source_chapter: 第6章 开篇 (表 6-1)
  source_quote: |
    "需求分析: 想清楚技能解决什么问题、给谁用；设计: 定流程、定规则、防踩坑；实现: 写 SKILL.md，
    让智能体帮你创建；测试: 验证触发、输出质量、对比效果；上线与发布: 安全检查、团队分享、发布到
    社区。" (PDF p147)
  summary: |
    软件工程五阶段到技能开发的映射 (表 6-1): 需求分析 (问题+用户)→设计 (流程+规则+防坑)→实现
    (写 SKILL.md 人机协作)→测试 (触发/输出质量/对比)→上线与发布 (安全检查/团队分享/社区发布)。
    朴素逻辑: 想清楚→规划→动手→检查→交付。前 5 章凭直觉做过前四件, 本章把直觉变习惯并补上
    最后一环。
  tags: [engineering, five-stages, template, lifecycle]
  task_ids: [T8]

- id: p109
  title: 好技能从真实痛点长出来
  type: principle
  source_chapter: 第6章 6.1.1
  source_quote: |
    "一个技能的诞生通常会经历以下过程: 反复手动做一件事→发现每次都在重复相同的步骤→尝试用提示词
    固定下来→发现提示词的局限→封装成技能。所以前言里那条贯穿全书的建议……先用提示词解决问题，
    反复踩坑后再封装成技能。" (PDF p148)
  summary: |
    技能诞生路径 (每级由实际痛点驱动): 反复手动做→发现重复步骤→提示词固定→发现提示词局限→封装
    成技能。配套判断框架回查 3.2.1 三问 (频率/一致性/成熟度)。反面: 没想清楚给谁用、会怎么用,
    需求错了后面写得再好也是错误方向上努力。
  tags: [origin, pain-point, principle, evolution]
  task_ids: [T4, T8]

- id: p110
  title: 技能需求卡六问
  type: template
  source_chapter: 第6章 6.1.2
  source_quote: |
    "花 5 分钟填一张技能需求卡，先回答 6 个问题……这 6 个问题的答案，基本就是小红书信息图技能的
    SKILL.md 的骨架了。就像盖房子之前先画个草图。" (PDF p149)
  summary: |
    5 分钟需求定义模板 (六问): ①问题 (技能解决什么, 如"把文章自动拆分为小红书风格的系列信息图");
    ②场景 (用户怎么说触发, 如"帮我做一组小红书图片"); ③输入 (Markdown 文件或粘贴); ④输出
    (每张图的大纲文件+图片文件); ⑤规则 (竖版 3:4/卡通手绘风/每张只传达一个核心信息); ⑥禁止
    清单 (不能用写实风格/不能跳过大纲确认直接生成)。六答案即 SKILL.md 骨架。配套: 需求不需要
    完美——先写初版在使用中迭代 (小红书技能第一版只有一种视觉风格, 两周后才发展出多风格组合)。
  tags: [requirements, template, six-questions]
  task_ids: [T8]

- id: p111
  title: 设计四招——踩坑点/可容错/可扩展/跨对话记忆
  type: principle
  source_chapter: 第6章 6.2
  source_quote: |
    "踩坑点: 把那些事先想不到、用多了才暴露出来的教训，作为专门的补充写进文件。可容错: 假定一定会
    遇到意外，给智能体预留好开头检查、人工确认和中间结果存盘的应急方案。可扩展: 让技能支持组合或
    外挂配置……跨对话记忆: 单独维护一个记录文件……视角从过去到未来。" (PDF p150)
  summary: |
    技能设计四技巧的时间维度框架: 踩坑点=记住过去的教训; 可容错=挡住当下的意外; 可扩展=适应未来
    的变化; 跨对话记忆=长期积累。针对"用着用着才暴露"的问题 (第一版挺好, 用久了出毛病/改一处
    别处坏/加功能要大改)。
  tags: [design, four-techniques, principle]
  task_ids: [T8]

- id: p112
  title: 踩坑点规则——SKILL.md 信息密度最高的部分
  type: rule
  source_chapter: 第6章 6.2.1
  source_quote: |
    "Anthropic 内部几百个技能的实践表明，一个技能里信息密度最高的部分，往往不是流程说明，而是踩坑点
    (gotchas)——记录智能体在使用这个技能时反复犯的错……建议你在每个技能的 SKILL.md 里预留一个
    '踩坑点'的部分。第一版哪怕是空的也没关系，后面用的时候发现一个加一个。" (PDF p150-p151)
  summary: |
    踩坑点管理规则: 每个 SKILL.md 预留"踩坑点"节, 初版可为空, 发现一个加一个 (如"生成图片容易
    忽略宽高比, 每次生成前重新读取尺寸参数""中文标点英文标点混用, 统一中文全角""智能体不会自动
    发现外部文件——调用了 references/ 下的文件必须明确指令先读取")。与禁止清单的区别: 时间线
    (禁止清单=事前设计的硬性底线, 管"不许做什么"; 踩坑点=事后暴露的意外盲区, 管"容易在哪里栽
    跟头"), 两者并行不悖共同决定行为边界。
  tags: [gotchas, design, rule, anthropic-practice]
  task_ids: [T8]

- id: p113
  title: 可容错设计三方面
  type: checklist
  source_chapter: 第6章 6.2.2
  source_quote: |
    "开头检查输入……文件是不是空的? 格式对不对? 内容是不是太长了?……关键步骤人工确认……中间结果
    随手存文件。" (PDF p152-p153)
  summary: |
    可容错三件套: ①开头检查输入 (无内容询问用户/内容过短提醒/格式不在支持列表提醒转换 (如上传
    PDF 但只支持 Markdown)/内容超长建议先指定重点); ②关键步骤人工确认 (容易走偏处停下等确认,
    如信息图技能分析完内容先确认再生成, 防方向不对图片全白费); ③中间结果随手存文件 (图片生成
    失败前面提示词文件还在可重跑; 翻译中断已译段落存文件可续译)。前提铁律: 永远不要假设用户会按
    你期望的方式使用产品。
  tags: [fault-tolerance, checklist, design]
  task_ids: [T8]

- id: p114
  title: 可扩展设计——开闭原则与维度组合
  type: rule
  source_chapter: 第6章 6.2.3
  source_quote: |
    "对扩展开放，对修改关闭……把'稳定的流程'和'变化的细节'分开……总共只维护 32 个选项，排列组合
    却能产生 18900 种变体。新增一个维度值，自动适配所有其他维度，扩展成本极低。这个思路——用维度
    组合代替穷举——特别适合'个性化定制'类的技能场景。" (PDF p153-p154)
  summary: |
    可扩展设计两法: ①维度组合代替穷举 (封面图技能案例: 固定风格列不完, 拆成六维度——构图 6 值/
    色彩 7 值/渲染 6 值/密度 3 值/情绪 5 值/文字布局 5 值, 32 选项组合出 18900 变体, 新增维度值
    自动适配所有其他维度); ②扩展文件机制 (EXTEND.md, 不改原 SKILL.md 外挂自定义; 查找优先级:
    项目级 .baoyu-skills/<技能名>/ > 用户级 ~/.baoyu-skills/<技能名>/; 执行时先读扩展文件覆盖
    默认值; 硬规则: 扩展文件放项目/用户目录, 不放技能安装目录——升级会覆盖丢失)。
  tags: [extensibility, open-closed, dimensions, rule]
  task_ids: [T8]

- id: p115
  title: YAGNI——扩展性是跑通之后才考虑的
  type: principle
  source_chapter: 第6章 6.2.3 (提示)
  source_quote: |
    "对于一个还没有经过真实场景验证的技能，把核心流程跑顺、把异常情况防住，永远比预留扩展点重要。
    过早为'将来可能出现的需求'做设计，往往会增加不必要的复杂度……YAGNI (You Aren't Gonna Need
    It——你以为需要的，大多数根本用不上)。" (PDF p155)
  summary: |
    扩展性时机原则: 未经验证的技能, 跑顺核心流程+防住异常 > 预留扩展点。过早设计=不必要的复杂度
    (YAGNI)。顺序: 先跑通核心流程, 等新需求真出现再改文件提升扩展性。
  tags: [yagni, timing, principle, design]
  task_ids: [T8]

- id: p116
  title: 跨对话记忆——单独维护记录文件
  type: rule
  source_chapter: 第6章 6.2.4
  source_quote: |
    "维护一个 history.json 记录上次汇总最后一条消息的时间。下次运行时，技能先读这个时间，只拉取
    这个时间之后的新消息……这些记录文件应该存在一个稳定的目录下 (项目目录或用户目录)，避免技能
    升级时被意外删除。" (PDF p155-p156)
  summary: |
    跨对话记忆实现模式: 单独维护记录文件 (如 history.json 记录上次处理进度/时间戳), 下次运行先读
    记录只处理增量; 产物按日期/单元存文件 (2026-03-12.md)。目录结构示例: Wechat/{群名}/
    {history.json, 按日期.md}。硬规则: 记录文件存稳定目录 (项目/用户目录), 不放技能安装目录
    (防升级误删)。应用: 增量汇总、数据对比 (下次上传新数据主动对比"和上次相比有什么变化")。
  tags: [memory, state, rule, incremental]
  task_ids: [T8]

- id: p117
  title: 设计检查清单八项
  type: checklist
  source_chapter: 第6章 6.2.5
  source_quote: |
    "(1) 单一职责: 这个技能只做一件事吗? (2) 按需加载……详细内容是否拆到了 references/? (3) 可
    预测: 有没有明确的输出格式和示例? (4) 可容错: 输入为空或异常时会怎样? 关键步骤有没有人工确认?
    (5) 可扩展: 稳定的流程和变化的细节是否分开了? (6) 跨对话记忆: 有没有单独维护一个记录文件?
    (7) 踩坑点: 有没有预留踩坑点部分? (8) 禁止清单: 有没有写清'不要做什么'?" (PDF p156)
  summary: |
    写完 SKILL.md 后的设计验收八项: 单一职责/按需加载 (name+description+正文符合最佳实践, 细节
    拆 references/)/可预测 (明确输出格式+示例)/可容错 (空异常输入处置+关键步骤人工确认)/可扩展
    (稳定流程与变化细节分离)/跨对话记忆 (单独记录文件)/踩坑点 (预留节)/禁止清单 (写清不要什么)。
    发布前完整检查清单另见附录 E。
  tags: [design, checklist, eight-items, review]
  task_ids: [T8, T10]

- id: p118
  title: 人机协作职责分工表
  type: template
  source_chapter: 第6章 6.3.1 (表 6-3)
  source_quote: |
    "定义需求: 你负责定义做什么、为什么做……创建内容: 通过提示词下达构建指令，智能体编写 SKILL.md
    和配置关联文件；验证质量: 检查输出是否符合预期 (智能体无)；调试修复: 发现并描述问题，智能体
    定位问题并完成修复。" (PDF p157)
  summary: |
    技能开发五阶段人机分工 (表 6-3): 定义需求=人 (做什么为什么)/智能体理解意图; 沉淀经验=人
    (领域经验+踩坑教训)/智能体内化; 创建内容=人下指令/智能体编写 SKILL.md 与关联文件; 验证质量
    =人 (智能体无); 调试修复=人发现描述问题/智能体定位修复。天然优势: 技能是给智能体用的, 让
    使用者自己写使用说明比外人写更到位。核心强调: 不求一步到位。
  tags: [collaboration, division, template]
  task_ids: [T8]

- id: p119
  title: 技能文件夹结构三级演进
  type: rule
  source_chapter: 第6章 6.3.2 (表 6-4)
  source_quote: |
    "轻量: 只有 SKILL.md——纯规则类技能，且不依赖关联文件；中等: SKILL.md+references/——依赖规范、
    文档等参考资料；重量: SKILL.md+references/+scripts/——数据处理、固定计算等确定性任务。先用
    最简单的结构跑起来，不够了再加。" (PDF p157-p158)
  summary: |
    技能结构复杂度三级 (表 6-4): 轻量 (仅 SKILL.md, 纯规则类)/中等 (+references/, 依赖参考
    资料)/重量 (+scripts/, 确定性任务)。规则: 从最简结构起步, 不够再加。实例口径: 小红书信息图
    技能从约 200 行初版经 20 多次迭代发展到 641 行主文件+26 个参考文档 (演进式架构: 先跑通再
    演进, 无须一开始搭"完美"架构)。
  tags: [structure, evolution, rule, architecture]
  task_ids: [T8]

- id: p120
  title: 技能成熟四阶段
  type: principle
  source_chapter: 第6章 6.3.2
  source_quote: |
    "(1) 阶段一: 跑通 MVP。核心指标只有一个: 能用……(2) 阶段二: 功能补齐。核心动作: 做加法……
    (3) 阶段三: 架构重构。核心动作: 做拆分……(4) 阶段四: 持续优化 (长期进行)。核心动作: 打磨。"
    (PDF p158-p159)
  summary: |
    技能从起步到成熟的四阶段: ①跑通 MVP (核心指标=能用; 第一版越简单越好, 花一天写极简版优于
    花一周设计"完美规则"; 验证核心逻辑走得通即结束); ②功能补齐 (做加法; 真实使用发现缺失
    ——少一种文件格式/漏一个输出要求, 高频打补丁); ③架构重构 (做拆分; 补丁多了 SKILL.md 臃肿,
    整理结构拆文件——背景知识抽到 references/, 或把过度膨胀的技能拆成两个); ④持续优化 (打磨;
    无明确终点, 边界情况/表述歧义/词元消耗偏高/偶加新规则, 目标从"能跑"到"靠谱")。
  tags: [maturity, four-stages, principle, lifecycle]
  task_ids: [T8, T9]

- id: p121
  title: 评测循环——备考题/定标准/跑打分/改再跑
  type: template
  source_chapter: 第6章 6.4
  source_quote: |
    "把'出锅前先尝一口'变成一个可重复的流程: 备考题→定标准→跑一遍看结果，打个分→哪里不好改哪里
    (再跑一遍)……这个循环最大的意义，不仅是证明当前版本有多好，更是为了防退化 (regression
    prevention)。" (PDF p159-p160)
  summary: |
    评测 (Eval) 驱动的改进循环四步: 备考题 (构建测试用例)→定标准 (客观检查项)→跑一遍打分
    (有无技能对比+记分表)→哪里不好改哪里再跑。核心理由: SKILL.md 提示词牵一发动全身 (为场景 A
    加规则可能悄悄搞坏场景 B), 循环最大意义是防退化。适用分级: 自用技能跑几遍第 4 章三步验证
    试几天够; 交付团队/发布市场必须建评测循环 (Anthropic 与 OpenAI 官方推荐)。
  tags: [eval, loop, template, regression]
  task_ids: [T8, T9]

- id: p122
  title: 测试用例三要素与三要求
  type: template
  source_chapter: 第6章 6.4.1
  source_quote: |
    "一个测试用例包含三部分: 一条指令 (模拟用户怎么说)、输入 (如果需要)、期望结果 (大致描述好的
    输出长什么样)……(1) 指令要像真人说话……(2) 覆盖多种情况……(3) 别忘了反例。" (PDF p160-p161)
  summary: |
    测试用例结构 (指令+输入+期望结果) 与编写三要求: ①指令像真人说话 (带文件路径/口语缩写/个人
    上下文, 不写"请使用会议纪要技能处理以下转录稿"); ②覆盖多种情况 (正式 vs 口语/短 vs 长/
    边界情况如大段闲聊或格式不规范); ③备反例 (不应触发的用例; 好反例="帮我把这段话改得更通顺"
    对翻译技能——和翻译沾边但其实需要润色; 坏反例="写个斐波那契函数"太明显凑数; 反例比正例难写
    也更有价值)。起步两三个够用。
  tags: [test-case, template, requirements]
  task_ids: [T8, T10]

- id: p123
  title: 先定考题再测考生
  type: rule
  source_chapter: 第6章 6.4.1
  source_quote: |
    "我的判断力被第一印象'绑架'了。先看到一个还凑合的结果，定标准的时候就会不自觉往那个结果上靠。
    就像考试先看了答案再出题，题目就会不自觉地往答案上凑……核心就是先定'考题'，再测'考生'。"
    (PDF p160)
  summary: |
    评测顺序硬规则: 先准备测试用例再跑测试, 防止第一印象绑架判断力 (先看输出再定标准=先看答案
    再出题, 标准会不自觉往结果上靠)。
  tags: [eval, ordering, bias, rule]
  task_ids: [T8]

- id: p124
  title: 踩坑点进 SKILL.md, 失败案例存测试题库
  type: rule
  source_chapter: 第6章 6.4.1 (提示)
  source_quote: |
    "不要把测试用例写进 SKILL.md……1. 提炼'踩坑点'，将具体的约束写进 SKILL.md，用来教智能体做事。
    2. 固化'测试用例' (留案发现场): 把引发问题的原始对话和文件存入独立的测试用例文件……一句话
    总结: 把踩坑点写进 SKILL.md，失败案例存入测试题库。" (PDF p161)
  summary: |
    失败案例的双轨处置规则: ①踩坑点 (具体约束) 写进 SKILL.md 教智能体做事; ②测试用例 (原始
    对话+文件, 案发现场) 存独立题库文件, 不写进 SKILL.md (会干扰智能体正常运行)。日常使用出现
    问题→固化为新测试用例补进题库+整改规则写进 SKILL.md; 后续每次修改技能用整套题库复测, 杜绝
    旧问题复现。
  tags: [gotchas, test-case, separation, rule]
  task_ids: [T8, T9]

- id: p125
  title: 检查项质量标准——具体可判对错
  type: rule
  source_chapter: 第6章 6.4.2
  source_quote: |
    "好的检查项是具体的，能直接判对错: '纪要包含待办事项清单''每个待办事项标注了负责人''纪要篇幅
    不超过原文的 30%''技能被正确触发'……不好的检查项要么太模糊，要么太死板: '输出质量好'——没法
    判断; '报告中必须出现这个精确措辞'——换个说法就失败，太脆弱。" (PDF p162)
  summary: |
    检查项 (评分标准) 写法规则: 好=具体可直接判对错 (含"技能被正确触发"这一项——description
    触发本身需要验证); 坏=太模糊 ("输出质量好") 或太死板 (精确措辞, 换说法就失败)。检查项可
    后补: 第一次先只写测试用例, 跑完看到输出再回头补 ("好"长什么样抽象, 先看到不够好才能说清)。
  tags: [checklist-item, quality, rule, eval]
  task_ids: [T8, T10]

- id: p126
  title: 有/无技能对比打分规则
  type: calculation
  source_chapter: 第6章 6.4.3
  source_quote: |
    "评测技能的价值，不在于看它的绝对输出有多好，而在于看它相比'裸跑'，把下限提升了多少。如果不用
    技能也能拿 80 分，用了技能拿到 85 分，那么这个技能可能不值得维护。如果不用技能只能拿 30 分，
    用了技能拿到 90 分，技能的价值便一目了然。" (PDF p162)
  summary: |
    技能价值评估口径: 同一测试用例跑两遍 (有技能/无技能), 价值=下限提升幅度而非绝对输出质量。
    判定: 裸跑 80 分→技能 85 分 (提升 5 分) 可能不值得维护; 裸跑 30 分→技能 90 分 (提升 60 分)
    价值一目了然。输出评测记分表 (表 6-5: 检查项×有无技能两列打勾, 算通过率)。
  inputs: [测试用例, 检查项清单]
  formula: "技能价值 = 有技能得分 − 无技能得分 (看下限提升, 非绝对分)"
  output: [评测记分表, 通过率, 技能是否值得维护的判定]
  missing_conditions: 分数为示意口径, 实际以检查项通过率计
  tags: [eval, comparison, calculation, value]
  task_ids: [T8, T10]

- id: p127
  title: 打分两原则——看实质不放水, 记依据
  type: rule
  source_chapter: 第6章 6.4.3
  source_quote: |
    "看实质，不放水。比如检查项说'纪要包含待办事项清单'，输出里确实有一节叫'待办事项清单'，但里面
    只有一句模糊的话——算不算通过? 不算。有标题不等于有内容……判对错的同时记下依据。比如:'纪要
    篇幅不超过原文的 30%——不通过。原文 3000 字，纪要 1800 字，占比 60%。'" (PDF p163)
  summary: |
    评测打分两原则: ①看实质不放水 (有标题不等于有内容, 形式沾边内容空洞仍算不通过); ②判对错
    同时记依据 (如"原文 3000 字纪要 1800 字占比 60%", 不记依据下次只知不通过不知问题在哪)。
  tags: [eval, scoring, rule, rigor]
  task_ids: [T8]

- id: p128
  title: 客观检查项+主观验收两条腿走路
  type: rule
  source_chapter: 第6章 6.4.3
  source_quote: |
    "检查项管客观的 (有没有、对不对)，人眼管主观的 (好不好、顺不顺)。验证必须用两条腿走路……大模型
    听不懂情绪，只听得懂指令。无效的记录: '答出质量太差''翻译得很死板'；高价值的记录: '第三段把
    context window 翻译成了上下文窗户，应统一为上下文窗口'。" (PDF p163)
  summary: |
    验证双轨规则: 客观检查项 (只查提前想到的) + 主观验收 (人从头到尾看一遍, 查"讨论像流水账"
    "重要决定埋在细节里"这类不在检查项里的问题)。主观反馈必须写下来且具体可执行 (无效="质量
    太差"下次不知从哪改; 高价值=具体位置+期望修正)。主观验收通过标准: 看完没什么想说的, 觉得
    直接发出去也没问题。
  tags: [eval, subjective-review, rule, feedback]
  task_ids: [T8]

- id: p129
  title: 质量与耗时经济账
  type: calculation
  source_chapter: 第6章 6.4.3
  source_quote: |
    "顺手记下有无技能各自的执行时间。如果一个技能把输出质量从 40 分提到了 85 分，但生成时间从
    5 秒变成了 30 秒，这就需要你做出艰难的取舍。既能提升质量，又不会拖慢响应速度，才是真正可以
    上线的成熟产品该有的表现。" (PDF p164)
  summary: |
    上线前的成本收益核算: 记录有无技能各自执行时间, 与质量提升一起权衡 (质量 40→85 分但时间
    5→30 秒需取舍)。成熟产品标准: 既提升质量又不拖慢响应速度。
  inputs: [有技能质量分, 无技能质量分, 有技能耗时, 无技能耗时]
  formula: "权衡 = 质量提升幅度 vs 耗时增加幅度"
  output: [是否可上线的判定]
  missing_conditions: 无统一阈值, 按场景取舍
  tags: [calculation, tradeoff, performance, release]
  task_ids: [T8]

- id: p130
  title: 治病治根——通用解法不打窄补丁
  type: principle
  source_chapter: 第6章 6.4.4
  source_quote: |
    "治病要治根，不能头疼医头脚疼医脚——找通用的解法，别只为某一个测试用例打补丁……打补丁的做法是
    加一条'LLM 应翻译为大语言模型'——这条规则只救了这一个词。通用的做法……'根据文章所属领域判断
    术语含义，优先采用该领域的通用译法，如无通用译法，保留英文原文。'" (PDF p164)
  summary: |
    技能修改原则: 找通用解法, 不为单个测试用例打窄补丁 (为眼前用例及格加极窄规则=考试前背答案,
    换道题不灵)。案例: "LLM→大语言模型"窄规则只救一个词; 通用规则 (按领域判断术语含义+领域通用
    译法+无通用译法保留英文) 连带覆盖 agent/hallucination 等同类问题。改完用同样测试用例再跑
    完成循环。停止标准: 满意/反馈全空, 或连续两轮改进幅度很小。
  tags: [fix, generalization, principle, root-cause]
  task_ids: [T8, T9]

- id: p131
  title: 评测循环三实操心法
  type: checklist
  source_chapter: 第6章 6.4.4
  source_quote: |
    "检查项本身也要迭代……老技能升级，要做对比测试。对比测试的基线不是'没技能'，而是'改之前的
    老版本'……把反馈交给智能体，让它自己改……但最终改不改、怎么改，你来拍板。" (PDF p164-p165)
  summary: |
    评测循环三条实操规则: ①检查项也要迭代 (太容易通过=没区分度, 删掉或换; 太难通过=查是检查项
    不合理还是技能需大改; 标准是活的); ②老技能升级的对比基线=改之前的老版本 (不是"没技能";
    改前先备份老版本, 新老输出对比打分确认变好没变坏); ③反馈交给智能体归纳改动方案 (智能体
    擅长把零散反馈归纳成系统性改动; 最终改不改怎么改人来拍板)。
  tags: [eval, checklist, iteration]
  task_ids: [T8, T9]

- id: p132
  title: 上线三场景要求逐级叠加
  type: rule
  source_chapter: 第6章 6.5 (图 6-9)
  source_quote: |
    "给自己用，过一遍安全清单就行了；给团队用，还要考虑分发和质量; 给社区用，在做好前面工作的基础
    上，还要考虑配套文档、环境兼容性和长期可维护性。三种场景，要求逐级叠加，门槛越来越高。" (PDF p165-p166)
  summary: |
    发布门槛分级: 个人自用=安全清单; 团队分享=+分发机制+质量保证; 社区发布=+配套文档+环境兼容性
    +长期可维护性。逐级叠加, 门槛递增。
  tags: [release, scenarios, rule, levels]
  task_ids: [T8]

- id: p133
  title: 个人自用安全清单
  type: checklist
  source_chapter: 第6章 6.5.1
  source_quote: |
    "权限控制: 读取哪些目录，是否超出业务必需的范围；写入哪些目录，是否限定在 output/ 等安全路径；
    是否需要联网，仅访问可信域名；按需启用代码执行，明确执行边界和用途。不可逆操作保护: 删除操作
    前确保二次确认; 发布操作前增加预览校验; 覆盖文件前检查同名文件，遇到同名文件先备份。" (PDF p166)
  summary: |
    技能投产前安全清单两组七项: 权限控制 (读目录≤业务必需/写目录限定 output/ 等安全路径/联网仅
    可信域名/代码执行按需启用+明确边界用途); 不可逆操作保护 (删除前二次确认/发布前预览校验/
    覆盖前检查同名先备份)。
  tags: [security, checklist, release]
  task_ids: [T8, T10]

- id: p134
  title: 技能安全风险三级分层
  type: rule
  source_chapter: 第6章 6.5.1 (表 6-6)
  source_quote: |
    "低: 只读取、只生成文件——基本权限控制；中: 修改文件、调用外部 API——操作前确认+权限控制；
    高: 发布到外部平台——多步确认+预览+环境预检。" (PDF p167)
  summary: |
    技能风险分层与对应措施 (表 6-6): 低风险 (只读取只生成文件)→基本权限控制; 中风险 (修改文件/
    调用外部 API)→操作前确认+权限控制; 高风险 (发布到外部平台)→多步确认+预览+环境预检。进阶:
    Claude Code 可用钩子 (hook)+技能组合实现按需启用安全策略 (如 /careful 触发, PreToolUse
    钩子检查 Bash/文件操作, 检测 rm -rf、DROP TABLE 等高风险操作直接拦截或要求确认)。
  tags: [security, risk-levels, rule, hooks]
  task_ids: [T8, T10]

- id: p135
  title: 团队分享两前提——分发与质量
  type: rule
  source_chapter: 第6章 6.5.2
  source_quote: |
    "(1) 怎么分发……规模更大的团队可以搭建内部技能市场，由成员自主选择安装哪些技能，避免将所有技能
    全部塞进每个人的上下文。(2) 怎么保证质量……Anthropic 内部的做法是先在沙盒文件夹里试用或在
    Slack 中推荐给同事，获得足够关注后再正式发布……需要某种机制确保'发布前有人用过，觉得好用'。"
    (PDF p167)
  summary: |
    团队推广两前提: ①分发——提交团队代码仓库 (.claude/skills, 成员自动获取) 或内部技能市场
    (成员自主安装, 避免全部技能塞进每人上下文); ②质量——Anthropic 做法: 沙盒试用/Slack 推荐
    获关注后再正式发布; 一般不需审核委员会, 但需机制确保"发布前有人用过觉得好用"。
  tags: [team, distribution, quality, rule]
  task_ids: [T8]

- id: p136
  title: 社区发布前准备清单
  type: checklist
  source_chapter: 第6章 6.5.3
  source_quote: |
    "重新审视 description: 面向陌生人，一句话说清干什么，覆盖常见触发说法；说明文档 (README 或技能
    简介): 功能说明+使用示例+依赖说明+兼容性；清理个人信息: 搜索 key、token、password、绝对路径，
    确认无残留；加版本号: frontmatter 里加 version 字段，初始版本可标注为 v1.0.0。" (PDF p168)
  summary: |
    社区发布四项准备: ①重审 description (面向陌生人一句话说清+覆盖常见触发说法——用户决定装不装
    只看三要点: 简介能否看懂/有无示例判断效果/装完能否跑通); ②说明文档 (功能+使用示例+依赖+
    兼容性; 使用示例最易忽略最有用——用户想看一眼"输入什么输出什么"); ③清理个人信息 (搜索
    key/token/password/绝对路径确认无残留; 依赖 API Key 的用 <YOUR_API_KEY> 占位符+README
    醒目提醒配置环境变量); ④加版本号 (frontmatter version 字段, 初始 v1.0.0)。红线: 含私密
    密钥/专属接口/敏感本地路径的技能不上架公开社区。
  tags: [release, checklist, community]
  task_ids: [T8, T10]

- id: p137
  title: 平台发布三要素与发布后兼容规则
  type: rule
  source_chapter: 第6章 6.5.3
  source_quote: |
    "你都需要向平台提供三项内容: 唯一的标识符 (slug/name)、符合语义化规范的版本号 (version)，以及
    一份优秀的说明文档……公开发布后尽量不改核心触发词、固定输出字段，优先通过外挂扩展新增功能，
    不强行改变老用户的习惯。" (PDF p168-p169)
  summary: |
    平台发布规则: 必备三内容=唯一标识符 (slug/name, 确定后不轻易改)+语义化版本号+优秀说明文档
    (扣子简介 ≤200 字; GitHub 开源=README+LICENSE 不确定选 MIT; 不必每平台都发, 选最常用的;
    跨平台迁移可能需适配)。发布后: 留意反馈持续迭代; 向后兼容——不改核心触发词/固定输出字段,
    优先外挂扩展新增功能; 停止维护时 README 标注"已停止维护"并推荐替代方案。
  tags: [publish, compatibility, rule, versioning]
  task_ids: [T8]
```

## 第 7 部分 · 第7章 上实战 (p172-p197)

```yaml
- id: p138
  title: 敏捷迭代——需求是用出来而非规划出来的
  type: principle
  source_chapter: 第7章 开篇
  source_quote: |
    "先做一个 MVP，跑通了再说。不求一步到位，每个版本只解决一个问题，这在软件工程领域叫敏捷开发，
    用在技能上一样好使……需求不是规划出来的，是每一版用完之后才浮现的。本章就是在模拟这个真实的
    过程: 当前版让你不满意的地方，就是下一版的改进方向。" (PDF p172-p173)
  summary: |
    技能迭代的敏捷原则: 三版本递进 (V1 基础版解决"稳定性"能读数据给结论→V2 增强版解决"深度"
    注入分析框架→V3 生产版解决"交付感"输出专业报告), 每版只解决一个核心问题。不一步到位写 100
    行的原因: V2 的三阶段分析法是 V1 跑完后才发现需要的, V3 的 HTML 报告是用了 V2 才意识到
    需要的——需求逐版浮现。迭代驱动方式: 吃自己的狗粮 (自己做的东西自己先用, 用着用着问题就
    暴露了)。
  tags: [agile, iteration, principle, mvp]
  task_ids: [T9]

- id: p139
  title: V1 基础版设计四取舍
  type: rule
  source_chapter: 第7章 7.1.2
  source_quote: |
    "(1) 只做分析，不做可视化: 一次迭代解决一个问题……(2) 输出为对话，不生成文件: 最简路径，零
    复杂度。(3) 只要一个 SKILL.md……20 多行的技能用不着三层结构。(4) 限定为 20~30 行: 强迫
    自己只写最核心的指令，不提前塞'可能有用'的东西。" (PDF p175)
  summary: |
    MVP 版技能的四条边界规则: ①一次迭代只解决一个问题 (先做对"读数据给结论", 图表以后再说);
    ②输出走最简路径 (对话文本, 零文件复杂度); ③结构只要 SKILL.md (20 多行用不着三层结构);
    ④行数限定 20~30 行 (强迫只写最核心指令, 不提前塞"可能有用"的东西)。共同逻辑: 第一版只
    解决"能跑通", 其他留给后续版本。
  tags: [mvp, scope, rule, design-decision]
  task_ids: [T9]

- id: p140
  title: 提需求说"要什么", 实现方式留给智能体
  type: rule
  source_chapter: 第7章 7.1.3
  source_quote: |
    "我们没有指定用 pandas，也没有列出'均值、中位数、最大值'这些具体指标，但智能体自己选了
    pandas，并决定了该计算哪些统计量。这正是第 6 章强调的分工原则; 你负责说清楚'要什么'，智能体
    负责决定'怎么做'。如果你在提示词里写死了……反而可能限制智能体的发挥。" (PDF p177)
  summary: |
    需求指令的详略规则: 说清要什么 (问题/触发/输入/输出/行数约束), 不规定怎么做 (不指定
    pandas、不列具体统计量)——写死实现细节会限制智能体发挥 (万一它判断该先看分布呢)。
  tags: [instruction, division, rule]
  task_ids: [T9]

- id: p141
  title: 主线测试与边界测试分离
  type: rule
  source_chapter: 第7章 7.2.5 (提示)
  source_quote: |
    "强烈建议用同一份 CSV 从 V1 一直测到 V3 (主线测试)，这样你才能直观感受到'输出质量的进化'。
    如果你想专门验证 V2 新加的'可读取各种编码格式的 CSV'能力 (边界测试)，可以额外用不同编码格式
    的文件和无表头样例进行专项测试。" (PDF p184)
  summary: |
    版本迭代测试方法规则: 主线测试=同一输入 (同一份 CSV+同一句"帮我分析一下这份数据") 从 V1
    测到 V3, 输入不变只换技能版本, 直观对比每版改进; 边界测试 (不同编码/无表头样例) 用额外
    专项测试, 不混入主线。
  tags: [testing, method, rule, isolation]
  task_ids: [T9]

- id: p142
  title: 改进提示词结构——先问题后期望
  type: rule
  source_chapter: 第7章 7.2.3
  source_quote: |
    "注意这条提示词的结构: 先说发现了什么问题，再说期望怎么改。这比直接说'帮我改成啥样'要好，
    智能体理解了问题背景，改进会更到位。" (PDF p181)
  summary: |
    技能改进指令的结构规则: 先陈述发现的问题 (如"Excel 有多个工作表不知道读哪个/CSV 编码报错/
    第一行不是表头"), 再说期望的改进方向——优于直接说"帮我改成啥样", 因为智能体理解问题背景后
    改进更到位。
  tags: [instruction, structure, rule, iteration]
  task_ids: [T9]

- id: p143
  title: 三阶段分析法
  type: framework
  source_chapter: 第7章 7.2.2 / 7.2.4
  source_quote: |
    "先理解结构，再统计概况，最后挖掘发现……阶段一: 理解结构——一行代表什么? 哪些列是维度?
    哪些列是指标? 有没有时间列? 阶段二: 统计概况……阶段三: 挖掘发现。" (PDF p179-p182)
  summary: |
    数据分析技能 V2 的核心框架 (从专业数据分析实践来, 已验证): 阶段一理解结构 (做统计前先答:
    一行代表什么——投放记录/用户/天汇总? 哪些列是维度 (分组类别列)/指标 (数值列)? 有无时间列
    及范围?); 阶段二统计概况 (每指标列同时算均值+中位数——差距大说明分布偏, 中位数更能代表;
    算 p25/p75/p95; 统计零值缺失值; 按维度分组对比); 阶段三挖掘发现 (异常检测: 偏离组内均值
    2 个标准差以上; 相关性: |r|>0.7 标记强相关; 趋势: 有时间列则查指标变化方向)。
  tags: [analysis, framework, three-stages, data]
  task_ids: [T9]

- id: p144
  title: 分析哲学六条
  type: principle
  source_chapter: 第7章 7.2.3 / 7.2.4
  source_quote: |
    "数据分析的目标是回答 so what (这说明什么，有什么业务价值)，不能只列数字。对比产生意义
    ('退货率 7.7%'是死数字，'服饰退货率是美妆退货率的 4 倍'才有冲击力); 标题就是结论 (写'服饰
    退货率拖垮整体 ROI'，不写'退货率分析'); 异常值往往最有价值，要主动挑拣; 警惕虚假精确
    ('约 5%'比'4.73%'更可信)。" (PDF p180-p182)
  summary: |
    数据分析哲学六原则: ①回答 so what (每个发现后追问"这意味着什么"); ②对比产生意义 (绝对值
    是死数字, 倍数/占比对比才有冲击力); ③标题就是结论 (写"服饰退货率拖垮整体 ROI"不写
    "退货率分析", 让读者看标题就知道发生了什么); ④异常值是金矿 (偏离均值的数据点往往最有
    价值); ⑤主动挖掘隐藏问题 (分析完追问"还有什么用户没意识到但数据已暗示的趋势或风险");
    ⑥警惕虚假精确 ("约 5%"比"4.73%"更可信)。
  tags: [analysis, philosophy, principle, so-what]
  task_ids: [T9]

- id: p145
  title: 结构化输出模板——摘要/全貌/发现/异常/建议
  type: template
  source_chapter: 第7章 7.2.4
  source_quote: |
    "严格按以下结构输出: 一句话摘要 (整份数据最核心的一个发现，一般不超过两句话)；数据全貌 (行数、
    列数、时间范围、主要维度分布)；核心发现 (3~5 条，按重要性排序，每条包含: 发现+支撑数据+So
    what)；值得关注 (异常值、数据质量问题)；建议 (基于发现的可操作建议，1~3 条)。" (PDF p182)
  summary: |
    分析类技能的固定输出五段结构: 一句话摘要 (最核心发现, 极简摘要口径)→数据全貌 (行列数/
    时间范围/维度分布)→核心发现 (3~5 条按重要性排序, 每条=发现+支撑数据+so what 三件套)→
    值得关注 (异常值/数据质量问题)→建议 (1~3 条可操作)。
  tags: [output, template, structure, analysis]
  task_ids: [T9]

- id: p146
  title: 简单平均 ROI 与加权 ROI 口径区分
  type: calculation
  source_chapter: 第7章 7.2.5 (提示)
  source_quote: |
    "V1 的 2.27 是简单平均 (把每条记录的 ROI 加起来除以 35)，V2 的 2.17 是加权 ROI (总 GMV
    664.5 万 ÷ 总消耗 278.2 万)。加权 ROI 让花钱多的记录权重更大，更能反映'这笔总预算的实际
    回报'。两个数字都对，但含义不同。" (PDF p184)
  summary: |
    ROI 两种计算口径: 简单平均 ROI=各记录 ROI 之和÷记录数; 加权 ROI=总 GMV÷总消耗 (花钱多
    的记录权重大, 更反映总预算实际回报)。两数都对但业务含义不同; 分析框架会牵引智能体自主选择
    业务含义更强的口径 (V2 自动用加权)。
  inputs: [各记录 ROI, 各记录 GMV 与消耗]
  formula: "简单平均 ROI = ΣROI_i ÷ n; 加权 ROI = ΣGMV ÷ Σ消耗"
  output: [整体 ROI 指标]
  missing_conditions: 需按业务目的选择口径, 两者不可混用比较
  tags: [calculation, roi, metrics]
  task_ids: [T9]

- id: p147
  title: 给指引而非脚本 (判断型任务)
  type: rule
  source_chapter: 第7章 7.2.2 / 7.2.4 (提示)
  source_quote: |
    "数据读取的边界问题 (多工作表、编码问题、表头异常) 表现多样，写死脚本覆盖不全，交给智能体
    灵活判断更合适……我们不在 SKILL.md 里硬编码一段通用的读取脚本，而是交给智能体灵活判断。"
    (PDF p179-p183)
  summary: |
    指引 vs 脚本的选择细则 (第3章分工原则的落地): 边界情况多样的任务 (Excel 多工作表→列出让
    用户选/CSV 编码→charset-normalizer 检测后按检测编码读取/表头缺失→检查第一行能否作列名/
    读取后立即打印行列名前 3 行确认) 给指引 (写在 SKILL.md 的方向性规则) 而非预置固定脚本;
    智能体先判断再基于判断动态生成代码执行。注意: 给指引≠不用代码, 智能体依然后台跑 pandas,
    只是脚本不预置。
  tags: [guidance, script, rule, division]
  task_ids: [T5, T9]

- id: p148
  title: 用脚本的判定标准——同样输入是否应产生同样输出
  type: rule
  source_chapter: 第7章 7.4.2 (提示)
  source_quote: |
    "比如数据清洗中的格式标准化: 把'2025/1/3''2025 年 1 月 3 日''Jan 3,2025'统一转换成
    '2025-01-03'——输入格式虽然多样，但转换规则是确定的，每次逻辑完全一样。我们的判断标准始终
    是: 同样的输入是否应该产生同样的输出? 是——用脚本，不是——用大模型+参考模板。" (PDF p195)
  summary: |
    模型/脚本分工的最终判定问题: 同样的输入是否应该产生同样的输出? 是→脚本 (即使输入格式多样,
    只要转换规则确定, 如日期格式标准化); 不是→大模型+参考模板。数据报告四环节 (读取/分析/
    图表选择/报告生成) 均为判断型, 故 scripts/ 为空、核心决策全在大模型。
  tags: [script, criterion, rule, division]
  task_ids: [T5, T9]

- id: p149
  title: 何时引入参考文档的判定
  type: rule
  source_chapter: 第7章 7.3.2 / 7.4.3
  source_quote: |
    "何时候引入? 判断标准很简单: 智能体是否需要一份参考物'照着做'? 过早引入会增加不必要的
    复杂度，过晚引入则可能导致智能体每次从头'发明'结构，输出风格不稳定……引入参考的唯一判断
    标准是: 智能体当前的任务，是否必须有一份'照猫画虎'的参考物? 没有就不加，有才按需挂载。"
    (PDF p186, p196)
  summary: |
    references/ 引入时机规则: V1/V2 纯文本输出靠 SKILL.md 指令够用, V3 输出 HTML 需两份参考
    (报告模板=结构怎么组织用什么图表库; 设计简报=什么风格)。判定: 任务是否必须有"照着做"
    的参考物? 过早引入=不必要复杂度, 过晚引入=每次从头发明结构输出不稳定。克制地引入外部
    参考, 不为显得专业而早塞。
  tags: [references, timing, rule]
  task_ids: [T9]

- id: p150
  title: 给样板不给死模板, 给方向不给参数
  type: rule
  source_chapter: 第7章 7.3.2
  source_quote: |
    "生成报告看似'套模板、填数据'，但每个环节都涉及判断……设计类任务，更适合给方向，而不是给
    参数……'我直接把每个参数写死行不行?'……这样做的结果，本质上是把智能体退化成一个模板填充器。
    相反，如果你只给设计方向……智能体会在这些约束下，自主补全大量细节。" (PDF p186-p187)
  summary: |
    参考物的两种给法: ①样板而非死模板 (report-template.html="报告大致长这样, 有这些可选
    组件"——标题区/KPI 卡片行/发现卡片/数据表格/Chart.js 创建函数; 具体内容/几张图/怎么排列
    让智能体按数据灵活判断, 因为报告标题取决于数据、图表数取决于发现数、图表类型取决于数据
    关系); ②方向而非参数 (design-brief.md 类似甲方给设计师的简报: 风格定位+受众场景+禁止
    清单, 全篇无一个色值像素数; 写死参数=把智能体退化成模板填充器, 给方向则自主补全字体/
    间距节奏/阴影层级/交互反馈等细节)。适用: 模型能力覆盖的领域, 给方向优于给参数。
  tags: [design, direction, template, rule]
  task_ids: [T9]

- id: p151
  title: 设计简报 (design-brief) 结构模板
  type: template
  source_chapter: 第7章 7.3.3 / 7.3.4
  source_quote: |
    "风格定位: 杂志风排版 (editorial)……受众: 给决策层看，他们时间少、要求高……排版原则: 关键
    数字大而醒目，辅助信息小而安静，充足留白；配色方向 (不是具体色值): 克制，不超过 2 种主色+
    语义色；字体策略: 有个性，不用系统默认字体；图表风格……禁止清单: 不要 Chart.js 默认配色、
    不要所有内容一样大、不要纯装饰元素、不要拥挤。" (PDF p187-p190)
  summary: |
    设计简报九节模板 (灵感和约束, 不是规格书): 风格定位 (杂志风 editorial, 信息密度高阅读
    体验好)/参考风格 (经济学人图表页=标题即结论; 麦肯锡研报=结构清晰分层表达; 彭博=克制去装饰
    数据优先但勿用黑底保打印)/风格边界 (避免实时大屏/后台管理界面/Bootstrap 默认风)/受众
    (决策层: 时间少要求高一眼看重点; 会被转发/打印/投屏)/排版原则 (大小反差/留足间距宁可留白
    /卡片化独立单元)/配色方向 (≤2 主色+语义色如涨红跌绿/标题区深色调拉层次/正文明亮/拒绝
    默认色板/选一个强调色专用于关键数字)/字体策略 (有性格不用系统默认栈)/图表风格 (配色统一/
    隐藏不必要网格线边框/数据优先)/禁止清单 (不用 Chart.js 默认配色/卡片不一个样/KPI 与发现
    卡片有区分/不加纯装饰渐变阴影图标/不用彩虹色鲜艳配色)。
  tags: [design-brief, template, editorial]
  task_ids: [T9]

- id: p152
  title: 正面描述与禁止清单组合使用
  type: principle
  source_chapter: 第7章 7.3.4 / 7.4.3
  source_quote: |
    "正面描述和禁止清单配合使用。风格定位告诉智能体往哪个方向走，'不要用 Chart.js 默认配色'等
    划出底线。两者缺一不可: 只有正面描述，智能体可能在细节上踩雷，只有禁止清单，智能体不知道
    往哪里走。" (PDF p190)
  summary: |
    设计类指令的双轨结构规则: 正面描述负责牵引方向 (往哪里走), 禁止清单负责划底线 (不能碰
    红线)。两者必须配合: 只有正面→细节踩雷; 只有禁止→无所适从。
  tags: [design, positive-negative, principle]
  task_ids: [T9]

- id: p153
  title: 图表类型选择指南
  type: rule
  source_chapter: 第7章 7.3.3
  source_quote: |
    "根据每个核心发现的数据关系，选择能让读者一眼看出结论的图表类型。每个核心发现至少配一张图表。
    类别对比→柱状图；时间趋势→折线图；占比构成→环形图 (不超过 6 类)；变量关系→散点图；分布
    分析→直方图。" (PDF p190-p191)
  summary: |
    数据关系→图表类型映射五规则: 类别对比=柱状图/时间趋势=折线图/占比构成=环形图 (超 6 类不用
    环形图)/变量关系=散点图/分布分析=直方图。配套: 每个核心发现至少配一张图表; 选择标准=让
    读者一眼看出结论。验收反例: "展示趋势变化用饼图"属明显错误。
  tags: [chart, selection, rule, visualization]
  task_ids: [T9]

- id: p154
  title: 独立单文件 HTML 报告生成约定
  type: rule
  source_chapter: 第7章 7.3.3 / 7.3.4
  source_quote: |
    "单 HTML 文件，发给别人就能直接在浏览器中打开，不需要额外安装任何东西；图表库从 CDN (在线
    公共资源库) 加载；数据以 JS 变量嵌入 HTML (const DATA={...})，确保报告是一个可脱机打开的
    独立单文件……文件保存到输入数据所在的目录，文件名为 <原文件名>-report.html，并在对话中
    告知用户报告的保存路径。" (PDF p187-p190)
  summary: |
    HTML 报告的工程约定: 单文件 (浏览器直接打开零安装)/图表库走 CDN/数据以 JS 变量嵌入
    (const DATA={...}) 确保脱机可用/保存到输入数据所在目录/命名 <原文件名>-report.html/
    对话中明确告知保存路径。工作流: 读 design-brief.md→读 report-template.html→按数据选
    组件生成定制报告。
  tags: [html-report, convention, rule, single-file]
  task_ids: [T9]

- id: p155
  title: V3 验收标准
  type: checklist
  source_chapter: 第7章 7.3.5
  source_quote: |
    "生成了一个能在浏览器中打开的 HTML 文件。至少有一行 KPI 卡片、三张图和一张数据表。图表类型
    大体合理，没有'展示趋势变化用饼图'这类明显的错误。视觉层级清晰，关键数字突出，配色统一，
    整体像正式商业报告。" (PDF p192)
  summary: |
    生产版技能的四条验收线: ①浏览器可打开的独立 HTML; ②最低内容配置=一行 KPI 卡片+三张图+
    一张数据表; ③图表类型大体合理 (无趋势用饼图类错误); ④视觉层级清晰/关键数字突出/配色
    统一/像正式商业报告。
  tags: [acceptance, checklist, report]
  task_ids: [T9, T10]

- id: p156
  title: 何时提供领域知识文件
  type: rule
  source_chapter: 第7章 7.4.2 (提示)
  source_quote: |
    "当你发现智能体的结论'正确但外行'时……说明它缺的不是分析能力，而是领域常识。这时可以在
    references/ 中增加一份领域知识文件，写入基准值 (ROI 健康线、退货率预警线)、常用分析维度
    和行业惯例。同时在 SKILL.md 中加一条加载指引……只放进 references/ 而不在 SKILL.md 中
    提及，智能体未必会主动读取。" (PDF p195)
  summary: |
    领域知识补给的触发与做法: 触发信号=结论"正确但外行" (报 ROI 1.39 不知低于 1.5 亏损失;
    报退货率 16% 不知服饰超 10% 该预警)——缺的是领域常识非分析能力。做法: references/ 加
    领域知识文件 (基准值/常用分析维度/行业惯例)+SKILL.md 必须加加载指引 (只放 references
    不提及, 智能体未必主动读)。
  tags: [domain-knowledge, references, rule, trigger]
  task_ids: [T9]

- id: p157
  title: 好技能不改变用户的使用习惯
  type: principle
  source_chapter: 第7章 7.4.3
  source_quote: |
    "'帮我分析一下这份数据'这句话从 V1 用到 V3，一个字都没改。技能在背后从 20 多行进化到 100
    多行……但用户的操作始终是: 上传文件，说一句话。我们应该将复杂度锁在技能文件里，而不是转嫁
    给用户，让他们学习新的指令或操作流程。" (PDF p196)
  summary: |
    技能升级的用户界面恒定原则: 复杂度锁在技能文件里, 不转嫁给用户 (不让用户学新指令/新操作
    流程)。检验: 技能从 V1 到 V3 进化, 用户操作始终是"上传文件+同一句话"。
  tags: [ux, stability, principle, complexity-hiding]
  task_ids: [T9]

- id: p158
  title: 第7章四个心法
  type: checklist
  source_chapter: 第7章 7.4.3
  source_quote: |
    "(1) 克制地引入外部参考……(2) 设计方向优于具体参数。在模型能力覆盖的领域，'给方向'往往比
    '给参数'效果更好……(3) '正面描述'与'禁止清单'组合使用……(4) 好技能不改变用户的使用习惯。"
    (PDF p196)
  summary: |
    复杂技能调教四心法汇总: ①克制引入外部参考 (唯一标准: 任务是否必须有照猫画虎参考物, 没有
    就不加); ②设计方向优于具体参数 (模型能力覆盖领域, 方向明确后实现参数交智能体动态决策,
    效果常超预期); ③正面描述+禁止清单组合 (牵引方向+划底线, 缺一不可); ④不改变用户使用
    习惯 (复杂度锁在技能文件里)。
  tags: [principles, checklist, design]
  task_ids: [T9]

- id: p159
  title: V1→V3 进化对照表
  type: calculation
  source_chapter: 第7章 7.4.1 (表 7-4)
  source_quote: |
    "分析深度: 基础统计→三阶段分析法→同 V2；输出形式: 对话文本→结构化的对话文本→精美的 HTML
    文件；图表: 无→无→Chart.js 定制配色；references/: 无→无→report-template.html+
    design-brief.md；SKILL.md 行数: 20 多行→60 多行→100 多行；解决的问题: 能不能跑→有无
    深度→能不能交付一份专业报告。" (PDF p194)
  summary: |
    技能三版本进化口径 (表 7-4 六维度): 分析深度/输出形式/图表/references 配置/SKILL.md
    行数 (20+→60+→100+)/各版核心问题。配套表 7-5 四环节分工 (读取/分析/图表选择/报告生成
    主责均=大模型, 辅助=pandas 工具/分析方法论/图表指南/模板+简报, scripts/ 为空)。
  inputs: [技能版本]
  formula: "V1 能用 (稳定性) → V2 会想 (深度) → V3 交付 (交付感), 每版只解决一个问题"
  output: [版本定位与验收口径]
  missing_conditions: 行数为该案例经验值, 非硬性标准
  tags: [evolution, versions, calculation]
  task_ids: [T9]

- id: p160
  title: 模板本身也要真实数据迭代
  type: rule
  source_chapter: 第7章 7.3.4
  source_quote: |
    "第一次生成的模板不一定完美——图表配色可能不统一，某些卡片的间距可能不对，移动端可能没做
    适配。优化模板的思路和优化技能一样: 用真实数据跑一次，把具体问题反馈给智能体……几轮迭代后
    模板就会稳定下来。" (PDF p188)
  summary: |
    参考模板的打磨规则: 首版模板不完美 (配色不统一/间距不对/移动端未适配属常态), 优化方法与
    优化技能相同——真实数据跑一次, 把具体问题 (如"柱状图颜色和 KPI 卡片不统一调成同一色系"
    "标题区手机上太高降一下") 反馈给智能体, 几轮迭代后稳定。
  tags: [template, iteration, rule]
  task_ids: [T9]
```

## 第 8 部分 · 结语 (p198-p201)

```yaml
- id: p161
  title: 结语四心法总纲
  type: principle
  source_chapter: 结语
  source_quote: |
    "第一: 好食材比好菜谱重要……第二: 先开火，别等万事备……第三: 你掌勺，AI 打杂……第四: 吃到
    好菜，就把做法变成自己的菜谱。" (PDF p198-p200)
  summary: |
    全书收束的四心法: ①好食材比好菜谱重要 (技能好不好用最终取决于里面装的经验, SKILL.md 只是
    装盘容器); ②先开火别等万事俱备 (找到最烦琐的重复任务先写 20 来行跑一遍); ③你掌勺 AI 打杂
    (需判断的留给自己, 重复有规则的交给智能体; 角色从"自己动手"变为"把要求说清楚让智能体去干",
    人负责设计/判断/验收); ④吃到好菜就把做法变成自己的菜谱 (固化最佳实践)。菜谱 (书中的写法/
    结构/组合方式) 是死的, 厨艺 (面对从没见过的场景判断该不该做技能/拆几步/哪步给智能体) 是
    活的, 判断力靠动手踩坑反复修改积累, 阅读学不会。
  tags: [principles, mindset, summary]
  task_ids: [T3, T4, T6]

- id: p162
  title: 三次规则——做过三次即值得技能化
  type: rule
  source_chapter: 结语 (第四心法)
  source_quote: |
    "在日常工作中留个心眼: 每次你觉得'这事我做得挺顺'，就停下来想想，这个过程能不能固化成技能?
    做过三次的事，其做法就值得写成技能。" (PDF p200)
  summary: |
    技能化时机的经验阈值: 做过三次的事即值得写成技能; 配套触发信号——每次觉得"这事我做得挺顺"
    就停下来评估固化。与第3章三问 (频率/一致性/成熟度) 互补的快速判定口径。
  tags: [threshold, three-times, rule, skillification]
  task_ids: [T4]

- id: p163
  title: 反推菜谱法——从好样本倒推技能
  type: template
  source_chapter: 结语 (第四心法)
  source_quote: |
    "你吃到一道好菜，但不知道怎么做。没关系，把菜端给智能体'尝尝'，让它帮你反推菜谱。我的访谈稿
    技能就是这么来的……找了几篇写得好的访谈稿，让 AI 分析它们的共同点，再基于分析结果生成技能。
    第一版效果不好，我就告诉它哪里不对、方向该怎么调……你出标准，智能体出初稿，你修改——这个
    循环转几圈，技能就成型了。" (PDF p200)
  summary: |
    无从零编写能力时的技能生成法 (反推菜谱): 找几份高质量成品样本→让 AI 分析共同点→基于分析
    生成技能初版→逐轮反馈修正。循环式: 你出标准, 智能体出初稿, 你修改, 转几圈成型。与第4章
    写作风格技能四步 (喂自己写的文章) 同构, 差异在样本来源 (他人佳作 vs 自己作品)。
  tags: [reverse-engineering, template, samples]
  task_ids: [T6, T9]

- id: p164
  title: 复杂任务拆解下手规则
  type: rule
  source_chapter: 结语 (第二心法)
  source_quote: |
    "你想让 AI 帮你写公众号文章，一键从零到发布，以自己目前的能力还做不到，但把'写公众号'拆开
    看——搜集素材、拟提纲、写初稿、配插图、整理格式——每个环节都可以单独做成技能。拆一拆，总有
    能下手的地方。" (PDF p199)
  summary: |
    面对超出现有能力的复杂任务的规则: 拆开看, 每个环节单独做成技能, 拆一拆总有能下手的地方。
    起点: 手头最烦琐的重复性任务+先写 20 来行 SKILL.md 跑一遍 (能跑之后哪里不对一目了然,
    改进方向自然出来)。反模式: 卡在准备阶段 (花三天研究哪个智能体最好/纠结格式怎么写最规范/
    想一次做到完美)。
  tags: [decomposition, starting, rule]
  task_ids: [T3, T6]

- id: p165
  title: 技能不会过时——经验载体与模型换代解耦
  type: principle
  source_chapter: 结语 (关于这本书)
  source_quote: |
    "模型会换代，产品会更新，但技能不会过时。技能的本质是你的业务经验。GPT 迭代到第几代，Claude
    升级到第几版，你那份把销售数据分析成可视化报告的 SKILL.md 该怎么跑不会受影响。" (PDF p200-p201)
  summary: |
    技能资产的抗周期原则: 技能本质=业务经验, 与模型换代/产品更新解耦; 模型再聪明也得学各细分
    领域的做事方法, 而那些方法在使用者手里。行业印证: 主流厂商与工具均接入/兼容 Agent Skills
    开放标准。
  tags: [asset, longevity, principle]
  task_ids: [T2]
```

---

## 统计汇总

- 候选总数: 165 条 (p01-p165)
- 按章分布: 前言 p01-p05 (5) | 第1章 p06-p20 (15) | 第2章 p21-p45 (25) | 第3章 p46-p64 (19) | 第4章 p65-p82 (18) | 第5章 p83-p106 (24) | 第6章 p107-p137 (31) | 第7章 p138-p160 (23) | 结语 p161-p165 (5)
- 按类型分布 (实测): rule 87 / principle 28 / template 20 / checklist 20 / calculation 9 / framework 1 (p143 标 framework 属与 framework-extractor 的边界交叉, 内容为三阶段分析框架, 阶段 1.5 去重时裁定归属)
- 覆盖 task_ids: T1 (p05-p20) / T2 (p01-p45) / T3 (p46-p49, p164, p161) / T4 (p50-p52, p59-p64, p109, p162) / T5 (p43, p53-p58, p147, p148) / T6 (p01, p03, p09-p11, p14-p16, p25-p27, p45, p47, p48, p58, p64-p82, p163, p164) / T7 (p83-p106) / T8 (p102, p107-p137) / T9 (p49, p64, p68, p76-p82, p104, p106, p120, p121, p124, p130, p131, p138-p163) / T10 (p35, p39, p61-p63, p117, p122, p125-p127, p133-p136, p155) — 全部 T1-T10 覆盖
- OCR 校正记录: 授清楚/返清楚/抑清楚→捋清楚, 看站]道→看门道, 迁代/欠代→迭代, 躁坑/踩寺→踩坑, 荣谱→菜谱; 引文按语境校正后录入, 页码以 [[PDF pXXX]] 锚点为准
