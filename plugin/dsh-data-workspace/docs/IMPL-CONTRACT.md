# 数据工作台 · 实现契约（V6）

本文是四个侧边栏面板（资源库 / 任务库 / 助理库 / 工作台）的实现契约：存储、数据形状、引擎 API、
UI 行为与验收口径。改实现前先对齐本文。

## 1. 入口与注册

`src/index.cjs` 向 DSH 客户端注册 4 组条目（icon / main），id 即面板名：

| id | 说明 | 组件 |
|---|---|---|
| `resources` | 资源库 | `src/ui/resources.cjs` |
| `tasklib` | 任务库（流程拆解工作台） | `src/ui/tasklib.cjs` |
| `assistants` | 助理库（四维档案） | `src/ui/assistants.cjs` |
| `workbench` | 工作台（三列编排） | `src/ui/workbench.cjs` |

`apply()` 先调用 `overlay.migrate()` 删除旧三中心遗留键 `dgp-workspace/v1..v4`，再注册面板。
`MODULES` 里 `order` 为 60–63。

**已下线**（V5）：`workshop`（组装台）、`cocreate`（共创）——UI 模块与引擎文件已删除。

## 2. 存储

| 键 | 内容 |
|---|---|
| `dgp-workspace/overlay/v1` | 字段编辑、正文、新增、墓碑、快照 |
| `dgp-workspace/assemblies/v1` | 组装蓝图数组（最多 100） |
| `dgp-workspace/tasklib/v1` | 任务库：`drafts`（待审草案）+ `flows`（入库流程） |
| `dgp-workspace/assistants/v1` | 助理库：`drafts`（四维待审草案） |
| `dgp-workspace/workbench/v1` | 工作台：`plans`（编排，最多 40）+ `published`（已发布自动化任务） |
| `dgp-workspace/v1..v4` | V4 三中心遗留键，载入即删 |

```js
// overlay
{
  version: 1,
  edits:     { 'skill:sk-01-intake-scope': { label: '…' } },
  docs:      { 'skill:sk-01-intake-scope': '# 正文' },
  added:     { 'tool:tl-99': { kind, id, label, description, doc, docTitle, docFormat, sourcePath, added:true } },
  removed:   { 'tool:tl-01': { at: 1712… , added: false } },
  snapshots: { 'skill:…': { at, fields } }
}
```

- 有效资源 = `added ∪ (底库 − removed)`，再叠加 `edits` / `docs`；
- 正文上限 `MAX_DOC = 400 * 1024`；新增资源标识需匹配 `/^[a-z0-9][a-z0-9._-]{2,63}$/`；
- 模型档案只记 `envKey`（`CM_LLM_GENERAL` / `CM_LLM_SMALL` / `CM_LLM_EMBED`），配置值永不落盘；
- 浏览器用 `localStorage`，Node 单测用 `__setBackend(null)` 切内存后端。

## 3. 底库与访问层

`src/dataset/registry.cjs` 是唯一事实源（由 `scripts/import-registry.mjs` 从 catalog-mount-agent 生成，
`test/registry.test.mjs` 18 项对拍）。`src/engine/registry.cjs` 只是只读访问层：

| API | 说明 |
|---|---|
| `KIND_ORDER` / `KIND_LABEL` | 资源类别的顺序与中文名 |
| `LIBRARY_KINDS` | 资源库可见的四类：技能 / 知识 / 模型 / 工具 |
| `RETIRED_KINDS` | 已清退类别：模板 / 规范 / 配置（不进底库） |
| `libraryKinds()` / `isLibraryKind(kind)` / `libraryResources()` | 资源库范围查询 |
| `listKinds()` | 每类的条数 |
| `resources(kind)` / `get(key)` / `byId(id)` | 取资源 |
| `keyOf(r)` / `parseKey(key)` | `kind:id` 互转 |
| `resolveAny(id)` | 按 id 或前缀兜底解析资源（注意：**节点不在 idIndex 内**） |
| `nodes()` / `node(id)` | S1–S19 节点 |
| `gates()` / `gate(id)` | gate-1..gate-4 |
| `flows()` / `chains()` / `chain(id)` / `chainL5()` | 底库流程链（任务库只读视图用） |
| `usedBy(id)` / `refCount(id)` / `reverseIndex()` | 引用反查 |
| `search(q)` / `docOf(r)` / `identifiersIn(text)` / `nodeResources(id)` | 检索与正文 |
| `stats()` | 条数、节点数、链数、门数、正文字符数 |

底库规模：资源 71（技能 15 / 链 5 / 工具 18 / 模型 4 / 知识 20 / 助理 3 / 命令 6），
其中资源库只呈现技能 / 知识 / 模型 / 工具 57 条；节点 19、门 4、链 5。

## 4. 引擎 API

### overlay.cjs

| 函数 | 输入 | 返回 |
|---|---|---|
| `effectiveResources(kind?)` | — | 有效资源列表（含 `added` / `edited` 标记） |
| `effectiveGet(key)` | `kind:id` | 有效资源或 `null` |
| `isEdited(key)` / `isAdded(key)` | key | 布尔 |
| `edit(key, patch)` | 可编辑字段 | `{ ok }` 或 `{ ok:false, error }`；写前存快照 |
| `saveDoc(key, text)` | 正文 | `{ ok }`；超限报错 |
| `resetDoc(key)` | — | 还原底库正文 |
| `addResource(input)` | `{ kind, id, label, description, doc }` | `{ ok, key }`；标识非法或重复报错 |
| `removeResource(key)` | key | 软删除进墓碑 |
| `restoreResource(key)` | key | 从回收站恢复 |
| `removedList()` | — | 回收站列表 |
| `history(key)` / `rollback(key)` | key | 改动历史 / 回滚到上一快照 |
| `publishAssistant(profile)` | 助理档案 | `{ ok, key }`；标识合法、不与底库重名 |
| `unpublishAssistant(id)` | 助理 id | 下架；底库助理不可下架 |
| `clearOverlay()` | — | 清空改动层（测试与「还原全部」用） |
| `assemblyList/Get/Create/Update/Remove/Duplicate` | 蓝图 | 蓝图 CRUD |
| `emptyAssembly(name)` | 名称 | 空蓝图（槽位全空、模型三档默认、纪律默认全开） |
| `migrate()` | — | 删除 v1–v4 旧键，返回删除条数 |
| `__setBackend(backend?)` | — | 切存储后端（测试用） |

### assembly.cjs

槽位 `SLOTS = ['assistants','skills','flows','nodes','tools','knowledge','commands']`，
模型档 `MODEL_ROLES = ['general','small','embed']`。

| 函数 | 说明 |
|---|---|
| `empty(name)` | 空蓝图；名称为空时回落「未命名智能体」 |
| `add(assembly, slot, idOrKey)` | 加成员；重复返回 `{ ok:false }` |
| `removeMember(assembly, slot, id)` | 减成员 |
| `has` / `members` / `counts` / `referencedIds` | 查询 |
| `validate(assembly)` | `{ ok, errors[], warnings[] }`；错误码含 `name` / `empty` / `model-*` / `discipline-*` |
| `PRESETS` / `preset(id)` | `mount`（19 节点）/ `qc` / `plan` |
| `importContract(text)` | 契约 JSON 回导蓝图，返回 `{ ok, assembly, skipped }` |

`mount` 预设的纪律值固定为：`gates4: true`、`dualSign: ['S17']`、`autoNever: ['S17']`、`execToolBan: true`。

### export.cjs

| 函数 | 说明 |
|---|---|
| `build(format, assembly)` | `format ∈ contract / dsh / claude`；未知格式或空蓝图返回 `{ ok:false }` |
| `buildPackage(format, assembly)` | 返回 `{ ok, filename, files[] }`，供 zip 打包 |
| `validateAssembly(assembly)` | 导出前校验 |

**已知坑（已修）**：`assembleMembers()` 里 `push()` 原来用 `registry.resolveAny(id)` 解析所有槽位成员，
而节点（S1–S19）不在 `idIndex` 内，导致契约里 `nodes` 成员整体丢失。现在 `slot === 'nodes'` 分支直接走
`registry.node(id)`，key 为 `node:<id>`；契约成员的 `kind` 兜底为 `'node'`。

### tasklib.cjs

| 函数 | 输入 | 返回 |
|---|---|---|
| `decompose(source, opts?)` | 任务描述 | 草案（命中主题复用底库真实节点，否则通用骨架） |
| `importDraft(payload, meta?)` | AI 给的 JSON 字符串/对象 | 草案或 `{ error }` |
| `requestPrompt(source, opts?)` | 任务描述 | 拆解请求文本（带 JSON 契约，贴给对话里的 AI） |
| `reviewNode(draftId, l5Id, nodeId, status)` | `approved`/`rejected`/`pending` | `{ ok, draft, stats }` |
| `reviewGroup(draftId, l5Id, status)` | 整组审核 | `{ ok, draft, stats }` |
| `updateNode` / `updateGroup` / `updateDraft` | 字段补丁 | `{ ok, draft, stats }` |
| `addNode` / `moveNode` / `removeNode` | 节点增删与上下移动 | `{ ok, draft, stats }` |
| `publishDraft(draftId)` | 草案 id | 入库结果；**存在 pending 节点即拒绝**，驳回节点不入库 |
| `listFlows()` / `getFlow(id)` / `removeFlow(id)` | — | 底库流程 + 我的流程 |
| `listDrafts()` / `saveDraft` / `getDraft` / `removeDraft` | — | 草案 CRUD |
| `__setBackend(backend)` | 存储后端 | 供 Node 单测注入内存后端 |

### assistantlib.cjs（助理库）

四维：`DIMENSIONS = [identity 身份与定位, duties 核心职责, boundaries 分工边界, discipline 工作纪律]`。
条目状态：`STATUS_TONE = { pending:'neutral', approved:'success', rejected:'danger' }`。

| 函数 | 输入 | 返回 |
|---|---|---|
| `draftAssistant(source, opts?)` | 主题句 | 四维草案（命中主题用专属骨架，否则通用骨架），全部 `pending` |
| `normalizeProfile(input)` | AI 档案 JSON | 规范化为四维条目数组 |
| `importProfile(payload, meta?)` | AI 给的 JSON | 草案或 `{ error }` |
| `requestPrompt(source, opts?)` | 主题句 | 四维档案生成请求（带 JSON 契约） |
| `draftStats(draft)` | 草案 | `{ items, approved, rejected, pending, byDimension }` |
| `validateDraft(draft)` | 草案 | `{ ok, errors[] }`；四维各需至少一条 approved |
| `reviewItem(draftId, itemId, status)` | 单条审核 | `{ ok, draft, stats }` |
| `reviewDimension(draftId, dimKey, status)` | 整维审核 | `{ ok, draft, stats }` |
| `updateItem` / `updateDraft` / `addItem` / `removeItem` | 字段补丁 | `{ ok, draft, stats }` |
| `publishDraft(draftId)` | 草案 id | `{ ok, key, resource }`；**pending>0 或四维缺一即拒绝** |
| `unpublishProfile(id)` | 助理 id | 下架；底库助理不可下架 |
| `listPublished()` / `getPublished(id)` | — | 已发布助理列表 |
| `listDrafts()` / `saveDraft` / `getDraft` / `removeDraft` | — | 草案 CRUD |

### workbench.cjs（工作台）

资源类别：`RESOURCE_KINDS = ['skill','knowledge','model','tool']`（助理另算）。

| 函数 | 输入 | 返回 |
|---|---|---|
| `emptyPlan(name)` | 名称 | 空编排 |
| `nodesOfFlow(flowId)` | 任务流 id | 横向任务节点数组（core / who / gate / outputs） |
| `createPlan({ flowId, name })` | — | 新编排；给了 flowId 就自动铺节点 |
| `getPlan(id)` / `listPlans()` / `removePlan(id)` / `updatePlan(id, patch)` | — | 编排 CRUD |
| `bind(planId, nodeId, kind, id)` | 节点 + 资源/助理 id | `{ ok, plan, binding }`；重复绑定报错 |
| `unbind(planId, nodeId, kind, id)` | 同上 | `{ ok, plan }`；没有这条绑定报错 |
| `bindingsOf(plan, nodeId)` | — | 该节点的绑定列表 |
| `resourceMatrix(plan)` | 编排 | 节点 × 四类资源的矩阵（`missing` 标记悬空） |
| `assistantMatrix(plan)` | 编排 | 节点 × 助理的矩阵 |
| `autoCompose(planId)` | — | `{ ok, plan, added:{resources,assistants} }`；按依赖补齐资源、决策点挂助理 |
| `listAssistants()` | — | 可选助理（助理库已发布 + 底库席位），带 `tier: single\|dual` |
| `simulate(planId)` | — | `{ ok, plan, test }`；`test` 含 `errors` / `warnings` / `issues[]` |
| `repair(planId)` | — | `{ ok, plan, fixed[], added }`；自动修可修的问题 |
| `publish(planId, { confirmed, name })` | — | `{ ok, plan, published }`；**未测试 / 有错误 / 未确认即拒绝** |
| `listPublished()` / `getPublished(id)` / `removePublished(id)` | — | 已发布自动化任务 |
| `publishedSummary(published)` | 已发布 | 按节点汇总资源与助理 |
| `contract(published)` | 已发布 | `{ schema:'dgp.automation/v2', name, flowId, nodes, bindings, test }` |

模拟测试的问题码见 `docs/DETAIL.md` 第 4 节。

## 5. UI 行为

1. **首次进入**：`apply()` 清掉旧三中心键；资源库直接显示底库 57 条（技能 15 / 知识 20 / 模型 4 / 工具 18）；任务库显示待审草案 / 我的流程 / 底库流程（5 条）；助理库显示待审草案 / 已发布助理 / 底库席位；工作台显示任务流列表与空编排提示。
2. **左列**：标题 + 主按钮；资源库按四类页签带计数（技能 15 / 知识 20 / 模型 4 / 工具 18）；搜索框过滤名称、id、说明、正文。
3. **右列详情**：标题行（名称 + 类型徽标）→ 四页签 → 字段组 → 记录；底部操作条。
4. **编辑**：字段即时改内存草稿并落 `edits`；正文在「正文」页签编辑后保存落 `docs`；改动前自动存快照。
5. **删除 / 回收站**：删除是软删除；资源库「历史」页签可恢复；回收站显示墓碑列表与恢复按钮。
6. **助理库**：逐条「通过 / 驳回」+ 整维批量审核；发布按钮在 `pending > 0` 时禁用；发布后出现在「已发布」页签；可下架；「导入 AI 档案」接受 JSON。
7. **工作台**：左列挑任务流（或「新建编排」）→ 中列出现横向节点卡片 → 每卡可绑定/解绑四类资源与助理 → 右列「自动编排 / AI 模拟测试 / 补足细节 / 发布为自动化任务」；六步流程条按状态高亮；体检区显示错误/警告计数与逐条问题；发布后进入「已发布自动化任务」列表，可导出契约。
8. **导出**：`buildPackage` 产出文件列表 → `zip.cjs` 打包 → 浏览器下载。契约格式的 JSON 可原样回导。
9. **跨面板跳转**：`nav.go({ panel, … })` 单槽消费，目标面板 `useNav(panel)` 订阅后 `clear()` 防重复消费。

## 6. 构建与验收

```bash
node build.mjs                              # src/**/*.cjs → client.js
node --test test/                           # 全部引擎单测（48 项）
node --test test/registry.test.mjs           # 账本对拍
node --test test/tasklib.test.cjs            # 任务库引擎单测
node --test test/workbench.test.cjs          # 助理库 + 工作台引擎单测（11 组）
node test/panels.smoke.cjs                   # 四面板渲染冒烟（jsdom + react18）
```

验收清单：

- 四套测试全绿；`node --check client.js` 通过；
- 侧边栏出现 4 个图标，切换 4 个面板无报错、无占位骨架；
- 资源库：切换四类页签（技能 / 知识 / 模型 / 工具）、改字段、改正文、软删除、回收站恢复、新建资源；
- 任务库：新建拆解 → 逐节点通过 → 入库 → 在「我的流程」里可见；粘贴 AI JSON → 覆盖草案；
- 助理库：生成草案 → 逐条审核 → 四维齐全 → 发布 → 已发布可见 → 下架；
- 工作台：挑任务流 → 自动编排 → 模拟测试（有错）→ 补足细节 → 复测通过 → 确认发布 → 导出契约；
- 预埋 `dgp-workspace/v4` 旧键后刷新，旧键被清除。

## 7. 数据供应链

- 唯一事实源：`src/dataset/registry.cjs`（`scripts/import-registry.mjs` 生成，`registry.test.mjs` 对拍）。
- 红线：`model.env` 只记键名，模型标识与密钥等配置值永不落盘、永不进产物；
  模型档案中的模型名与网关来自源仓库代码默认值或公开文档，不是本机 env。
- `docHash` 标注每条记录的事实快照。
