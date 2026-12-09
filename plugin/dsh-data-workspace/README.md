# 数据工作台（V6）

DSH 客户端插件，在侧边栏挂 **5 个独立面板**：**资源库 / 任务库 / 助理库 / 工作台 / 自动化任务**。

全部按宿主「自动化任务」页的**列表 + 详情**版式重做：左列筛选与搜索、右侧详情，详情内是字段组 +
记录时间线 + 底部操作条。纯浏览器 React 代码，零 npm 依赖（只用宿主提供的 `react`），数据落
`localStorage`，无后端、无网络请求。

> V5 的**共创**面板与**组装台**面板已整体删除，改为一个**工作台**：
> 左列挑任务流、中列对齐资源、右列对齐助理，走「自动编排 → 模拟测试 → 补足细节 → 人工确认 →
> 发布为自动化任务」的闭环。
>
> V4 的**任务中心 / 助理中心 / 能力中心**早已整体下线：UI 模块、存储层、引擎与测试全部删除，
> 旧本地键 `dgp-workspace/v1..v4` 在插件载入时被 `overlay.migrate()` 清掉。助理以**四维档案**
> （身份与定位 / 核心职责 / 分工边界 / 工作纪律）重建；能力统一收敛进**资源库**；资源库覆盖
> **技能 / 知识 / 模型槽位 / 工具 / 模板 / 助理**六类。
>
> V6 新增**自动化任务**面板：把宿主定时任务与工作台已发布成品汇总成一张列表，统一启停与查看。

## 安装

见 [INSTALL.md](INSTALL.md)（Git 源插件市场索引 + 五面板使用说明）。

## 五个面板

| 面板 | 列表 | 详情 | 关键动作 |
|---|---|---|---|
| 资源库 | 六类资源（技能 15 / 知识 42 / 模型槽位 4 / 工具 17 / 模板 21 / 助理 4） | 正文 / 字段 / 被引用 / 历史 四页签 | 改字段、改正文、软删除、回收站恢复、新建资源 |
| 任务库 | 待审草案 / 我的流程 / 底库流程 | 拆解工作台（L4→L5→节点，决策点标注，逐节点审核）/ 流程只读视图 | 新建拆解、粘贴 AI 拆解结果、逐节点通过或驳回、审核后入库 |
| 助理库 | 待审草案 / 已发布助理 / 底库席位 | 四维档案全文 + 被哪些编排使用 | 逐条审核、整维通过、发布生效、下架、导入 AI 产出的 JSON 档案 |
| 工作台 | 任务流（任务库的流程，纵向可伸缩） | 三列对齐：任务节点 × 资源 / 助理 + 六步流程指引 + 体检报告 | 新建编排、挑任务流、绑定/解绑资源与助理、自动编排、AI 模拟测试、补足细节、发布为自动化任务、导出契约 |
| 自动化任务 | 宿主定时任务 + 工作台已发布成品 汇总 | 触发器 / 节点 / 绑定 / 测试结论 | 统一启停、查看契约 JSON、定位到工作台 |

## 工作台闭环

工作台把**任务库的任务流 × 资源库的资源 × 助理库的助理**编排成一条可执行的自动化任务：

1. **选任务流** — 左列挑一条流程，横向任务节点自动铺出
2. **自动编排** — 按节点依赖补齐技能 / 知识 / 模型 / 工具，决策点自动挂助理
3. **AI 模拟测试** — 逐节点体检：缺资源、缺产出、缺助理、双签不足、悬空引用、依赖缺口
4. **补足细节** — 可自动修的问题一键修（不可修的给出人工指引）
5. **人工确认** — 错误数为 0 才允许发布
6. **发布为自动化任务** — 产出 `dgp.automation/v2` 契约，可导出 JSON 归档

模拟测试的问题码：`no-resource` / `no-output` / `no-assistant` / `dual-sign` / `dangling` /
`gap-tool` / `gap-knowledge`。

## 助理库四维档案

助理以四维档案定义，**逐条审核通过后**才能发布生效：

| 维度 | 内容 |
|---|---|
| 身份与定位 | 这个助理是谁、服务谁、承担什么结果 |
| 核心职责 | 一件能独立验收的事，产出物与验收口径写清 |
| 分工边界 | 协作对象与交接物；什么情况必须停下并交给人 |
| 工作纪律 | 红线：永远不做的动作；留痕要求：结论必须落到可复核的证据 |

四维缺一不可；有条目被驳回或待审时不能发布。AI 产出的 JSON 档案可导入为草案。

## 文件

```
src/
├── index.cjs              # 注册 5 个侧边栏图标 + 5 个 main 面板；载入时清旧键
├── engine/
│   ├── registry.cjs       # 只读访问层：资源 / 节点 / 门 / 链 / 反查
│   ├── overlay.cjs        # 用户改动层：字段编辑、正文、新增、软删除、回收站、蓝图存储
│   ├── assembly.cjs       # 组装蓝图：槽位、成员、校验、预设、契约回导
│   ├── assistantlib.cjs   # 助理库引擎：四维草案、审核、发布、下架
│   ├── tasklib.cjs        # 任务库引擎：流程拆解、草案审核、流程入库
│   ├── workbench.cjs      # 工作台引擎：编排、绑定、模拟测试、补足、发布、契约
│   ├── automations.cjs    # 自动化任务引擎：宿主定时任务 + 工作台成品聚合
│   ├── export.cjs         # 三种导出格式 + zip 打包
│   └── zip.cjs            # 最小 zip 写入器（无第三方依赖）
├── ui/
│   ├── base.cjs           # h / fmt / 订阅刷新 / toast
│   ├── shell.cjs          # 宿主同款版式与控件（页头、列表、详情、字段组、时间线、对话框）
│   ├── icons.cjs          # 五个面板图标
│   ├── nav.cjs            # 跨面板跳转总线
│   ├── reader.cjs         # 文档正文渲染
│   ├── resources.cjs      # 资源库面板
│   ├── tasklib.cjs        # 任务库（流程拆解工作台）面板
│   ├── assistants.cjs     # 助理库面板
│   ├── workbench.cjs      # 工作台面板（三列编排）
│   └── automations.cjs    # 自动化任务面板（汇总）
test/registry.test.mjs     # 数据账本对拍（19 项）
test/assembly.test.cjs     # 引擎单测
test/tasklib.test.cjs      # 任务库引擎单测
test/workbench.test.cjs    # 助理库 + 工作台引擎单测
test/automations.test.cjs  # 自动化任务引擎单测
test/panels.smoke.cjs      # 五面板渲染冒烟（jsdom）
build.mjs                  # src/**/*.cjs → client.js 单文件产物
scripts/                   # 底库导入（Excel → registry）+ 演示页生成
```

## 数据

两层存储：

- **静态底库**：`src/dataset/registry.cjs`（装机数据账本，构建期生成，只读）。114 条资源（技能 15 / 编排链 5 /
  工具 17 / 模型槽位 4 / 知识 42 / 模板 21 / 助理 4 / 命令 6）、19 个节点、4 道门、5 条流程链。
  资源库呈现技能 / 知识 / 模型槽位 / 工具 / 模板 / 助理六类共 103 条。
- **用户改动层**：`dgp-workspace/overlay/v1`

```js
{
  version: 1,
  edits:     { 'skill:sk-01-intake-scope': { label: '…' } },  // 字段改写
  docs:      { 'skill:sk-01-intake-scope': '# 正文' },        // 正文覆盖
  added:     { 'tool:tl-99': { kind, id, label, doc, … } },   // 新增资源
  removed:   { 'tool:tl-01': { at, added } },                 // 软删除墓碑
  snapshots: { 'skill:…': { at, fields } }                    // 改动前快照，可回滚
}
```

- 组装蓝图单独存 `dgp-workspace/assemblies/v1`，最多 100 条。
- 任务库单独存 `dgp-workspace/tasklib/v1`：`drafts`（待审草案）+ `flows`（审核通过入库的流程）。
- 助理库单独存 `dgp-workspace/assistants/v1`：`drafts`（四维待审草案）。
- 工作台单独存 `dgp-workspace/workbench/v1`：`plans`（编排，最多 40 条）+ `published`（已发布自动化任务）。
- 有效资源 = `added ∪ (底库 − removed)`，再叠加 `edits` / `docs`。
- 删除是软删除：进回收站，可恢复；删除用户自建资源会连同新增记录一起进墓碑。
- 正文上限 400 KB；名称/标识校验：技能等标识需匹配 `^[a-z0-9][a-z0-9._-]{2,63}$`。
- 模型档案只记**键名**（`CM_LLM_GENERAL` 等），配置值永不落盘。

## 构建与验证

```bash
node build.mjs                                   # src/**/*.cjs → client.js
node --test test/                                # 全部引擎单测
node --test test/workbench.test.cjs              # 助理库 + 工作台引擎单测
node --test test/automations.test.cjs            # 自动化任务引擎单测
node --test test/registry.test.mjs               # 账本对拍
node test/panels.smoke.cjs                       # 五面板渲染冒烟
```

改了 `src/` 之后必须重新 `node build.mjs` 生成 `client.js`。**客户端代码**（`src/ui/*`、`src/engine/*`）
按 mtime 派生版本号，通常由客户端 HMR 自动重载；**宿主侧变更**（`src/index.cjs`、`package.json`、
插件增删、`cordis.patch.yml`）需要重启 DSH 才生效。若未自动重载，刷新页面即可。

## 限制

- 单浏览器、单工作空间：没有账号体系，也没有多端同步；清理站点数据即清空。
- 编排、模拟测试与导出是**本地装配**：不调用真实模型、不触发外部服务，导出的是契约文件与可安装的插件包。
- 助理库草案由骨架与关键词生成，是**起点**而非成品，需逐条审核打磨。
- 资源库正文为 Markdown 原文，不做富文本渲染。

## 安装

DSH 插件市场 → Custom plugin indexes 添加：

```
https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin-market/index.json
```

> 安装对话框的「**安装源 / Registry**」必须保持「默认安装源」，**不要**把上面的索引地址粘进去——
> 索引不是 npm 注册表，粘进去会让后续安装全部 404。详见 [INSTALL.md](INSTALL.md) 的「六、故障排查」。

命令行安装（最快，不依赖上面任何设置）：

```bash
dsh plugin --profile <profile> add "https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin/dsh-data-workspace/dsh-data-workspace-1.0.0.tgz"
```
