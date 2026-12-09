# 数据工作台 V2.1

DSH 客户端插件：在侧边栏挂**一个入口**——「数据工作台V2.1」，点进去就是完整的**数据治理工作空间**，
内含 8 个页面：

| 页面 | 说明 |
|---|---|
| 工作台 | 选任务 → 接入资料 → 对话修正 → 匹配资源 → 发布上线，五步闭环，画布按 L5 分组展示 19 个节点与 4 道人工门 |
| 自动化任务 | 汇总已发布实例（4 个），统计 / 启停 / 详情抽屉 / 模拟运行，配 AI 管理员 |
| 助理库 | 4 位助理，身份与定位 / 核心职责 / 分工边界 / 工作纪律四维档案，可挂接技能与知识、新建草稿 |
| 流程库 | L1–L5 五级树（10 / 61 / 255 / 438 / 4）与 19 个任务节点（S1–S19），下钻详情、SOP 文档、AI 任务库 |
| 技能库 / 知识库 / 工具库 / 模型库 | 20 技能、63 知识、17 工具、4 模型槽位，搜索 / 筛选 / 新建 / 编辑 / 删除，配库管理 AI |

全部按《数据治理工作空间_功能规格说明书_V1.0》（`docs/spec.md`，179 KB，12 章 + 附录 A–D）实现。

**每页右侧的 AI 助手不是预设文案机器人**：8 个页面各接一个**真实 DSH agent 会话**（独立 preset、独立上下文），
助手能调用 16 个 `wb_*` 工具真正读写领域数据——改节点名与人工门、启停自动化、给助理挂技能、增删资源库条目，
页面上立刻能看到变化。

## 页面预览

| 工作台（五步闭环） | 自动化任务 |
|---|---|
| ![工作台](docs/screenshots/workbench.png) | ![自动化任务](docs/screenshots/automations.png) |

| 助理库（四维档案） | 流程库（五级树 + 节点详情） |
|---|---|
| ![助理库](docs/screenshots/assistants.png) | ![流程库](docs/screenshots/tasks.png) |

## 设计要点

- **单入口**：左侧栏只注册一个面板，内部自带深色导航与 8 页路由；导航配色沿用宿主深色侧栏样式，
  不重画宿主 shell（规格 §0.2 视觉基线要求）。
- **页面与宿主隔离**：主面板把一份自包含的单文件应用（`ui/app.html`，内联 CSS + 原生 JS）
  放进 `srcDoc` iframe，应用自身的 `html/body` 样式不会污染宿主，宿主换主题也不会串色。
- **宿主半 + 领域仓库**：`host/` 在宿主进程内维护领域数据（workflow / automations / assistants / resources），
  通过本地 HTTP API（`/state`、`/reset`、`/sse`）与页面实时同步；不接外部数据库、不发外部网络请求。
- **8 个真实 AI 助手**：`src/bridge.cjs` 为每个页面 `createSession` 一个独立 DSH 会话（preset 见 `cordis.patch.yml`
  的 8 个 `wb-*` 行），把 `assistant/live-chunk` 与落稿消息转成 `agent-delta` 推给页面；助手可调用
  `wb_update_node` / `wb_automation_action` / `wb_assistant_resources` / `wb_resource_op` 等工具真正改数据。
- **模型沿用当前 profile**：助手用该 DSH profile 的默认模型，换 profile 模型即换底座，插件不绑定模型。
- **刷新即重置**：演示数据仍可一键回到初始态（宿主半 `POST /reset`）——规格要求的「演示可重复」。
- **零运行时依赖**：客户端只用到宿主提供的 `react` 与 `slots` / `layout` 能力，没有额外 npm 包。

## 安装

见 [INSTALL.md](INSTALL.md)：走**插件市场索引**（自定义 Git 源），或从本目录**本地安装**。

## 开发

```bash
node build.mjs               # ui/app.html → src/generated/app-html.cjs → client.js（单文件 bundle）
node test/e2e/run.mjs        # 45 条 E2E（单轮）
node test/e2e/run.mjs --rounds 3   # 验收三轮（1440 / 1280 / 1040 视口 + 打乱顺序）
```

E2E 用本机 Chrome 无头驱动真实 DSH Web 宿主：起一个隔离 `e2e` profile、链接本插件、点侧边栏入口、
在 iframe 里跑完 45 条用例并截图留证（`test/reports/`）。见 [docs/verification.md](docs/verification.md)。

## 目录结构

```
build.mjs                 # 两步构建：单文件应用打进字符串模块 → src/**/*.cjs 打成 client.js
index.js                  # 宿主半：装载 host/（领域仓库 + HTTP 路由 + wb_* 工具）并导出 client bundle
host/store.js             # 进程内领域仓库：node:sqlite 持久化 + SSE 广播 + 版本号
host/routes.js            # 本地 HTTP API：GET /state、POST /reset、GET /sse
host/tools.js             # 16 个 wb_* agent 工具（改节点/自动化/助理/资源库）
host/ops.js               # 工具的业务实现
src/bridge.cjs            # 页面 ↔ DSH 会话桥：每页 createSession + 流式回复转 agent-delta
ui/agent-client.js        # 页面侧桥：token 注入、iframe 内 fetch/SSE、发送与停止
client.js                 # 构建产物：宿主 __ModuleLoader__ 期望的单文件 bundle（勿手改）
cordis.patch.yml          # bundle patch：插入 data-workbench-v2 行
ui/app.html               # 应用源码：8 个页面 + 内置数据（唯一需要改 UI 的地方）
src/index.cjs             # 客户端入口：注册 sidebar.panellist + main 两个 slot
src/panel.cjs             # 主面板：按像素高度把 iframe 铺满，srcDoc 载入应用
src/icon.cjs              # 侧边栏图标（React SVG）
src/generated/            # 构建产物：app.html 的字符串模块（勿手改）
locale/zh.json|en.json    # 市场展示的标题 / 描述 / 详细页
docs/spec.md              # 功能规格说明书（验收基线）
docs/DETAIL.md            # 插件设计说明（市场「详情」页用这份）
docs/verification.md      # 验收与人工点检手册
test/e2e/                 # 45 条 E2E 用例、无头宿主、报告
test/e2e/agent-matrix.mjs # 8 页 × 真实 agent 工具调用矩阵（8/8）
test/e2e/agent-live.mjs   # 单条 live：页面发指令 → agent 回合 → 仓库变化
test/e2e/agent-probe.mjs  # 会话调试探针（排查桥接用）
scripts/                  # 打包/提审辅助脚本
```

## 验收

`docs/spec.md` §11.2 的 45 条 E2E 用例（TC-01 … TC-45），三轮（1440 / 1280 / 1040 视口、第二三轮打乱顺序）
全部通过才算交付。当前状态见 [docs/verification.md](docs/verification.md)。

AI 助手另有三层验证：

```bash
node test/e2e/agent-matrix.mjs   # 8 页各发一条要求真调工具的指令，断言仓库被改（每页独立 preset）
node test/e2e/agent-live.mjs     # 页面气泡发指令 → 真实 agent 回合 → 仓库状态变化
node test/e2e/agent-probe.mjs    # 单会话探针，排查「大会话不产生事件」这类问题
```

## License

MIT
