# spec_v2.4.md — 任务中心 AI 共创编排 v2.4.0 设计规格

> Stage 2 ｜ 2026-11-13 ｜ 输入：intent_v2.4.md + 侦察报告（HEAD=40716a37）+ SDLC/安全约束
> 标注 ★矛盾关注点 = 设计中已识别并给出裁决的张力点，评审时重点看

## 1. 模块总览

```
Studio.tsx (任务中心画布)
├── 顶栏新增: [plan/build 双模式开关] [状态徽章 草稿|已发布vN] [发布] [导出YAML/导入YAML] [⚙大脑设置]
├── 右侧共创侧栏 CoPilotPanel (可折叠, 默认展开)
│   ├── 对话流 (chat 消息×4类: user/ai/plan/diff/run-event/decision)
│   ├── 三通道: ①对话→画布(diff预览→确认落图) ②画布→对话(选中站点注入上下文+@资源) ③运行→对话(模拟事件回流)
│   └── ⚙ 大脑设置 (网关地址/key/模型, 双模切换)
└── 画布内: diff 预览浮层 / 呼吸槽建议高亮 / 问题站点"让AI修"气泡

src/libs/copilot.ts (新)
├── PlanStep 中间表示 (10种动作)
├── CoPilotBrain 接口 + RuleBrain (指令文法+模板库规划) + LLMBrain (网关适配)
├── parse-validate 流水线 (schema校验→错误疫苗检查→auto-finalize)
└── diff 构建器 (steps × 当前state → 变更清单)

src/libs/dsl.ts (新)
├── YAML emit/parse 受限子集 (dsl: dgp-workflow/1)
└── 快照装配/恢复 (OrchState ⇄ workflow DSL 含资产四件套 manifest)

engine.ts (扩展): status/published 快照/pendingCards 队列/publish()/importFromDsl()/模拟事件化
Dashboard.tsx: ImCard 升级 schema 驱动渲染 (choice/input/confirm 三型)
TaskCenter.tsx: 台账三通道沉淀 (复制到画布/另存为模板/一键固化为技能)
```

## 2. 中间表示 PlanStep（A3：LLM 不吐裸 JSON 改图，吐计划步骤）

```ts
type PlanStep =
  | { kind:'setTask'; task:string }
  | { kind:'addStation'; after?:number; label:string; workflowRef?:string }   // workflowRef=WORKFLOWS S0-S12 → 带默认五件套
  | { kind:'delStation'; sid:string }
  | { kind:'bind';   sid:string; slot:'seat'|'skill'|'know'|'tool'; assetId:string }
  | { kind:'unbind'; sid:string; slot:…; assetId?:string }
  | { kind:'setTier'; sid:string; tier:'heavy'|'mid'|'light' }
  | { kind:'applyScenario'; scenarioId:string }
  | { kind:'simulate' }
  | { kind:'publish'; needsApproval:true }                                     // 仅起草, 必经评审卡
  | { kind:'ask';   card:DecisionSpec }                                        // 澄清/低置信/红线 → 决策卡
type BrainReply { mode:'plan'|'build'; steps:PlanStep[]; summary:string; brain:'rule'|'llm'; fallbackNote?:string }
```

## 3. 双模大脑 ★矛盾1：演示真实性 vs 零依赖/离线

- **RuleBrain（默认）**：关键词+指令文法路由（沿用 engine.cmd 语义：建站/绑定/换档/模拟/发布/规划类词汇），SCENARIOS+WORKFLOWS 做推荐源；置信度分级：文法精确命中 0.95 / 同义词 0.75 / 模糊 0.55；**<0.6 一律降级为 ask 决策卡**（附候选解释），不擅自执行
- **LLMBrain（可配）**：POST 网关（OpenAI 兼容 messages 格式）；系统提示=指令文法+当前画布状态摘要+可用资源清单+**错误疫苗 few-shot**（①一次性绑全部工具→工具超限 ②质检站配轻档→档位错配 ③环状依赖→脊柱序必须单向）；要求返回 PlanStep JSON → parse-validate → 无效则带错误重试 1 次 → 仍失败回退 RuleBrain 并在消息中注明 `fallbackNote`
- **裁决**：默认 RuleBrain 保演示；LLMBrain 只是适配器，面板不绑定任何厂商

## 4. 三通道与撤销合流 ★矛盾2：AI 批量改图 vs 人握回退权

- 通道①：diff 预览浮层（变更清单：`+站点S5·归属会审`/`~ST-3 绑 seat=质检-孟晓`/`-ST-7`），【应用】= 以**单次 commit() 包**执行全部 steps（共享既有 12 步撤销栈，一次 undo 整批回退）；bind 类 step 在画布上先高亮目标槽（复用 slotReady 呼吸态），确认后落槽
- 通道②：选中站点→侧栏顶部显示"当前上下文: ST-3 归属会审"；输入框支持 @ 触发资源 chips（五类注册表检索）
- 通道③：simulate 完成后按站点生成 run-event 卡（✅通过/⚠️黄复核/❌红拦截+八门分）；❌/⚠️ 卡带【让AI修】→ 调 autoRebind(sid) 生成修复 diff（同样是建议，不直接改）

## 5. 类型化决策卡（D1/D2） ★矛盾3：无后端 vs "审批等待=引擎持久状态"

- DecisionSpec：`{ id, title, source:'copilot'|'run'|'publish', schema: choice{options[],allowCustom} | input{inputType,placeholder} | confirm, payload? }`
- pendingCards 存入 OrchState（随 localStorage 快照持久化）→ 刷新/重开面板不丢待审卡（持久状态语义的前端等价物）
- 触发点：①置信<0.6 澄清卡 ②红线步骤（publish/真发布类）评审卡 ③模拟红灯卡的人工裁定入口
- Dashboard ImCard 向后兼容升级：老三卡补默认 schema(choice)，新渲染逻辑按 schema 分型

## 6. 固化：双态+四件套快照+YAML DSL（E1/E2/E6）

- OrchState 扩展：`status:'draft'|'published'`、`published?:{ version:number; at:string; snapshot:WorkflowDsl }`（生产指针=发布快照，后续编辑只动草稿）
- 发布流：八门未 100% → 拦截并出黄卡；通过 → **评审卡**（变更摘要+四件套 manifest 摘要）→ 确认 → status=published+快照入台账（沿用 ledgerKey）→ 提示导出 YAML 进 git
- WorkflowDsl schema（`dsl: dgp-workflow/1`）：meta(task/status/version/publishedAt) / stations[] / bind{sid×五件套} / redlines / gates 快照 / **manifest 四件套**（seats[+tier]·skills·knowledge@version·rules@commit·tools·models）
- YAML 受限子集：2 空格缩进块式、`- ` 序列、双引号字符串；emit↔parse 往返必须恒等（eval 用例覆盖）；导入校验 schema 版本与资源引用存在性，失败给出行级错误
- 台账三通道沉淀（E4）：⧉复制到画布（快照→新草稿）/ 💾另存为模板（入 TPLS+localStorage 自定义模板）/ ⚡固化为技能（stations→SKILL.md 五项模板的执行步骤，走 platform.ts CustomSkill 契约）

## 7. 非目标（本版不做）

- 字段级数据映射连线（C4）——五件套绑定已覆盖资源级映射
- 真实 IM 通道/多用户评审/工作流市场
- LangGraph 式跨进程 checkpoint（面板无后端，pendingCards+localStorage 为等价物）
- 自建 NL 大模型训练（远期档）

## 8. 文件清单

| 文件 | 动作 | 预估 |
|---|---|---|
| src/libs/copilot.ts | 新建 | ~380 行 |
| src/libs/dsl.ts | 新建 | ~220 行 |
| src/libs/engine.ts | 扩展 | +~90 行 |
| src/views/Studio.tsx | 扩展（侧栏/顶栏/diff/事件流） | +~330 行 |
| src/views/Dashboard.tsx | ImCard schema 化 | +~40 行 |
| src/views/TaskCenter.tsx | 三通道沉淀 | +~55 行 |
| src/libs/platform.ts | ImCard 类型扩展 | +~10 行 |
| src/libs/platform.module.css | 侧栏/diff/卡片样式 | +~120 行 |
| app.yaml | version 2.4.0 | 1 行 |
| CLAUDE.md（应用目录） | 新建：构建/测试/健康样例+"修代码不修测试" | ~30 行 |
| scripts/test_v230.mjs | eval 用例（node --experimental-strip-types 直跑 TS 纯逻辑库） | ~150 行 |

## 9. 验收（evals，随代码同交）

- RuleBrain 转译 ≥10 例（建站/绑定/换档/模拟/发布/规划语气/模糊输入降级 ask）
- parse-validate 拒坏例 ≥3（未知 kind/缺 sid/资源不存在）
- YAML emit→parse→emit 往返恒等 ≥3 例（含四件套快照完整性断言）
- 状态机：draft→publish（八门拦截/通过两路）→ 再编辑不污染 published 快照
- 前端手工验收：侧栏三通道走查+bind_and_verify.sh（发布≠绑定防线）

## 10. 安全

- 网关 key 仅存 localStorage（`dgp-copilot-cfg-${ws}`），UI 掩码显示（sk-****尾4位），请求头携带不落日志
- YAML 导入不做 eval 类动态内容，纯数据解析；导入覆盖草稿前弹确认
