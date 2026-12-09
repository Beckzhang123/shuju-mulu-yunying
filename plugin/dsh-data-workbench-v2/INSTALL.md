# 安装与使用指南

本插件通过 **Git 源插件市场**（Custom plugin indexes)分发，也可以从本目录本地安装。

> ⚠️ **先看这一条**：安装对话框里如果有 **Registry / 注册源** 选项，**必须留默认（npm / npmmirror）**，
> 千万不要把下面这个「市场索引地址」粘到 Registry 输入框里——索引不是 npm 注册表，
> 粘进去会让 pnpm 把索引地址当 registry，所有依赖都 404。

---

## 一、装市场索引（一次性）

DSH 的「插件市场」面板默认只认官方源。本插件放在个人 GitHub 仓库，先让 DSH 认识这个市场。

**方式 A：界面操作（推荐）**

1. 打开 DSH → **插件 / Plugin** → **插件市场 / Marketplace**
2. 找到 **Custom plugin indexes**（自定义插件索引），点 **Add / 添加**
3. 填入索引地址（国内网络优先用 jsDelivr，GitHub raw 常被重置）：

   ```
   https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin-market/index.json
   ```

   备用：

   ```
   https://raw.githubusercontent.com/Beckzhang123/shuju-mulu-yunying/master/plugin-market/index.json
   ```

**方式 B：配置文件**

编辑 `~/.dsh/plugin-market/indexes.json`（不存在就新建）：

```json
{
  "indexes": [
    "https://cdn.jsdelivr.net/gh/Beckzhang123/shuju-mulu-yunying@master/plugin-market/index.json"
  ]
}
```

重启 DSH。

---

## 二、安装插件

1. 插件市场 → 搜索 **数据工作台 V2.0**（或包名 `dsh-data-workbench-v2`）
2. 点 **安装 / Install**，等安装完成
3. **新开一个会话**（或刷新页面），侧边栏出现 **数据工作台V2.0** 图标
4. 点进去就是完整应用；也可在命令面板搜「数据工作台V2.0」

装完的版本号应与 `package.json` 的 `version`（2.0.0）一致。

### 本地安装（开发用）

不连市场，直接把本目录装进某个 profile：

```bash
# 在插件目录里
node build.mjs                       # 先构建出 client.js

# 装进 desktop profile（profile 目录按本机实际情况）
dsh --profile desktop plugin install ./dsh-data-workbench-v2
```

或者用 DSH 桌面端 → 插件 → **从本地目录安装** → 选这个目录。

> 装完在「插件」里能看到 `data-workbench-v2` 行，状态为已启用即可。
> 若面板没出现，先确认装在了你**当前正在用**的 profile 下，再刷新页面。

---

## 三、使用

### 3.1 工作台（默认页）

1. 左上「选择任务」：三张任务卡（业务数据目录挂载 / 数据质量稽核 / 指标口径变更治理）
2. 选「业务数据目录挂载」：4 个 L5、19 个节点、4 道人工门、0/19 已配资源
3. 「接入资料」：选 2 份资料确认 → AI 分析并给 3 条建议 → 「应用建议」节点 19→21
4. 「自动匹配资源」：匹配 21/21、绑定 136 项资源
5. 「发布上线」：填名称与频率 → 确认 → 自动化任务页出现新实例
6. 右侧 AI 面板可对话：「检查流程完整性」「这批是销售域 128 张表」「帮我匹配资源」

### 3.2 自动化任务

- 统计 4 个实例、运行中 3 个、平均成功率 97.9%
- 每行：启动 / 暂停 / 详情；详情抽屉里有触发、节点、运行台账、「立即运行」（约 2.6 秒进度）
- 右侧 AI 管理员：问「统计运行状态」「哪些任务已暂停」「查看 A-001」「立即运行 A-001」

### 3.3 助理库 / 流程库 / 四个资源子库

- 助理库：4 位助理可切换；「挂接资源」弹窗里勾选技能 / 知识；「新建助理」保存为草稿
- 流程库：左树点 L1→L5 逐级下钻，右侧出详情与面包屑；SOP 四份可预览；右下 AI 任务库可检索
- 技能库 / 知识库 / 工具库 / 模型库：搜索、分类筛选、新建、编辑、删除，右侧 AI 库管理员

> 所有演示数据由插件宿主半维护，**刷新即重置为初始演示态**——这是设计如此，不是 bug。

### 3.4 AI 助手（真实 agent，不是问答脚本）

每页右侧的助手是一个**独立的 DSH agent 会话**，有自己的 preset、人设、上下文和工具集：

| 页面 | preset | 能干什么（工具） |
|---|---|---|
| 工作台 | `wb-workbench` | 改名字/核心动作/交付物/人工门、加删节点、挂资源、发起发布 |
| 自动化任务 | `wb-automations` | 统计口径、启动/暂停、立即运行、查台账 |
| 助理库 | `wb-assistants` | 新建草稿、挂接/取消技能与知识、改四维档案 |
| 流程库 | `wb-tasks` | 查 L1–L5 与节点详情、SOP、AI 任务库生成 |
| 技能库 / 知识库 / 工具库 / 模型库 | `wb-skills` … `wb-models` | 搜索、新建、编辑、删除本库条目（`wb_resource_op`） |

运行前提：当前 DSH profile 里**有可用模型**（已登录或配了 API key）。第一次发送会为该页面创建一个
DSH 会话（标题形如 `数据工作台 · 工作台`），之后每页各用各的会话；工具调用会真实改上面的数据，
页面上能立刻看到结果。

---

## 四、升级 / 卸载

- **升级**：市场里点「更新」，或重新安装；装完刷新页面。版本看 README / 市场条目。
- **卸载**：插件 → 找到 `dsh-data-workbench-v2` → 禁用或卸载 → 刷新页面，侧边栏入口消失。

---

## 五、常见问题

| 现象 | 处理 |
|---|---|
| 市场里搜不到 | 索引没加成功；用浏览器直接打开索引地址，能返回 JSON 才算成功 |
| 装完侧边栏没有入口 | 装错 profile / 没刷新；确认插件行是「已启用」后重开页面 |
| 面板空白 | 先 `node build.mjs` 重新构建再装；本仓库 `client.js` 是构建产物，不要手改 |
| 版本显示旧 | 市场缓存；jsDelivr 有分钟级缓存，等一会或改用 raw 地址 |
| 页面数据被改乱 | 刷新页面即恢复初始态 |
| AI 助手一直转圈 / 不回 | 当前 profile 模型不可用（未登录、key 失效、被限流）；先在普通会话里试一句，能回再回来试 |
| AI 说「没有可用工具」 | 插件版本低于 2.1.0（没有宿主半与 `wb_*` 工具）；升级到 2.1.0 后重开 DSH |

---

## 六、开发与验收

```bash
node build.mjs                       # 构建 client.js
node test/e2e/run.mjs                # 45 条 E2E 单轮
node test/e2e/agent-matrix.mjs       # 8 页 AI 助手真实工具调用矩阵
node test/e2e/run.mjs --rounds 3     # 验收三轮
```

E2E 需要本机 Chrome。详细手册见 [docs/verification.md](docs/verification.md)。
