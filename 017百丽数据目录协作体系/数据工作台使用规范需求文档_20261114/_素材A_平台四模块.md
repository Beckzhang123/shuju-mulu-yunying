# 素材A：平台四模块功能与机制清单

> 来源：/workspace/apps/data-gov-platform/ 工程文档（CLAUDE.md、intent/spec/plan v1.2→v3.0、incident）与源码（src/libs、src/views、src/panels、scripts/test_v240.mjs），及 /workspace/019_任务中心回退备份_20261114/README.md。每条注明出处；数量/键名/判据均自源码原样摘录。

## 1. 平台概览

- 应用名"数据工作台"，slug `data-gov-platform`，**当前版本 3.0.1**（app.yaml）。type: workspace，单面板入口 `./panels/console.js`，顶栏按钮挂载（app.yaml）。
- 技术形态：**单面板 React TSX 应用，零 npm 依赖**（React+CSS Modules，无 package.json/构建配置），Knodo workspace 面板形态（CLAUDE.md L3）。构建/发布走 javis:app-developer 流程（TSX → .build/panels/console.js → dist zip → 发布）（CLAUDE.md L13）。
- 设计基线："睿治OPT推理版设计 × 自家体系活样本"（顶栏副题，console.tsx）。
- 四模块导航（console.tsx NAV）：📊 驾驶舱（体系健康·三色分流）/ 🎛 任务中心（拖拽编排·实时验证）/ 👥 助理中心（业务·管理·分工）/ 🧰 能力中心（能力·知识·任务·模型）。侧栏底部固化"设计律"四条：资源禁止平铺·两级寻址｜人只看三类卡·三色分流｜交付必经人确认担责｜trace_id 第一天就有（console.tsx）。
- 顶栏资源计数 pill（REG_SUM，platform.ts）：15席 · 18技能 · 12知识库 · 158规则 · 13工序；规则锚 K16@commit · 断言锚 K18@A0。
- v3.0 启动时 `initRegistry(workspaceId)` 按空间初始化注册表，无存档则装百丽默认包（console.tsx）。
- 启动即跑健康基线：`node --experimental-strip-types scripts/test_v240.mjs`，健康样例末行 "🎉 41 通过 / 0 失败"；发布后必跑 `bash scripts/bind_and_verify.sh <appId>`（CLAUDE.md）。

## 2. 模块一：驾驶舱 Dashboard（src/views/Dashboard.tsx）

五区两列流式布局，数据看板通栏（intent_v1.4 §5）。

| 区 | 功能点 | 数据来源（platform.ts 常量，演示口径种子数据） |
|---|---|---|
| 区1 体系健康 | 1×M×N²×K×C 诚实公式五因子卡（每因子含 取值/指标/清零条件，乘法性质"1000×0=0"）+ 知识健康三指标 | FACTORS：1指挥者(1人,裁决吞吐2.6条/h)/M硅基专家(15席,复核FAIL率4.2%)/N²技能包(18技能,组合调用率61%)/K知识质量(12库,黄灯:叙词表层缺位)/C比较器(双检异源)；KNOW_HEALTH：活性83%(警戒≥60%)/时效率0落后/空库率0% |
| 区2 统一待办 | 派单+个人订阅两类；可勾完成、按 全部/派单/订阅 筛选；勾选域→自动生成该域新批次待办（六域 chips） | SEED_TODOS 6条（4派单+2订阅，如"第3.0批·处女地196表 预建S0域级剖析"）；域清单=DOMAINS 六域 |
| 区3 IM 互动卡片 | 决策卡点选选项→回执+"沉淀规则+1(R-D2)"；风险预警可升级/忽略；超支预警可确认；v2.3 起支持 input 型改参放行卡（"人可改AI入参后放行"） | SEED_IMCARDS 6张：3决策卡+2风险预警+1超支预警+1改参放行卡(im-6 挂载阈值改参) |
| 区4 数据看板（三页签） | 项目=九批战役表（批次/域/表数/状态/进度/死线）；成本=Token日预算已耗%+三档成本结构+单表成本+审计比；需求分析=域分布+批次趋势+需求-交付缺口 | BOARD_PROJECTS 9批；BOARD_COST：日预算1亿tokens/已耗63%/80%触发自动停P3转夜间、单表¥0.70→私有部署0(11-11起)、三档 重38%/中44%/省18%、审计件:交付件≈1:3(647:~200)；BOARD_DEMAND：四域 跨域1046/财务666/生产制造290/零售76，九批累计3,350表，缺口196表 |
| 区5 任务队列+三色+裁定 | 13态收敛9态看板；置信度三段分流条；裁定沉淀·失败字典 | STATES 9态（待确认/装配中/排队/执行中/等待澄清/重试中/失败待接管/已完成待审定/已交付，"已完成≠已交付，交付必经人确认担责"）；CONF：>0.8自动放行/0.6-0.8复核队列/<0.6拦截转人工；FAIL_DICT 4条；ADJ_STATS：吞吐2.6条/h、沉淀164条、直判率10.1%→100% |

- localStorage 键：`dgp-dash-${workspaceId||'default'}`（存 todos/subs/decided；Dashboard.tsx L13-29）。
- 数据口径：种子数据=自家体系真实在办演示口径，属预装包叙事，v3.0 明确不动（spec_v3.0 §3）。

## 3. 模块二：任务中心（Studio.tsx + FlowEditor + StudioCopilot + PackEditor）

发起人定性："任务中心是一个流程编排、资源编排的平台和能力中心，不是局限于当前的S0到S12的这些工序"（intent_v3.0 引原话）。四列布局（侧栏展开时 `210px 1fr 250px 336px`）。

### 3.1 左列：资源库
- 五页签 工序·席位·技能·知识·工具（带实时计数徽章），卡片可点击或拖拽（Studio.tsx）。
- 席位按 role 分六组：指挥组/工序组/质检组/修复组/机动组/服务组（GROUP_NAME）。
- 左列顶部 🧩资源包 按钮打开 PackEditor（v3.0）。

### 3.2 中列：参数卡 → 流程编排（上）→ 画布（下）（v2.5.1 布局）
- **参数卡**（吸顶）：任务名/表数/域下拉(六域)/分片/死线 + 场景一键按钮（挂载批/轻量批/全检）+ ↩撤销 + 清空 + 状态徽章（`已发布 vN`绿 /`草稿`灰，title 注明"生产跑此版/编辑中——发布后生产指针锁定"）+ AI共创开关 + K19估窗实时数。
- **FlowEditor 流程编排模块**（v2.5.0，可编辑节点链）：
  - SVG 节点链：入口三路胶囊（@Mika分拣/Autopilot定时建单/看板哨兵催办）→ 工序节点（边框=三色置信、选中=绿色虚线框、悬停 title 看五件套、点击选中并联动AI上下文）→ 箭头绿字=产物信息流 → 三道闸徽标 FLOW_GATES={S6:闸①互证, S9:闸②抽检, S10:闸③终审} → 发布交付端点。
  - ＋节点面板：内置工序 ∪ 自建 CX 节点（命名自建，id 自动 CX-1/CX-2…，duration_min 默认45、产物"待定产物"），插入到选中节点之后；重排 ◀▶；检视器全字段编辑（名称/产物=内置存覆盖⟲可还原/档位/席位/技能/知识/工具 chips/规则锚输入）；与画布·八门·沙盘·AI共创·撤销共用同一 OrchState 状态源（联动天然成立）。
  - v2.5.0 行为变更：建站改**插入序**（不再按注册表强排序），重排在流程编排模块做（engine applySteps 注释+G1用例）。
- **画布**（拖拽编排）交互十项（intent_v2 §三，源码逐项落实）：
  1. 工序卡**单击即建站**（不需要拖）；2. 资源卡单击进入**挂载模式**：顶部🧲横幅+所有可落槽位呼吸发光（slotReady）；3. 站点级智能落点（拖资源到站点卡片任意位置归位对应槽）；4. 画布边缘自动滚动（上下60px内 ±14px）；5. ESC/点空白取消挂载；6. 空槽幽灵提示"拖入/点选"；7. 撤销最近12步（histRef，**存变更前快照**修 off-by-one；AI批量落图=一次快照一次undo整批回退）；8. 每站 ⟲ 还原默认五件套；9. 站点头部三色置信徽章（confOf：无席=黄"未配席"；dual站模型同源/缺席=红"<0.6 拦截"；无规则=黄"复核"；否则绿">0.8"）；10. 槽位芯片 hover 删除态（✕解绑）。
- localStorage 键：`dgp-studio-${ws}`（OrchState 全量）。

### 3.3 右列：验证与发布
- 八门实时验证（percent% + passed/8，逐门✅/❌+detail）。
- ▶沙盘（估窗+K19实测带+🔴🟡问题清单）；📄派发单预览（markdown 表：工序×主责席×模型档×技能×知识@版本×规则×工具×产物，头部含规则锚K16@commit/断言锚K18@A0-20261110）；🧀生成发布命令（multica CLI 命令序列，八门<100%禁用；父单+子单 --stage 1..N --assignee 首席位，默认受理人=heuristics.defaultSeat=catalog-lead）。

### 3.4 🧩资源包管理 PackEditor（v3.0，Modal）
- 六区行内 CRUD：工序模板/席位（智能体）/技能/知识/工具/场景（名称=工序ID串）+ 红线（增删改名）+ 域（增删）。
- 工序模板字段：id/名称/产物/分钟/档 + 五个特征标志复选（双签/质检闸/断言/域包/T5终审）；行尾 `{ }` 高级 JSON 行编辑（任意字段补全，如席位默认组/知识锚/规则/工具）。
- 顶部操作：包名编辑｜资源计数徽章（工序N·席N·技N·知N·器N·场景N·红线N·域N）｜⇩导出包JSON｜⇧导入包JSON｜⟲恢复百丽默认包（二次确认，"当前自定义将丢失"）。
- 设计律：每次编辑即 `mutateReg`（重建派生映射+持久化），全平台（画布/流程编排/AI共创/@联想）即改即生效（PackEditor.tsx 头注）。

### 3.5 共创侧栏 StudioCopilot（详见 6.4）
侧栏头部：大脑徽章（`LLM:模型名` 或 `内置转译`）+ 状态徽章（草稿/已发布vN）+ 🧭plan/🔨build 双模开关 + ⚙设置 + ✕关闭；输入行置顶防宿主聊天条遮挡（CLAUDE.md；v2.5.3 修复）。

### 3.6 旧视图残留
`src/views/Orchest.tsx`（v1 指令式编排台：四层裁决泳道/工序链置信度/编排指令台/技能选择器）在 v3.0.1 已不被 console.tsx 引用（被 Studio 取代），代码仍在库中。

## 4. 模块三：助理中心 Experts（src/views/Experts.tsx，AssistantCenter）

- **三分类**（ASSISTANT_CATS，platform.ts）：
  - 业务助理（biz）：面向业务侧，**暂无席位、预留扩展**（空态引导"点右上＋创建助理"）；
  - 管理助理（mgmt）：指挥组3席 catalog-lead/architect/vice-lead-quality（调度·裁决·把关）；
  - 分工助理（division）：12席，五子组=工序执行6（table-profiler/meta-completer/object-matcher/logic-modeler/mount-matcher/template-formatter）+ 质量闸门2（qc-auditor/qc-2）+ 修复2（fix-runner/fix-runner-2）+ 机动1（flex-executor-2）+ 服务1（Mika）。
  - 页签计数=内置席+自建数动态显示。
- **创建/编辑助理 Modal**（对标 Multica agents-create，intent_v2.1）：名称*（工作区内唯一）/描述（"给团队看的简介，不进入提示词"）/分类/模型（9款下拉，带档·用途）/Skill 多选 chips/绑定知识 chips/指令（五要素模板：职责边界/先检查/允许改/结果提交方式/何时需确认）/开场建议≤3条{label,prompt}（选中仅填入输入框不自动执行，Multica 同款语义）/Access 三档（仅自己/整个工作区/指定成员）/并发上限默认6。
- 卡片三分态：内置原装 / 内置已改（override 徽章，⟲恢复默认）/ 自建（可删🗑）。
- localStorage 键：`dgp-agents-${ws}`（存 customs+overrides）。

## 5. 模块四：能力中心 CapabilityCenter（src/views/CapabilityCenter.tsx）

四子库（SUBS）：🧩能力库（"11域入口·能力卡"，18项）/📚知识库（12项）/📋任务库（"13态·CLI审计线"，7项）/🧠模型库（"网关白名单·三档"，9项）。左栏定位语："能力(怎么做)·知识(凭什么)·任务(做什么)·模型(用哪个脑)"。

- **能力库 SkillMarket**（对标 Multica Skills，v2.1）：分域路由入口两级寻址 SKILL_DOMAINS D0-D11 共12域（治理咨询/元数据/数据标准/数据质量/数据模型/数据资产/元技能7域有卡；数据集成/开发/主数据/安全/生命周期5域预留）。注意：导航副标签写"11域"，SKILL_DOMAINS 实为 D0-D11 十二条目[两处口径并存，待PRD统一]。新建技能编辑器：技能名*/描述三段式（【做什么】【何时用我】【NOT for】负触发）/所属域/形态四档（SKILL包/CLI命令/MCP工具/混合）/SKILL.md 五项正文模板（适用场景/开始前检查/执行步骤/结果提交形式/停止并向成员确认的情况）/支持文件（references/templates/scripts，回车添加）/版本。内置卡带"内置·托管"标，编辑=override+⟲恢复默认（对标 refresh 反向）；自建可删。localStorage 键 `dgp-skills-${ws}`（customs+overrides；也被任务中心"一键固化为技能"写入）。
- **知识库 Knowledge**（v2.4 口径）：AI数据资产目录全量编排——顶部双分区：训练资产（单标签=训练数据集）/推理资产（三标签=事实数据/事理模型/推理结果），支持 URL 深链 #infer/#fact/#model；左=九域三级可折叠树（L1域/L2主题域/L3锚点，计数徽章，L3 行带 训/RAG 标，"选L1=向下拆分/选L3=向上汇总源"）；右=知识页挂接框（四类 frame，条目=知识页，点击看要点详情含来源与更新时间）+ 锚点 L4 全量列表（随 scope 联动+搜索，详情=训练/事实/事理/推理四格全量+L5细粒度）。数据源 src/libs/catalog.ts + catalogL4.ts + knowledgeMount.ts（git log v2.3.0："L1九域/L2×61/L3×291锚点全量，源014目录定稿五列表V3.0"）。
- **任务库 TaskCenter**：任务列表（TASKS 7条，含状态/进度/三色计数/trace_id/死线）+ 任务详情：四列装配表（步骤×专家(主责席)×技能×知识挂载×产出）+ CLI 契约五段式调用流水（code/data/meta.trace_id/auth_subject/cli_version）+ 失败待接管时停止报告（三节：①仍失败项②已尝试修复③阻塞点判断；三红线："不在无checker输出时报成功/不弱化检查求绿灯/不改checker白名单"）。
- **模型库 ModelLibrary**：私有网关白名单 9 款（llm-gateway.belle.net.cn，白名单外一律403硬锁）；三档纪律"判定/质检用重档·工序中档·修复/机动省档·夜巡最省(R-O4)"；切换三铁律"下一张新派单生效/三波渐切48h/切后首批抽检25%→50%"；每款显示用途/在用席位映射/准入状态。

## 6. 核心机制详单

### 6.1 八门 V1-V8（engine.ts validate()，GATE_DEFS）

| 门 | 名称 | 判据（源码原样） | 通过条件 |
|---|---|---|---|
| V1 | 完整性 | 每站有主责席 | 选中工序数>0 且无缺席站点（detail: `缺主责席: …`） |
| V2 | 能力绑定 | 技能+断言齐 | 模板带 skills 的站都已绑技能，且 `needAssert` 站规则含 `AS-` 或"断言"字样（hasAssert） |
| V3 | 版本锚 | 知识带版本 | 所有绑定知识 `kk.version` 非空（detail: `缺版本: S:id`） |
| V4 | 存在性 | 要素在册 | 席位/技能/知识均在注册表 map 中（知识例外白名单：`官方模板原件`） |
| V5 | 异源纪律 | 闸门异源 | dual 站：双签两席且模型互异（`双签须两席且不同模型(R-U30)`）；qaGate 站席位与 phase='produce' 面席位无交集（R-U45） |
| V6 | 可行性 | K19估窗≤死线 | 估窗 total_h ≤ 死线余量（未设死线仅估窗不拦截） |
| V7 | 齐套性 | 模板随S8挂载;分片达标 | 表数≤200 或 分片≥3（`>200须分片≥3`） |
| V8 | 红线确认 | 红线逐条确认 | 已确认数=注册表红线总数 且 有工序（默认包 5 条） |

- 汇总：`percent = round(passed/8×100)`；发布门槛=100%（见6.3）。八门领域规则由工序特征标志驱动，不再写死 S 编号（spec_v3.0 §1）。

### 6.2 沙盘预演 P1-P9（engine.ts simulate()）

| 项 | 级别 | 关联门 | 判据（源码原样） | 依据/建议 |
|---|---|---|---|---|
| P1 | red | V7 | `${表数}表>200未分片` | K19硬约束→设分片3 |
| P2 | red | V5 | dual站`双签同源/缺席，互证失效` | R-U30→双签两席配不同档模型 |
| P3 | red | V5 | `质检席…兼任生产席` | R-U45→换席位与生产面异源 |
| P4 | yellow | — | finalManual站(S4)`未显式设T5终审通道` | SP2(≤1‰)→规则含T1-T6通道+T5终审人工 |
| P5 | red | V2 | ≥2个needAssert站`断言绑定不一致，口径差事故重演风险` | MUL-129→统一锚定断言库同版本 |
| P6 | yellow | V3 | 知识`无版本锚(快照时效)` | R-U8→绑知识时带@版本 |
| P7 | yellow | V6 | `估窗Xh>死线余量Yh` | SP7死线收敛→加分片/并行席或顺延死线 |
| P8 | yellow | — | 设域后 wantsDomainPack 站`未挂域上下文包,起跑慢` | T09→绑知识 domain-pack |
| P9 | yellow | V6 | `估窗落在同类批实测带[low~high]h之外` | K19实测D1-D4→复核分片/并行度或按实测带调死线 |

- K19 估窗公式（estimateWindow）：轮次 `rounds=2+dbs/6`（非跨域域×0.6）；负载 `load=max(1, tables/shards/100)`；`total_h = Σ工序时长/60×load + tables*4/60*√rounds/并行席数 + 2`。
- 基准带（baselineBand）：对 heuristics.k19Points 四点 [76,13.0],[72,8.0],[292,13.0],[224,11.0] 线性回归拟合，带=fit×0.6~fit×1.4。
- 输出：按站 SimEvent 序列（时间轴/时长/席位/档位）+ 末站"发布交付"事件（2.0h，defaultSeat）；`blocked=存在red问题`；结果经通道③回流对话侧栏。

### 6.3 发布≠绑定与五步防线

- **publish()（engine.ts）**：画布无工序→拒；八门<100%→拒并列出失败门；通过→version+1、buildSnapshot 装配 DSL、`md5=tinyHash(emitDsl)` 指纹回写、`st.status='published'`、`st.pub={version,at,dsl,md5}`。**生产指针锁 st.pub：发布后继续编辑只动草稿，不污染已发布快照**（spec_v2.4 §6；E组用例守门）。
- **发布评审卡（raisePublishCard）**：八门未全绿→⛔拦截；已有 publish 卡不重复发；卡体=`N站｜八门%｜四件套：席位x/技能x/知识x/工具x｜md5`；schema=choice（确认发布 vN/再改改）；人答"确认发布"才执行 doPublish→发布+快照入台账（StudioCopilot.tsx）。
- **发布台账**：saveLedger 存 localStorage `orch-console-ledgers-${ws}`（注意：无 dgp- 前缀，engine.ts ledgerKey），上限 20 条，记录 ts/task/manifestMd5/manifest/version/dsl。
- **五步防线（bind_and_verify.sh + incident-20261112-未绑定.md）**：①validate ②publish（POST /api/v1/apps）③bind（POST /api/v1/workspaces/{ws}/apps）④verify（avail=USABLE + 路由200）⑤本地渲染截图——五步缺一不可。
- **事故教训**：v1.0.0 发布成功但空间内完全不可见不可用；根因=发布≠绑定（PRIVATE 应用入库后必须绑定到工作空间）+ 未验证可用性即宣布交付；修复 binding cmwdgj4iv09wf68pgjzgvef05（USABLE，路由200）。
- 台账三通道沉淀（E4）：⧉复制到画布（DSL→新草稿）/ 💾另存为模板（`dgp-wf-tpls-${ws}`，上限20）/ ⚡一键固化为技能（写 `dgp-skills-${ws}` customs，SKILL.md 执行步骤=发布流程脊柱线）。

### 6.4 AI共创四段闭环（对话共创→画布精修→门禁发布→历史沉淀，intent_v2.4）

- **PlanStep 中间表示**（copilot.ts，共11种；spec_v2.4 §2 写10种为设计稿，代码增 inherit）：setTask（含 tables/domain/deadline/shards 参数提取）/addStation/delStation/bind/unbind/setTier/applyScenario/simulate/publish/inherit/ask。
- **三大脑**（v2.5.2 起；侧栏⚙说明文案）：
  ① 内置文法 RuleBrain（默认，离线）：关键词+指令文法路由；置信分级 精确0.95/名称精确0.9/模糊0.75；**<0.6 一律降级 ask 决策卡**，不擅自执行；
  ② 网关直连 LLMBrain（可配）：OpenAI 兼容 /chat/completions，temperature 0.2、max_tokens 8000；系统提示=输出契约（仅输出一个JSON对象）+PlanStep 种类+注册表摘要+当前画布摘要+疫苗；返回→parseValidate→无效带错误重试1次→仍失败回退 RuleBrain 并附 fallbackNote；（百丽网关 llm-gateway.belle.net.cn 实测服务端200但无CORS头，浏览器直连会被拦并自动回退）
  ③ 🧠宿主AI代驾（推荐，免key免CORS）：buildHostPrompt 把转译任务（输出契约+画布上下文）经 `__KNODO_API__.chat.fill` 填给平台AI；回复 JSON 整段贴回输入框（以 `{` 开头自动识别）→parseHostJson→同一 parseValidate→疫苗→diff 流水线（confidence 0.85）。
- **三通道联动**（spec_v2.4 §4）：①对话→画布：build 态出 diff 预览卡（stepsToLines 变更清单），【应用到画布】=一次 commit 包执行全部 steps（共享12步撤销栈，一次undo整批回退）；②画布→对话：点站点卡头部设为"当前上下文 ST-x"，输入框 @ 触发四类资源联想 chips（截8条）；③运行→对话：沙盘结果按站点回流 run-event 卡（✅/⚠️/❌+八门分），红黄卡带【🔧让AI修】=autoRebind 生成修复建议（同样是建议不直接改）+【应用修复】。
- **plan/build 双模式**：plan=只出计划不出图（"规划/方案/怎么做"语气自动切plan）；build=diff确认后落图。
- **平台错误疫苗 vaccines()**（4条）：①工具疫苗：某站已挂≥3件工具再加→过载警告(KISS)；②档位疫苗：S6/S9 双签闸门站设省档→R-U30警告；③异源疫苗：生产面席位再任质检→R-U45警告；④质检疫苗：表数>200且工序集无质检闸站→K19建议。
- **parse-validate 流水线**：工序不在册(且非自建)/bind 目标站不在画布(addStation 先行则合法)/资源不在册/场景不存在/沿袭关键词空/域不在册——均拒绝并给行级错误。
- **决策卡 PendingCard**（engine.ts）：`{id,title,body,source:'copilot'|'run'|'publish',schema(choice|input|confirm),createdAt}`；存 `st.pending` **随 OrchState localStorage 持久化="审批等待=引擎持久状态"的前端等价物**（刷新/重开面板不丢）。触发点：低置信澄清/红线步骤评审/模拟红灯人工裁定。Dashboard ImCard 同步升级 schema 驱动（choice/input/confirm 三型）。
- **资源重编排 autoRebind**（engine.ts）：只补空缺/纠红线不覆盖人工设定——补默认席/dual复位异源席位组/模型档自动配(席位档去重×拼接)/域包自动挂载(domain-pack@内容寻址)/assertAnchor 统一锚定断言库(K18@A0-20261110→显示版本前缀)；发布时会再执行一次。
- 对话历史上限 200 条（`dgp-copilot-${ws}`）；网关配置 `dgp-copilot-cfg-${ws}`，key 掩码显示（前3+****+后4，maskKey），永不回显完整值。
- 铁律总纲：**大脑只转译不决策**——一切 steps 落画布前必经人确认（diff 预览），publish/ask 必经决策卡（copilot.ts 头注）。

### 6.5 注册表数据化（registry.ts，v3.0）

- **类型清单**：SeatDef/SkillDef/KnowDef/ToolDef/ModelDef{id,tier,use}/WFDef/ScenarioDef{name,ids}/RedlineDef{id,name,desc}/Heuristics{defaultSeat,qaStations,k19Points}/RawRegistry{packName+九类数据}/Registry（派生映射 wfMap/seatMap/skillMap/knowMap/toolIds/knownKnows）。
- **WFDef 特征标志语义**（registry.ts 注释，括号=百丽包原对应工序）：
  - `needAssert?`：该站出件须锚断言库（原S8/S9）
  - `qaGate?`：质检闸，席位不得与生产面重叠（原S9）
  - `wantsDomainPack?`：自动挂域上下文包（原S0）
  - `finalManual?`：终审人工通道工序，规则须含T5（原S4）
  - `assertAnchor?{id,version}`：统一断言锚（S8/S9→K18@A0-20261110）
  - `phase?: 'produce'|'qa'|'other'`：produce=生产面（qaGate 异源校验的对立面）；百丽包 S9=qa、S11/S12=other、其余=produce
  - `dual`（WF 原有字段）：双签互证（S6/S9）
- **活动注册表**：`initRegistry(ws)` 从 localStorage 读，无则 bellePack()；`reg()` 懒初始化（node/无storage 环境回退预装包不触storage）。
- **CRUD**：`mutateReg(fn)`（改完重建派生映射+持久化，全UI即改即生效）/`restorePack('belle')`/`exportPack()`（JSON缩进2）/`importPack(json)`（校验：workflows/seats 必须为数组、工序缺 id/name 拒绝、duration_min 默认30、tier 默认'中'、heuristics 缺省回填默认值）。
- **铁律**：引擎/大脑/视图一律经 reg() 取数，**禁止直接 import elements.ts**（它只是预装包数据）（CLAUDE.md L27）。残留：StudioCopilot.tsx 仍直接 import WF_MAP/SEATS/SKILLS/KNOWS/TOOLS 用于 @联想与上下文标签[待核：v3.0 换源未尽处]。
- **localStorage 持久化键全表**（前缀 `dgp-`，按 workspaceId 隔离；无 ws 用 'default'）：
  `dgp-registry-${ws}`（注册表）/`dgp-studio-${ws}`（编排状态OrchState含pending/custom/meta/pub）/`dgp-copilot-${ws}`（对话历史200条）/`dgp-copilot-cfg-${ws}`（网关配置）/`dgp-dash-${ws}`（驾驶舱待办/订阅/回执）/`dgp-agents-${ws}`（助理 customs+overrides）/`dgp-skills-${ws}`（技能 customs+overrides）/`dgp-wf-tpls-${ws}`（自定义模板20）；另有 engine 台账键 `orch-console-ledgers-${ws}`（20条，**无 dgp- 前缀**）。
- 非目标（本版不做）：服务端/多人共享注册表、包市场、字段级数据映射、DSL schema 升版（spec_v3.0 §3）。

### 6.6 YAML DSL（dsl.ts，dgp-workflow/1）

- 版本标识 `dsl: "dgp-workflow/1"`；parse 遇不支持的 DSL 版本→第1行报错。
- **WorkflowDsl 结构**：dsl/meta{task,status,version,publishedAt,md5}/params{tables,domain,shards,deadline,dbs}/redlines/custom（自建工序表）/stations（id+name+outputs）/bind（每站五件套）/gates{percent,passed}/**manifest**。
- **manifest 资产四件套**（实为六数组，去重汇总全画布）：seats/skills/knowledge{id,version}/rules/tools/models（models 由席位→seatMap.model 推导）。
- **受限子集**（spec_v2.4 §6"设计律"）：2空格缩进块式、`- ` 序列、双引号字符串；标量仅允许 双引号串/数字/布尔/null/[]/{}；越界→`YAML第N行: 不支持的标量`行级报错；emit 确定性键序（bind 键排序）。
- **往返恒等铁律**：emit↔parse 必须 deepEqual（D组用例守门）；CLAUDE.md L22："DSL 只有 emit↔parse 往返恒等才能加字段"。
- **custom/meta 段**：自建 CX 工序随 `custom` 段固化；内置工序改名/改产物随 `stations` 段 name/outputs 固化（导入时回填 st.custom/st.meta；H3用例：发布包可复原自建节点与覆盖）。
- **importFromDsl**：工序不在册且不在自建工序表→拒（H4"野节点"用例）；席位/技能/知识/工具不在册→拒；导入成功→status='draft'、pub=null（发布DSL导入即新草稿，F1用例）。
- 导出文件名：`{task}-v{version}-{status}.dgp.yaml`（dslFileName）。

## 7. 铁律与红线

**工程铁律（CLAUDE.md"铁律"节，5条原样）**：
1. 大脑只转译不决策：copilot 产 PlanStep，落画布必经 diff 确认；publish/ask 必经决策卡（`st.pending` 随 localStorage 持久化）。
2. 发布≠绑定：publish() 只落快照；生产指针锁 `st.pub`，继续编辑只动草稿；上线仍走 bind_and_verify 五步防线。
3. 修代码不修测试（同错二犯即写入本文件）。
4. localStorage 键前缀 `dgp-`（按 workspaceId 隔离）；网关 key 永不回显完整值。
5. DSL 只有 emit↔parse 往返恒等才能加字段（D组用例守门）。

**质量纪律**：eval 用例数只增不减；失败=改代码不是改测试（CLAUDE.md L10）；改任何 libs/*.ts 后必跑纯逻辑 eval。

**事故教训**：
- incident-20261112-未绑定：发布≠绑定事故（见6.3）；代码无罪的证明方式=本地全真渲染（平台同构构建+真React18渲染台截图）。
- v2.5.3 点击失灵事故（git log 61d95a85）：宿主工作空间聊天条覆盖面板右下区（elementFromPoint 实证命中宿主层），发送/输入点击被截走；修复=侧栏 CSS order 重排（输入行/待办卡/台账上移）+消息区底垫170px。教训：面板内交互必须真浏览器命中测试。

**业务五红线（REDLINES，预装包数据，V8 门逐条确认）**：
1. 零写库——一切结论留证据可复查，不直写平台；2. 闸门异源——R-U30/R-U45：干活的不自验，双签两席不同模型；3. T5终审人工——新建对象终审永远人工，人工率≤1‰；4. 断言不空转——断言在库≠被执行，出件必逐条报已调/未调；5. 拍板落规则——R-D2：拍板不落规则等于白拍。

## 8. 质量基线

- **eval**：`node --experimental-strip-types scripts/test_v240.mjs`，**41 通过 / 0 失败**（健康样例，CLAUDE.md）。分组（test_v240.mjs）：
  - A组×11：RuleBrain 转译（建任务参数提取/规划语气→plan/加工序/模糊匹配/多义降级ask/绑技能两种语序…）
  - B组×3：parse-validate（目标站不在画布/资源不在册/addStation先行则合法）
  - C组×2：平台错误疫苗（工具超限/双签省档+缺质检）
  - D组×3：YAML DSL 往返（emit→parse deepEqual含四件套/非法文本行级报错/越界标量拒绝）
  - E组×4：发布状态机（空画布拒绝/八门未全绿拦截/发布成功快照隔离…）
  - F组×3：导入/沿袭（发布DSL→新草稿/坏DSL不落地/沿袭复刻终态）
  - G组×2：applySteps（插入序保持+绑定生效/publish永远deferred）
  - H组×4：v2.5 流程编排（自建空五件套起步/自建+覆盖全链不崩/DSL往返含custom+meta/野节点拒绝）
  - I组×3：宿主AI代驾（回贴合法JSON出diff/垃圾报错不落地/提示词带契约+原话）
  - J组×6：v3.0 注册表（自定义工序AI命中/双签泛化/qaGate泛化/导出导入往返/恢复默认/空特征包不误报）
- **真浏览器回归要求**（plan_v3.0 第9步、spec_v3.0 §5）：agent-browser 实测——资源包改技能名→左列/检视器/@联想三处同步；AI共创全链（fill→发送→diff→应用）复测；全屏资源命中。
- **发布验收**：构建→eval→validate→提交→上传绑定→真浏览器回归，发布后必跑 `bind_and_verify.sh <appId>`（USABLE+路由200）。

## 9. 版本演进与回退史

**v1→v3.0 主线**（git log 逐条，一行带过）：
- v1.0 standalone 首发（睿治OPT推理版设计×自家体系六模块）→ 发布未绑定事故+五步防线 → v1.1 单面板化（standalone不可用转workspace面板）→ v1.2 拖拽编排画布Studio → v1.3 深空玻璃视觉+更名"数据工作台" → v1.4 驾驶舱五区 → v1.5 助理中心三分类 → v1.6 能力中心四库（导航收敛四模块）→ v1.6.1 编排画布更名任务中心。
- v2.0 浅色专业SaaS皮肤+任务中心交互十项重做 → v2.1 对标Multica三模块自由编辑（助理/技能编辑器+知识库目录化）→ v2.2 知识库重构为华为AI数据资产目录 → v2.3 定稿树（L1九域/L2×61/L3×291）→ v2.4.0 AI共创四段闭环+知识库AI资产目录全量编排 → v2.4.1 流程脊信图 → v2.5.0 流程编排模块（可编辑节点链）→ v2.5.1 布局对调（流程编排移画布上方）→ v2.5.2 宿主AI代驾（第三大脑，CORS被拦改外部对话大脑+本地执行API）→ v2.5.3 AI共创点击失灵修复。
- v3.0.0（3a3c52a3）注册表数据化升维：通用流程×资源编排平台，百丽包降级默认预装包，八门特征标志化，PackEditor 上线；eval 41绿（基线35零回归+J组6）。

**v4/v5 推翻重建与三次回退**（git log + 019/README.md）：
- v4.0.0（c167b546）ChatCanvas：任务中心推翻重建为"一个聊天框+一块自由画布"（ProcessOn AI绘图模式），撤左列资源库/槽位画布/右列验证；图形层随YAML DSL固化。
- v5.0.0（7b9d2229）推翻令②：直接复刻ProcessOn流程图绘制能力（形状库/自由画布/工具条/属性面板），**AI共创与编排体系全部退场**；v5.0.1 预置示例图；v5.1 AI改图对话框+drawcmd命令层；v5.2 对话成图（fdraw.json文件回声）；v5.3 对话框接真大模型（智能路由+chat.send直投专职智能体，eval 50用例）。
- **三次回退（2026-11-14，/workspace/019_任务中心回退备份_20261114/README.md）**：
  1. v5.3.0(cdaeae7f) → v2.5.0(e56d320b)；
  2. v2.5.0 → v2.4.1(c6acb378)：v2.5.0提交于13:00:43比13:00晚43秒，严格快照取v2.4.1；eval 28通过/0失败复现基线；
  3. v2.4.1 → **v3.0.0(3a3c52a3)**：ProcessOn引入起点是v4.0.0，无ProcessOn的最后提交即v3.0.0；eval 41通过/0失败复现；v3.0.0特征=registry.ts/PackEditor回归、FlowCanvas/drawcmd不存在。
- **现状=v3.0.x 基线**：工作区 app.yaml=3.0.1；v5.x 遗产备份于 019 目录（data-gov-platform-source.zip + 画布对话/画布同步.fdraw.json 副本），恢复法 `git restore --source=<commit> --worktree -- apps/data-gov-platform`。

## 10. 预装百丽包数据概要（registry.ts bellePack() ← elements.ts）

- 包名：**百丽数据目录重构包**（packName）；heuristics：defaultSeat=catalog-lead、qaStations=['S9']、k19Points 四点。
- **工序模板 13 道（S0-S12）**：S0 域级表剖析(30min,中,wantsDomainPack)｜S1 元数据补全(60min)｜S2 表画像(60min)｜S3 实体归属L4(90min,重)｜S4 对象归属L3(90min,重,finalManual)｜S5 建模专家会审(90min)｜S6 双法互证(45min,重×2,dual)｜S7 定挂载方案(90min)｜S8 填两张导入表(45min,needAssert)｜S9 全量质检(120min,重+省,dual+qaGate+needAssert,phase=qa)｜S10 交付检查(30min,重)｜S11 复检返工(60min,省)｜S12 复检裁定(30min,重)。每道带默认五件套（席位/技能/知识@版本/规则/工具/档/时长/产物）。
- **席位 15**（role分组）：catalog-lead 正队长·判定面总控(重,Qwen3.5-122B-A10B)｜architect 副队长①·执行面｜vice-lead-quality 副队长②·质量修复面(中)｜工序专员6：table-profiler画像/meta-completer补全/object-matcher判定(重)/logic-modeler建模/mount-matcher挂载/template-formatter填表(均中)｜qc-auditor 质检员①·首席(重)｜qc-2 质检员②·交叉(省)｜fix-runner/fix-runner-2 修理工①②(省)｜flex-executor-2 机动席②(省)｜Mika 前台幕僚长(重)。
- **模型 9**（白名单）：Qwen3.5-122B-A10B(重,判定/指挥/质检)｜Qwen3-235B-A22B-2507(重旗舰,纯深度推理)｜Qwen3.6-35B-A3B(中,量产并发10)｜Qwen3.8-27B(省,精确执行/交叉终检)｜Qwen2.5-32B-Instruct(中稳健)｜Qwen2.5-VL-32B-AWQ(视觉,截图核验)｜Qwen3-Embedding-0.6B+Qwen3-Reranker-0.6B(非对话,S3向量索引/召回精排)｜StartLux-Decision-v1.1(裁定试点,裁定卡预筛)。
- **技能 18**：table-profile表画像｜metadata-completion补中文名｜semantic-catalog-match语义匹配(召回)｜business-object-identification业务对象判定｜l4-merge实体合并｜catalog-mount挂载定位｜bdc-template-filling填标准表｜bdc-official-rules-digest平台校验速查｜human-adjudication-list写拍板清单｜scope-diff-tagger范围核对｜system-architecture-design队伍设计｜decision-card决策卡｜mention-instant-reply点名秒回｜kongzhilun-methods控制论方法卡｜verification-skill-template验证五步｜biz-interview-asking业务访谈提问｜interview-adjudge访谈归纳挂载｜stage-dispatch-template台前发单。
- **知识 12**：K01目录锚点@614(L1×9/L2×51/L3×453)｜K02 BI口径材料(华为封装p32-47)｜K03表画像基准v2-20261103(591表×10列)｜K04混合目录20261103(47,375行×27列)｜K05词根词典776条-8域｜K06补全成品20261103(56,654行×10列)｜K14质检三包(K16@commit)｜K16规则正本@commit(158条定义段)｜K18断言库A0-20261110(AS-01~23)｜K19吞吐基线V1(轮次≈2+跨库/6)｜domain-pack域上下文包@内容寻址(5域JSON+2654行索引)｜evals-golden evals黄金集(35用例)；另有注册白名单项"官方模板原件@现行口径"（S8默认挂载）。
- **规则族 6 族共 158 条**：R-N命名归位族36｜R-A挂载裁定族63｜SP工序强化族7｜R-D交付红线族2｜R-O成本优化族4｜R-U通用纪律族46（锚均 K16@commit / 通用执行纪律.md）。
- **断言 23 条**：AS-01补全率100% ~ AS-23判据对终态求值（K18 断言库全表）。
- **工具 10**：T01 multica CLI(任务总线)｜T02工程仓库git(产物真源)｜T03 Python3+pandas(断言执行底座)｜T04 Workflow Handoff(in_review自动派检)｜T05 Autopilot(定时触发)｜T06 Javis env-var(凭证灾备)｜T07机械面全量检查(八类机械检查)｜T08键索引切片(大件切片)｜T09域上下文包(同域共享包)｜T10飞书直投(停摆上报)。
- **模板 8**（TPLS）：TPL-L3 L3变更申请(9列,必填)｜TPL-L4L5(12列,必填)｜TPL-DISPATCH派发单V1.3(必填)｜TPL-STAGE台前发单V1｜TPL-CARD决策卡六段｜TPL-SELF自证件5列｜TPL-NOTARY公证件三件套｜TPL-6Q六问契约。
- **场景 3**：挂载批=S0~S10(11站)｜轻量批=S1,S8,S9(3站)｜全检=S0~S12(13站)。
- **红线 5 / 域 6**：见第7节；域=零售/财务/生产制造/信息科技/商品采购/跨域。
- 另有知识分层（platform.ts KNOW_LAYERS）：L1精建层(K01,K02,K03,K05,K16,K18,K19)/L2聚合层(K04,K06,K14,evals-golden)/L3私域层(domain-pack)。
