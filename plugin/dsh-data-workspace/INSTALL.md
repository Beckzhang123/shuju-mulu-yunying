# 安装与使用指南

本插件通过 **Git 源插件市场**（Custom plugin indexes）分发，在任意电脑上都能装。

> ⚠️ **先看这一条**：安装对话框里如果有 **Registry / 注册源** 选项，**必须留默认（npm / npmmirror）**，
> 千万不要把下面这个「市场索引地址」粘到 Registry 输入框里——索引不是 npm 注册表，
> 粘进去会让 pnpm 把索引地址当 registry，所有依赖都 404。详见 [六、故障排查](#六故障排查)。

---

## 一、先装市场索引（一次性）

DSH 的「插件市场」面板（Plugin Market）默认只认官方源。这个插件放在个人 GitHub 仓库，
所以先让 DSH 认识这个市场。

**方式 A：界面操作（推荐）**

1. 打开 DSH → **插件 / Plugin** → **插件市场 / Marketplace**
2. 找到 **Custom plugin indexes**（自定义插件索引），点 **Add / 添加**
3. 填入索引地址（国内网络优先用 jsDelivr 那条，GitHub raw 常被重置）：

   ```
   https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin-market/index.json
   ```

   备用：

   ```
   https://raw.githubusercontent.com/Beckzhang123/shuju-mulu-yunying/master/plugin-market/index.json
   ```

4. 保存。等它刷新后，列表里会出现 **Data workspace（数据工作台）**。

**方式 B：改 profile 文件**

在 profile 的 `cordis.patch.yml` 里加（这是 DSH 实际使用的配置位置）：

```yaml
- id: plugin-market
  name: "@deepseek-ai/dsh-plugin-market"
  config:
    indexes:
      - https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin-market/index.json
```

> profile 目录：`~/.dsh/profiles/<profile-name>/`（macOS / Linux）。

---

## 二、安装插件

在 **插件市场** 面板里找到 **Data workspace**，点 **Install / 安装**，然后 **Enable / 启用**。

装完重启 DSH（或刷新 Web 界面）即可看到侧边栏多出 5 个面板：
**资源库 / 任务库 / 助理库 / 工作台 / 自动化任务**。

> 插件是纯前端 + 本地存储，不需要后端服务，不需要账号，不访问外部接口。
> 安装后数据落在该浏览器的 `localStorage`，**换电脑不会自动同步**，需要用面板里的导出功能迁移。

---

## 三、从命令行安装（备选，也是最稳的方式）

不想点界面、或界面安装报错时，用 DSH 自带的插件命令（实测可用）：

```bash
# 方式 1：从 tarball 装（最快，秒级，完全不碰 git 和 registry）
dsh plugin --profile <你的profile> add "/绝对路径/dsh-data-workspace-1.0.0.tgz"

# 方式 2：从 Git 源装（要先克隆仓库，国内网络约 10+ 分钟）
dsh plugin --profile <你的profile> add "git+https://github.com/Beckzhang123/shuju-mulu-yunying.git#<40位commit>&path:/plugin/dsh-data-workspace"
```

`<40位commit>` 取市场索引里 `plugins[0].versions[0].source.commit` 的值。
装完 profile 的 `package.json` 会自动多出 dependency 和 `dsh.profile.bundles` 条目，**重启 DSH** 生效。

`dsh` 可执行文件位置（macOS 桌面版）：`/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh`。

---

## 四、五个面板怎么用

### 1. 资源库

左侧按六类资源筛选（技能 / 知识 / 模型槽位 / 工具 / 模板 / 助理），右侧四个页签：

- **正文** — 查看并直接编辑该资源的 Markdown 正文
- **字段** — 改名称、分类、状态等结构化字段
- **被引用** — 谁引用了它（反向索引）
- **历史** — 改动前的快照，可回滚

删除是**软删除**：进回收站，可恢复。

### 2. 任务库

把一个复杂任务拆成 **L4 → L5 → 节点**，并在节点上标注决策点。

1. 点「新建拆解」，写下任务目标
2. 点「AI 拆解」或直接**粘贴 AI 产出的 JSON 拆解结果**
3. 逐节点审核：**通过 / 驳回**
4. 全部通过后**入库**，成为一条可复用流程

入库的流程会在**工作台**左侧列表里出现，可以直接编排。

### 3. 助理库

每个助理是一份**四维档案**：

| 维度 | 内容 |
|---|---|
| 身份与定位 | 这个助理是谁、服务谁、承担什么结果 |
| 核心职责 | 一件能独立验收的事，产出物与验收口径写清 |
| 分工边界 | 协作对象与交接物；什么情况必须停下交给人 |
| 工作纪律 | 红线：永远不做的动作；留痕要求：结论落到可复核的证据 |

**四维缺一不可**；有条目被驳回或待审时不能发布。可导入 AI 产出的 JSON 档案作起点。

### 4. 工作台

把**任务流 × 资源 × 助理**编排成一条自动化任务，走六步闭环：

1. **选任务流** — 左列挑一条流程，横向铺出任务节点
2. **自动编排** — 按节点依赖补齐技能 / 知识 / 模型 / 工具，决策点自动挂助理
3. **AI 模拟测试** — 逐节点体检：缺资源、缺产出、缺助理、双签不足、悬空引用、依赖缺口
4. **补足细节** — 可自动修的问题一键修，不可修的给人工指引
5. **人工确认** — 错误数为 0 才允许发布
6. **发布为自动化任务** — 产出 `dgp.automation/v2` 契约，可导出 JSON 归档

模拟测试的问题码：`no-resource` / `no-output` / `no-assistant` / `dual-sign` / `dangling` /
`gap-tool` / `gap-knowledge`。

### 5. 自动化任务

**汇总**两处来源，一张列表看全：

- 宿主自己注册的**定时任务**（`remote.schedule`）
- 工作台**已发布**的自动化任务

左列筛选来源/状态，右列看触发器、节点、绑定、测试结论。可统一启停、查看契约 JSON。

---

## 五、数据迁移

数据在浏览器 `localStorage`，键名前缀 `dgp-workspace/`：

| 键 | 内容 |
|---|---|
| `dgp-workspace/overlay/v1` | 资源库改动（字段 / 正文 / 新增 / 软删除 / 快照） |
| `dgp-workspace/tasklib/v1` | 任务库草案与流程 |
| `dgp-workspace/assistants/v1` | 助理库草案 |
| `dgp-workspace/workbench/v1` | 工作台编排与已发布成品 |
| `dgp-workspace/assemblies/v1` | 组装蓝图 |

换电脑时在旧电脑用面板的**导出**功能产出 JSON，在新电脑用对应面板的**导入**功能还原。

---

## 六、故障排查

### ❌ 安装失败：`pnpm ... 404` / `ECONNRESET`，且错误 URL 里带着 `plugin-market/index.json`

**症状**：安装时 pnpm 报

```
GET https://raw.githubusercontent.com/Beckzhang123/shuju-mulu-yunying/master/plugin-market/index.json/@xmanrui%2Fdsh-im ... (ECONNRESET)
[ERR_PNPM_FETCH_404] ... Not Found - 404
```

**原因**：安装对话框里有一个「**安装源**」（Registry）折叠项，DSH 会**记住上次的选择**并自动套用。
如果把「市场索引地址」粘进了「自定义地址」，之后每次安装都会把索引地址当成 npm 注册表，
去它后面拼包名（变成 `index.json/@scope/pkg`），所以全部 404 / ECONNRESET。

**修法（任选其一）**：

1. **界面里改回来**（最快，一次修好并记住）：安装对话框 → 点「**安装源**」展开 →
   选「**默认安装源**」（或「npm 官方源 / 中国大陆镜像源」）→ 再装。
   如果刚失败过，失败面板上也有「**更换安装源**」按钮，点它改。
   ⚠️ 「安装源」填的是 **npm 注册表地址**；GitHub 仓库索引地址属于「Custom plugin indexes」，
   不要填到这里。
2. **绕开界面**：用 [三、从命令行安装](#三从命令行安装备选也是最稳的方式) 的 tarball 方式。
   命令行走 profile 的 registry 配置，不受对话框这个记忆值影响（实测 3.3 秒装完）。
3. **清掉记忆值**：彻底退出 DSH 桌面版后，清掉 localStorage 键
   `dsh.plugin-manager.install-registry`（位置：
   `~/Library/Application Support/@deepseek-ai/dsh-desktop/Local Storage/leveldb/`），重启后恢复默认。

> 附：git 源 / `.tgz` 直链本身「不经过安装源」，但安装时 pnpm 会用当前 registry 重新解析整个 profile，
> 所以这个记忆值有毒时，**照样会失败**——这也是为什么必须先把它改回默认。

### 其它常见问题

**Q：插件市场里看不到「Data workspace」。**
A：先确认第 1 步的索引已添加并保存。索引是 GitHub 上的静态 JSON，若刚推完可等 1–2 分钟让 CDN 刷新，
或直接访问该 URL 确认能返回 JSON。

**Q：装上了但侧边栏没有面板。**
A：确认插件已 **Enable**；宿主侧变更需要**重启 DSH** 才生效，刷新页面不一定够。

**Q：会不会覆盖宿主原有的「自动化任务」面板？**
A：不会。宿主面板在「设置 / Settings」下，本插件的 5 个面板在侧边栏「工作台 / Workspace」分组内，
两者共存。

**Q：版本怎么升级？**
A：在插件市场点 **Update**。索引里记录了 `commit`，更新会拉到最新提交。

---

## 七、源码

- 插件源码：<https://github.com/Beckzhang123/shuju-mulu-yunying/tree/master/plugin/dsh-data-workspace>
- 市场索引：<https://github.com/Beckzhang123/shuju-mulu-yunying/tree/master/plugin-market/index.json>
- 底库数据源：《数据目录重构资源编目.xlsx》（仓库根目录）
