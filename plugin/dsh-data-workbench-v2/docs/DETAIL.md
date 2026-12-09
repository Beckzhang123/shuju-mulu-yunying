# 数据工作台 V2.1 · 设计说明

> 市场「详情」页使用的插件说明。验收基线是《数据治理工作空间_功能规格说明书_V1.0》（`docs/spec.md`）。
> V2.1 在 V2.0 的 8 页应用之上，把每页的 AI 助手换成**真实 DSH agent 会话**，并新增宿主半领域仓库。

## 1. 定位

数据治理工作空间的**单入口**客户端插件：左侧栏只有一个「数据工作台V2.0」入口，
点进去是 8 页完整应用。它把「数据目录运营」从多张表格、多个系统里收拢成一条
**选任务 → 接入资料 → 对话修正 → 匹配资源 → 发布上线** 的闭环，并让助理、流程、资源库、
自动化任务在同一空间里互相挂接。

## 2. 页面与信息架构

```
数据工作台V2.0（单入口）
├── 工作空间
│   ├── 工作台         五步闭环画布：4/19/4/0→21/21/136
│   ├── 自动化任务     4 个已发布实例：统计/启停/抽屉/模拟运行 + AI 管理员
│   └── 助理库         4 位助理四维档案 + 挂接技能/知识 + 新建草稿
└── 资源库
    ├── 流程库         L1–L5 五级树（10/61/255/438/4）+ 19 节点详情/SOP/AI 任务库
    ├── 技能库         20 项：搜索/分类/新建/编辑/删除 + AI 库管理员
    ├── 知识库         63 项
    ├── 工具库         17 项
    └── 模型库         4 个模型槽位（chat/embed/rerank/vlm）
```

应用内部自带深色导航（两层：工作空间 / 资源库可折叠）、面包屑、页面标题区，
与宿主侧栏视觉语言一致但**不重画宿主 shell**——宿主换主题不影响应用内部。

## 3. 架构

```
宿主进程（DSH）
├─ index.js → host/                     领域仓库 + 本地 API + agent 工具
│   ├─ store.js                         JSON 持久化、版本号、SSE 广播
│   ├─ routes.js                        GET /state · POST /reset · GET /sse
│   ├─ tools.js / ops.js                16 个 wb_* 工具（真改数据）
│   ├─ src/bridge.cjs                   每页 createSession('wb-<page>')，转发 assistant 流
│   ├─ src/index.cjs                    注册 sidebar.panellist + main
│   └─ src/panel.cjs                    WorkbenchV2Panel：iframe 铺满主面板
└─ 浏览器
    └─ iframe（srcDoc = ui/app.html，自包含单文件应用）
        ├─ 8 页路由 + 8 个 AI 面板
        └─ ui/agent-client.js           注入 token → 发指令/收 agent-delta/订阅 /sse
```

- **为什么 iframe**：规格要求页面视觉自成一体、深色导航固定；`srcDoc` 把应用样式完全隔离，
  避免与宿主 shell 的 CSS 变量（`--dsw-alias-*`）互相污染。宿主 CSP 允许内联脚本，实测可运行。
- **高度测量**：主面板用 `useLayoutEffect` + `ResizeObserver` 量可用高度，
  退回「窗口高 − 面板顶」，把 iframe 精确铺满，应用自己负责内部滚动。
- **零依赖**：客户端只用宿主注入的 `react` 与 `slots`/`layout` 能力；应用本身用原生 JS，
  不加载任何外部脚本 / 字体 / 图片。
- **每个页面一个真 agent**：`src/bridge.cjs` 用 `ctx.sessions.createSession()` 为 8 个页面各建一个会话，
  preset 由 `cordis.patch.yml` 的 8 个 `wb-*` 行提供（人设 + 时间上下文 + `wb_*` 工具 + 宿主能力）。
  助手的流式文本来自 `assistant/live-chunk`，落稿来自 `assistant/message`，桥接层换算成 `agent-delta`
  推给 iframe；用户的指令走 `session.prompt([{type:'text',text}], 'queue')`。
- **iframe 与宿主半的通道**：主面板把一次性 token 注入 iframe，页面用 `http()`（fetch `/state`、`POST /reset`）
  与 `EventSource('/sse')` 读写领域仓库；token 只对本次面板实例有效。

### 3.1 `wb_*` 工具（16 个，全部真改领域仓库）

| 域 | 工具 | 作用 |
|---|---|---|
| 流程 | `wb_status` / `wb_list_nodes` / `wb_get_node` | 流程概况、19 节点列表、单节点详情 |
| 流程 | `wb_update_node` / `wb_add_node` / `wb_delete_node` | 改节点名/人工门/输出物、增删节点 |
| 流程 | `wb_attach_resources` / `wb_auto_match` / `wb_publish_flow` | 给节点挂资源、自动匹配、发布上线 |
| 自动化 | `wb_list_automations` / `wb_automation_action` | 列实例、启停/立即运行 |
| 助理 | `wb_assistant_resources` | 读/改助理挂接的技能与知识 |
| 资源库 | `wb_list_resources` / `wb_resource_op` | 四库条目的查、增、改、删（编号规则与去重一致） |
| 任务库 | `wb_create_ai_task` | 生成并回填 AI 任务文档 |
| 通用 | `wb_open_ui` | 让页面跳到指定路由/抽屉，便于用户核对结果 |

## 4. 数据与状态

- 初次启动时由 `ui/app.html` 的 `DATA` 常量**播种**领域仓库：3 个任务模版（含 19 个节点与 SOP）、
  4 个 L5、4 位助理、20 技能 / 63 知识 / 17 工具 / 4 模型、4 个自动化实例、AI 任务库与知识条目。
- 之后唯一事实源是宿主半的 `host/store.js`（`node:sqlite` 落盘到插件存储目录），页面通过 `/state` 拉取、
  `/sse` 订阅变更；agent 工具改的也是同一份仓库，所以「助手改完页面立刻看到」。
- 页面内的临时状态（当前页、步骤、抽屉开关、未提交表单）仍只活在 iframe 内存。
- **刷新即重置**：`POST /reset` 把仓库重置回初始演示态——规格要求的「演示可重复」。

## 5. 关键交互约定

| 交互 | 约定 |
|---|---|
| 五步步骤条 | 步骤显示「序号+名称」，当前步高亮，第一步可回退重选任务 |
| 接入资料 | 弹窗勾选资料 → AI 分析 → 建议卡（接受/忽略）→ 节点 19→21 |
| 发布上线 | 弹窗填名称/频率/时间/通知 → 生成自动化实例 → 可跳转自动化页 |
| 自动化详情 | 右侧抽屉：触发配置、节点清单、运行台账、「立即运行」带进度 |
| 流程库 | 左树折叠/下钻，面包屑回退；SOP 四份可预览；AI 任务库生成任务草稿 |
| 资源库 | 表头搜索 + 分类筛选；编辑弹窗字段随库变化；删除有二次确认 |
| AI 面板 | 每页右侧一个，对应一个独立 DSH agent 会话；可自然语言直接改数据（改节点、启停任务、挂资源、增删条目），也支持「检查完整性/记批次/匹配资源」等意图 |
| 助手执行中 | 气泡显示流式文本与 typing；「停止」调 `session.cancel()`；页面切走后会话仍在后台按页续用 |

## 6. 构建

```
ui/app.html ──(JSON.stringify→module)──> src/generated/app-html.cjs
src/**/*.cjs ──(require 重写→__req)──> client.js   ← 宿主 __ModuleLoader__ 单文件 bundle
```

`node build.mjs` 两步一次跑完；`client.js` 是构建产物，不要手改。

## 7. 验收

- 45 条 E2E（规格 §11.2 TC-01…TC-45），三轮：1440 / 1280 / 1040 视口，第二三轮打乱顺序。
- 无头 Chrome 驱动真实 DSH Web 宿主：隔离 `e2e` profile → 点入口 → iframe 内断言 → 截图留证。
- 通过标准：三轮 45/45，无控制台报错；人工按 `docs/verification.md` 逐页点检。
- AI 助手验收：`agent-matrix.mjs` 8 页各发一条「必须调工具」的指令，断言仓库确实变化（8/8）；
  `agent-live.mjs` 走完整「气泡 → agent 回合 → 仓库」链路。

## 8. 已知边界

- 演示数据由宿主半 `node:sqlite` 落盘，不接外部业务库；清库 = `POST /reset`。
- 依赖宿主提供 `slots` 与 `layout`（`ctx.inject(['layout'])` 成对注入）；也依赖会话能力 `ctx.sessions`。
- 助手用当前 profile 的默认模型；profile 没配可用模型时助手只会转圈/报错（页面本身仍可用）。
- 仅做了桌面宽度适配（1440→1040 三档），移动端非目标。

## 9. 版本

- 2.1.0：8 页 AI 助手升级为**真实 DSH agent 会话**（8 个专属 preset + 16 个 `wb_*` 工具）；
  新增宿主半领域仓库（JSON 持久化 + SSE 增量同步）；新增 agent 矩阵与 live E2E。
- 2.0.0：单入口 V2 版（工作台五步闭环、自动化任务、助理库、流程库、四资源库、AI 面板）。
- 与 1.x（`dsh-data-workspace`，多入口侧栏版）并存会多出入口，建议停用旧版。