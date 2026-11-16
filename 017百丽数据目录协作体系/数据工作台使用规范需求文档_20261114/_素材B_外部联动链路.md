# 素材B：外部联动链路清单

> 用途：供《数据工作台体系使用规范需求文档（PRD）》4.5 节（FR-LINK 发布与外部联动）与 2.2 节体系总览引用。
> 编制：素材收集代理 ｜ 2026-11-14 ｜ 纪律：只写事实并注明来源文件；凭证类信息只写路径不写值。

---

## 1. multica 发布链路

**用途**：任务编排完成后的对外发布通道——按 stage 链在 Multica 建"母单+子任务"链式任务，派发单随单，席位自动受理，资源信息随发布自动重编排（自动补席/配档/挂域包）。（来源：/workspace/097人机协同平台/要素编排指挥台/intent.md 第 17 行"直连 Multica 发布"五件事之 5）

**入口**：
- 097 要素编排指挥台（standalone）：`python3 server.py`（8766 端口），对话指令 `发布 --真实` 或界面红按钮+confirm；默认 DRY_RUN 演练模式。（来源：097/要素编排指挥台/CLAUDE.md "怎么跑""核心约定"节）
- 数据工作台（apps/data-gov-platform v3.0.x）：任务中心·Studio 页签"🧀 生成发布命令"按钮，调 `buildPublishCmds(st)` 在界面输出 multica 命令文本清单。（来源：/workspace/apps/data-gov-platform/src/views/Studio.tsx 第 490、501 行）

**发布产物形态**（来源：/workspace/apps/data-gov-platform/src/libs/engine.ts `buildPublishCmds` 第 260-271 行）：
- 母单：`multica issue create --title "[编排台] <任务名>" --description "<派发单全文>" --priority high --output json`，取返回 ID 作 $PARENT；
- 每工序一条子 issue：`--title "<S站 站名> · <任务名>"`，描述为派发单分段（席位/技能/知识@版本/规则/模型档五要素），`--assignee <首席位>`、`--parent $PARENT`、`--stage <序号>`，死线存在时带 `--due-date`；
- 默认受理人：`heuristics.defaultSeat`（=catalog-lead）（来源：/workspace/apps/data-gov-platform/spec_v3.0.md 第 24 行）；
- 发布台账：每次发布写 `ledger/publish_*.json`（含派发单全文+md5+issue ID）；工作台侧台账走 localStorage `orch-console-ledgers-<ws>`（最多 20 条）。（来源：097/要素编排指挥台/CLAUDE.md；engine.ts `saveLedger`）

**依赖凭证**：multica CLI 已认证（intent.md 记载"Multica CLI 0.8.0 已认证：issue create 支持 --stage/--parent/--assignee/--priority"）。技能侧要求 v0.4.26+，`multica auth status` 检查会话；凭证由本机 CLI 持有，明令"Never expose or store tokens"。（来源：/workspace/.claude/skills/multica-cli/SKILL.md "Start Safely"节及第 77-78、305-311 行）

**stage 语义**：同一 stage 的子任务全部完成后才唤醒父单 assignee；后续步骤建单时用 `--status backlog`。（来源：multica-cli/SKILL.md 第 305-311 行）

**操作步骤要点**：八道验证门 100% 解锁 → 五红线人工确认 → DRY_RUN 先输出人类可读命令 → 真实发布（外向动作）→ 台账留痕 → 实况回流（`multica issue children` 按 stage 映射工序链着色）。（来源：097/要素编排指挥台/CLAUDE.md"核心约定"与 v1.1"实况回流"节；plan.md 风险表"multica 命令构造错→全部走 DRY_RUN 先行"）

**与工作台的衔接点**：任务中心编排台的发布出口（生成命令按钮）；工作台知识库挂载文档含种子条目 `mul-orders`"multica 建单记录（stage 链）：母单+13子任务 stage 链式建单、每单派发单随单·台账留痕、任务库可查实况"。（来源：/workspace/apps/data-gov-platform/src/libs/knowledgeMount.ts 第 70 行）

## 2. 钉钉推送链路

**技能与触发方式**（来源：/workspace/.claude/skills/data-governance-daily/SKILL.md）：
- 技能名 data-governance-daily（v2，由月报升级为日报）；
- 自动触发：每天 08:00 由 Knodo 定时任务触发；
- 手动触发："发送数据治理日报""看看今天数据治理有什么新方向"；
- 月度深度："生成行业月报"汇总当月日报，产出 3000-5000 字完整月报（四段结构），ActionCard + Word 附件推送。

**推送对象与降级策略**：
- 主渠道单聊优先：经 JAVIS API 解析当前用户钉钉身份（取 `ssoSummary.dingTalk.userId`，仅用于发送参数、不外显）→ 单聊双格式推送（完整版 MD 消息 + Word 文件）；
- 未绑定（userId 为空）→ 降级发群：完整版 MD 作正文（`--config` 指定群机器人配置）+ Word 作文件附件发群，不以摘要卡片代替；
- 消息超长发送失败时：转 docx 走文件发送，再补发 3-5 要点短摘要卡说明"完整版见附件"；
- 用户完成钉钉企业身份绑定且组织配置 IM Bot 后，次日推送自动切换为单聊。

**配置位置（只写路径，不写任何凭证值）**：
- 群机器人配置文件：`/workspace/99.行业调研报告/.dingtalk.json`（加签模式，secret 已配置；发送命令务必带 `--config` 显式路径；标题保留关键词"行业报告"防未来改关键词安全模式；单聊走 OpenAPI 通道无此限制）。

**归档**：`/workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.md` + pandoc 转 docx，按月建目录。（来源同 SKILL.md Step 1）

**生成纪律**：24-48 小时时效窗、无动态兜底写"今日无重大动态"严禁编造、每条带来源链接、每条 2-3 行便于手机端阅读。（来源同 SKILL.md"生成规则""注意事项"）

## 3. bdc 盘点挂载链路

**五类操作是什么**（来源：/workspace/017百丽数据目录协作体系/bdc五类操作技能与模板_20261105/README.md）：

| 操作 | 模板 | 技能入口 | 关键列 |
|---|---|---|---|
| ①新增业务对象 L3 | 业务目录L3变更申请模版.xlsx | bdc-gov-catalog-lifecycle-skill（场景S1） | 9列 |
| ②新增逻辑实体 L4 | 业务目录L4L5变更申请模版.xlsx | 同上（场景S2） | 12列 |
| ③新增逻辑属性 L5 | 与L4同模板 | 同上 | L5名称+英文字段名 |
| ④挂载物理表 | 业务表挂载目录输入模版.xlsx | bdc-gov-table-mount-recommend-skill | 表信息12列+字段6列 |
| ⑤挂载物理字段 | 同④[字段信息]sheet 或 数据资产盘点_输入模板.xlsx | 同④（上游 bdc-gov-data-inventory-skill） | 字段名/类型/注释/主外键/样例 |

三条纪律：①所有技能"只出方案与校验报告，不执行写库"——平台登记/OA 审批需人工完成；②技能库正本两处同源：live 版拷贝于本包，沉淀备份在 `/workspace/000skill沉淀/bl-data-skills/skills/governance/`（11 个 bdc-gov-* 技能）；③操作指南在 2_目录（业务表挂载知识库.md=挂载全方法论，场景定义/approval-workflow=OA审批流/catalog-hierarchy）。

**三技能能力**（来源：3_技能入口/ 三个 SKILL 文件头）：
- bdc-gov-catalog-lifecycle-skill v1.1：统一管理业务目录 L1-L5 与指标目录 L1-L3 上下架（5 个子场景），只读校验型，输出标准化 Excel 校验报告，为 OA 审批提供数据支撑；
- bdc-gov-data-inventory-skill v1.0：物理模型解析、元数据智能补齐、目录挂载对比（IM 接口实时比对，识别已挂载/未挂载/部分挂载）、产出可被挂载推荐技能消费的待挂载清单；
- bdc-gov-table-mount-recommend-skill v1.0：L1/L2/L3 归属推荐、L4 匹配/新建建议、L5 逐字段映射、替换旧表（表名变更迁移）、质量检查。

**挂载判定权威口径**（来源：/workspace/017百丽数据目录协作体系/挂载盘点工程_20261103/run_inventory.py 文件头注与 `fetch_mount_registry`）：
- 权威口径在 `ml_base_business_data_table`（物理表挂载登记表，按天快照）：`logical_entity_no` 有效 **或** `is_mount_logical_entity='1'` 即已挂载到 L4 逻辑实体；
- 比对口径为表级：数据源+库+表三级降级匹配；一次性拉取最新分区（MAX(period_sdate)、is_delete='0'）建内存索引。

**驱动 monkey-patch 要点**（来源同 run_inventory.py 头注"适配原因（不改技能源码，全部 monkey-patch）"）：
1. IM 实时表 `ml_base_business_data_catalog_check` 已改版为英文列名（45 列，无中文列、无"关联数据表"物理映射列）→ 技能内置中文列名 SQL 必然 HTTP 500；
2. 挂载关系权威口径换表（如上）；
3. 技能"逐表查询+失败重载 6MB 本地目录"回退路径在 1226 表规模不可行 → 驱动脚本一次拉分区建索引替代。

**与工作台任务的关系**：
- 挂载批是工作台"场景 挂载批"（11 站）典型任务场景（来源：097/要素编排指挥台/CLAUDE.md v1.1 场景模板节）；
- 盘点→挂载工程产物链（run_inventory.py/audit_l4_import.py/待挂载清单等）在 挂载盘点工程_20261103/；
- 挂载盘点工程_20261109/ 顶层仅批次输入 xlsx（需要挂载的表 第2.1/2.2/2.3批、商品系统部业务目录新增、需要挂载表），**[未找到顶层说明文件]**（来源：目录 ls 结果）。

## 4. ProcessOn 链路

**CLI 能力清单**（来源：/workspace/.claude/skills/cli-anything-processon/SKILL.md，版本 0.1.0）：

| 命令组 | 能力 |
|---|---|
| auth | status（凭证来源脱敏）/login-url（浏览器授权 180s TTL）/poll-key/set-key |
| discover | files 按标题关键词查文件（取 chartId）；quota 查账户/配额 |
| create mindmap | Markdown 大纲→思维导图，**零 AI 点** |
| create flowchart | 宿主 AI 自写 Mermaid DSL→流程图；local 引擎直建**零点数**；ai 引擎走 generatedDsl 耗点（禁用） |
| update | 按 chartId 覆写思维导图/流程图内容（零点数、无 reqId） |
| export | png/pnghd/svg（官方图片端点，免费账户带水印）；pdf（服务端 svg+本地 cairosvg/rsvg-convert 转换） |
| session | REPL 会话状态（current_file/@file 引用/历史 50 条） |
| 平铺快捷方式 | auth-status/files/quota/mindmap/flowchart/generate/export 等同分组命令 |

**零点数引擎要点**（来源同 SKILL.md"Recommended Agent Workflow""Safety Rules"）：
- 推荐链路：`auth status --json` → 宿主 AI 自己写内容（思维导图=Markdown 大纲、流程图=Mermaid DSL）→ create（先 dry-run 检查再 --execute）→ export png；全程零 AI 点；
- 写默认 dry-run，加 `--execute` 才真正落库；写操作最多重试 2 次；错误码 61685（点数耗尽）不重试只提示购买链接；quota/check 输出一律脱敏不回显 apiKey。

**AI 建图通道现状**：
- `ai generate`（generatedDsl 计点管线）在技能中标注"agents must not use"，仅保留手动完备性；零点数规则=永不调 generatedDsl、永不 `--engine ai`（约 7.8 点/次）；
- 思维导图与本地流程图建单均**不发 reqId**（createProcessOnFile 接受裸 DSL，2026-11-14 实测验证）。（来源同 SKILL.md 安全规则第 5、6 条）

**凭证**：ProcessOn apiKey（processon.com/setting 创建），`auth set-key` 或 `login-url` 浏览器流，存储于 `~/.processon-skill/token.json`（只写路径不写值）。

**与工作台关系注记**：工作台 v5.x"ProcessOn 式画板"已回退（PRD 2.1 节），当前制图走本外部 CLI 链路，平台内不自建画板。

## 5. 体系定位（会议纪要评审结论要点）

来源：/workspace/98会议纪要/26-10-30：数据智能平台双周汇报材料评审：工作台打通、L1–L5 结构与知识库_本体定位.md

**工作台打通**：
- ID 工作台与数据工作台流程打通：支持跳转和单点登录，任务信息带过去；需求接收登记从 ID 工作台跳转而来；
- 知识库目录目前在 skill 里，skill 支持目录层级展示与内容修改；现阶段知识库无可视化界面，只有 skill 里的模板和规范；
- 架构图呈现共识：图中**取消"工作台"与"助理"两个节点**，岗位分工（数据采集/数据治理/数据服务等）放到任务之上呈现，助理（agent 承载）在任务之上接收任务再调用技能与知识。

**L1–L5 结构**：
- 能力结构口径：L1/L2 为上层主题与分层、L3 对应工作台能力、L4 为节点工作流、L5 为具体执行任务；L1-L3 与公司定义保持一致，L4 再按办公/管理等细分；
- 知识库层级定位：L3 是知识库、L4 只是分类、L5 是知识文件；前四层与公司定义全部一致；L4/L5 直接沿用数仓及信息科技域已定好的定义细化，不自建一套。

**知识库/本体定位**：
- 知识库存非结构化数据（文档/图片/表格）；本体底层是表与表关联关系及数据加工链路，需独立平台承载并在平台上编辑；
- 魏总口径：知识库的下游应用之一是本体，未来本体对非结构化内容的诉求从知识库中来；本体内容源于知识库抽象、最终回流知识库；
- 命名口径（暂定未与老板确认）：以"知识平台"统摄资料库、本体等模块；11 月 4 日材料中"本体"已改称"AI 素材"。

**未决事项**：模型数据如何提供且不泄露（无人拍板，待 ODB 跑完拉通评审）；数据接入范围（全量 vs 当前 140 余个）；报告产出暂留 DeepWorks，生产上线后迁 DataSense。

**汇报方法论**：不讲功能与技术细节，按阶段/进度/时间节点/业务价值组织；版本规划不写版本号；未来界面收敛为一个对话入口，"AI+知识+反馈"闭环。

**体系总貌补充**（来源：/workspace/017百丽数据目录协作体系/百丽数据目录协作体系优化升级方案_报告底稿.md 前 150 行）：Multica 云端工作区（belle-catalog-rebuild）七层架构、十三席位、S0-S10 十一站主流水线、60+ 条规则（K21）、任务账本 MUL-1~227；四批 664 表挂载跑批实战复盘与三层升级方案（止血→机制→结构）；数据工作台四模块定名于 v2.x（驾驶舱/任务中心/助理中心/能力中心，另见 PRD 2.1/2.2 节）。

## 6. 各链路与工作台四模块的衔接矩阵

> 四模块定义来源：PRD v1.0 §1.2（驾驶舱/任务中心/助理中心/能力中心）。

| 链路＼模块 | 驾驶舱 | 任务中心 | 助理中心 | 能力中心 |
|---|---|---|---|---|
| multica 发布 | 发布台账/实况回流数据源（issue children 按 stage 着色，097 CLAUDE.md v1.1） | 编排台"🧀生成发布命令"按钮→buildPublishCmds 出 stage 链命令（Studio.tsx:490） | 15 席智能体发布后按 stage 链接单执行（intent.md Affected users） | 派发单携带技能/知识@版本/规则绑定（engine.ts buildPublishCmds） |
| 钉钉推送 | 日报/月报归档与百丽治理现状口径（SKILL.md 百丽背景知识节）供驾驶舱叙事参考 | - | - | 行业前沿动态可作为治理知识输入（SKILL.md 内容维度五类） |
| bdc 盘点挂载 | 挂载跑批进度对账素材（挂载盘点工程产物；驾驶舱种子数据为百丽演示口径，spec_v3.0.md 非目标节） | "场景 挂载批"11 站任务场景（097 CLAUDE.md v1.1） | 席位执行挂载工序时绑定 bdc 三技能（bdc五类操作包 3_目录） | bdc 11 技能+空白模板+挂载知识库作为技能/工具/知识资产（000skill沉淀/bl-data-skills/skills/governance/） |
| ProcessOn 制图 | - | 流程/工序链可视化导出走外部 CLI（平台内画板已回退，PRD §2.1、§八） | - | cli-anything-processon 技能已装（.claude/skills/），思维导图/流程图零点数产出 |

---

### 来源文件清单（均为绝对路径）

1. /workspace/097人机协同平台/要素编排指挥台/CLAUDE.md、intent.md、plan.md
2. /workspace/.claude/skills/multica-cli/SKILL.md
3. /workspace/apps/data-gov-platform/src/libs/engine.ts（buildPublishCmds 第 260 行起）、src/views/Studio.tsx（第 490/501 行）、src/libs/knowledgeMount.ts（第 70 行）、spec_v3.0.md
4. /workspace/.claude/skills/data-governance-daily/SKILL.md
5. /workspace/017百丽数据目录协作体系/bdc五类操作技能与模板_20261105/README.md 及 3_技能入口/ 三技能文件
6. /workspace/017百丽数据目录协作体系/挂载盘点工程_20261103/run_inventory.py；挂载盘点工程_20261109/（顶层无说明文件）
7. /workspace/.claude/skills/cli-anything-processon/SKILL.md
8. /workspace/98会议纪要/26-10-30：数据智能平台双周汇报材料评审：工作台打通、L1–L5 结构与知识库_本体定位.md
9. /workspace/017百丽数据目录协作体系/百丽数据目录协作体系优化升级方案_报告底稿.md（前 150 行）
10. /workspace/017百丽数据目录协作体系/数据工作台使用规范需求文档_20261114/数据工作台体系使用规范需求文档_PRD_v1.0.md（四模块/版本基线引用）
