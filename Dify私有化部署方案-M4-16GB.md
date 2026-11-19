# Dify 私有化部署方案

**目标机器**：MacBook · Apple M4 · 16GB 统一内存 · macOS 26.5.2
**部署对象**：Dify 社区版 v1.20.0（AGPLv3）+ 本机 Ollama 本地模型
**编写日期**：2026-11-19
**适用场景**：数据治理知识库、制度问答、元数据/血缘文档检索、流程 Agent 原型验证

---

## 一、本机体检结论

| 检查项 | 实测值 | 判断 |
|---|---|---|
| 芯片架构 | Apple M4，arm64，10 核 | ✅ Dify 官方镜像支持 arm64，无需 Rosetta |
| 统一内存 | 16 GB（当前空闲 39%） | ⚠️ **唯一硬约束**，必须做减法 |
| 磁盘可用 | 632 GB | ✅ 充裕（全栈约需 25 GB） |
| 操作系统 | macOS 26.5.2 (25F84) | ✅ Colima / Docker Desktop 均支持 |
| 虚拟化能力 | `kern.hv_support = 1` | ✅ 可用轻量虚拟机跑容器 |
| 容器运行时 | **未安装** | ❗ 需先装 Colima |
| Ollama | 0.40.13，已监听 `*:11434` | ✅ 可复用，无需改动 |
| 已有本地模型 | qwen2.5:3b (1.9G)、qwen2.5:3b-64k (1.9G)、qwen2.5:7b (4.7G) | ✅ 开箱可用 |
| 已有云端模型 | deepseek-v4-pro、qwen3.5、gpt-oss:20b/120b（`:cloud` 后缀） | ⚠️ 走 ollama.com 云端，非本地推理，涉密数据不可用 |
| 端口 80 / 443 | 空闲 | ✅ Dify 默认端口可用 |
| 端口 3000 | Gitea 占用 | ⚠️ 避开 |
| 端口 5000 / 7000 | AirPlay 接收器占用 | ⚠️ 避开 |

**结论：可以跑，但必须"精简栈 + 小模型"。** 16GB 上全量 compose（含 knowledge_fs、collaboration、Milvus 等）会直接爆内存，本方案按 6GB 虚拟机 + 本机原生 Ollama 的组合设计。

---

## 二、总体架构

```
┌─────────────────────────── macOS 宿主机 (16GB) ───────────────────────────┐
│                                                                          │
│  ┌────────────── Colima 虚拟机 (6GB / 4核 / 60GB) ──────────────┐        │
│  │                                                              │        │
│  │   nginx:80  ──┬── web (Next.js 控制台)                        │        │
│  │               ├── api (Flask, :5001)                          │        │
│  │               └── plugin_daemon (插件运行时)                   │        │
│  │                                                              │        │
│  │   worker (Celery) · worker_beat · sandbox · agent_backend     │        │
│  │   db_postgres:5432 · redis:6379 · qdrant:6333                │        │
│  └──────────────────────────────────────────────────────────────┘        │
│                          │ host.docker.internal:11434                   │
│  ┌───────────────────────▼──────────────────────────────────────┐        │
│  │  Ollama 0.40.13（原生进程，Metal GPU 加速）                    │        │
│  │  推理：qwen2.5:7b / qwen2.5:3b-64k                           │        │
│  │  向量：bge-m3（需拉取，约 1.2GB）                             │        │
│  └──────────────────────────────────────────────────────────────┘        │
│                                                                          │
│  数据落盘：/Users/apple/dify/docker/volumes/  ← 全在本机，不出内网         │
└──────────────────────────────────────────────────────────────────────────┘
```

**两条铁律：**

1. **Ollama 必须在宿主机原生运行，不能塞进 Docker。** Mac 的 Docker 是虚拟机，无法直通 GPU，容器内跑 Ollama 只能纯 CPU，速度慢 5–10 倍。
2. **容器内访问宿主机必须走 `host.docker.internal`**，不要写 `127.0.0.1`——在容器里那是容器自己。

---

## 三、资源预算（决定成败的一张表）

### 3.1 容器侧

| 服务 | 空闲内存 | 峰值内存 | 说明 |
|---|---|---|---|
| nginx | 20 MB | 40 MB | 反向代理 |
| web | 180 MB | 350 MB | 控制台前端 |
| api | 450 MB | 1.2 GB | 核心后端，RAG 索引时最高 |
| worker | 420 MB | 1.1 GB | 异步任务（文档解析、索引） |
| worker_beat | 90 MB | 120 MB | 定时任务调度 |
| sandbox | 60 MB | 200 MB | 代码执行沙箱 |
| plugin_daemon | 120 MB | 600 MB | 插件运行时，装模型插件后增长 |
| agent_backend | 150 MB | 400 MB | Agent 执行后端 |
| db_postgres | 150 MB | 400 MB | 元数据库 |
| redis | 40 MB | 120 MB | 缓存 + 消息队列 |
| qdrant | 120 MB | 500 MB | 向量库 |
| ssrf_proxy ×2 | 50 MB | 80 MB | 出站代理 |
| **合计** | **≈ 1.85 GB** | **≈ 5.1 GB** | |

→ **Colima 分配 6 GB 是安全线**，留出突发余量。

### 3.2 宿主机侧总账

| 项目 | 占用 |
|---|---|
| macOS 系统基线 | 3.5 – 4.5 GB |
| 常驻应用（微信/钉钉/飞书/浏览器） | 3 – 5 GB |
| Colima 虚拟机 | 6 GB |
| Ollama + qwen2.5:7b | 5 GB |
| **合计** | **17.5 – 20 GB → 超了** |

**因此：日常跑 Dify 时改用 `qwen2.5:3b-64k`（2.5GB），或关闭 2–3 个 Electron 应用。** 想用 7B 就临时关掉微信/飞书。这是 16GB 机器的现实，方案里已经内置降级路径（见第八节）。

---

## 四、端口规划

| 端口 | 用途 | 当前状态 | 处理 |
|---|---|---|---|
| 80 | Dify Web / API 入口 | 空闲 | 直接用 |
| 8443 | Dify HTTPS（预留） | 空闲 | 预留，先不开证书 |
| 11434 | Ollama API | 已被 Ollama 占用 | 复用 |
| 5003 | 插件远程调试 | 空闲 | 默认 |
| 6333 | Qdrant | 容器内网 | 不对外暴露 |
| 5432 / 6379 | Postgres / Redis | 容器内网 | 不对外暴露 |
| 3000 | — | Gitea 占用 | **避开** |
| 5000 / 7000 | — | AirPlay 占用 | **避开** |

---

## 五、实施步骤

### Step 1 · 安装容器运行时（约 5 分钟）

```bash
brew install colima docker docker-compose
```

校验版本（Dify 1.20 要求 Compose ≥ v2.35.0）：

```bash
docker --version
docker compose version
```

> 若 `docker compose version` 报错，执行 `brew link docker-compose` 或把 `~/.docker/cli-plugins` 加入 PATH。

### Step 2 · 启动虚拟机（约 3 分钟）

```bash
colima start --cpu 4 --memory 6 --disk 60 --vm-type vz
docker context use colima
docker info | grep -E "CPUs|Total Memory"
```

**预期输出**：`CPUs: 4`、`Total Memory: 6GiB`。
后续想调内存：`colima stop && colima start --memory 8`（需重新应用）。

### Step 3 · 拉取 Dify 1.20.0（约 2 分钟，仅代码）

```bash
mkdir -p /Users/apple/dify && cd /Users/apple/dify
git clone --depth 1 --branch 1.20.0 https://github.com/langgenius/dify.git .
cd /Users/apple/dify/docker
cp .env.example .env
```

> 用 `--branch 1.20.0` 锁版本，避免 `main` 分支随时变动导致配置失效。

### Step 4 · 修改 `.env`（关键一步）

```bash
openssl rand -hex 32          # 复制输出，下一步要用
open -e /Users/apple/dify/docker/.env
```

把 `.env` 内容改成下面这样（**只保留这几项，其余默认值由 `envs/` 自动注入**）：

```dotenv
# 1) 只启用必要服务：qdrant 向量库 + postgres，去掉 collaboration（省 ~300MB）
COMPOSE_PROFILES=qdrant,postgresql

# 2) Agent 沙箱共享密钥，必填，否则 api 启动失败
DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN=粘贴刚才openssl生成的64位字符串

# 3) 端口（80 空闲，直接用；443 让给系统，HTTPS 走 8443 预留）
EXPOSE_NGINX_PORT=80
EXPOSE_NGINX_SSL_PORT=8443
```

**说明**：`knowledge-fs`、`milvus`、`elasticsearch`、`collaboration` 这些 profile **一律不启用**——它们在 16GB 机器上属于纯负担。向量库选 qdrant 而非 weaviate，因为 qdrant 内存占用约为 weaviate 的一半。

### Step 5 · 启动（首次约 15–25 分钟，需拉 12 个镜像 ≈ 15GB）

```bash
cd /Users/apple/dify/docker
docker compose pull
docker compose up -d
docker compose ps
```

**预期**：所有服务状态为 `running`，`db_postgres` 显示 `healthy`。

观察启动日志：

```bash
docker compose logs -f api
```

看到 `Application startup complete` 或 `Booting worker` 即成功。`Ctrl+C` 退出日志查看（不会停止容器）。

**常见故障处理：**

| 现象 | 原因 | 处理 |
|---|---|---|
| `api` 反复重启 | 缺 `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN` | 回 Step 4 补上 |
| `port is already allocated` | 80 被占 | `lsof -nP -iTCP:80 -sTCP:LISTEN` 查占用，改 `EXPOSE_NGINX_PORT=8080` |
| `no matching manifest for arm64` | 镜像架构缺失 | 加 `DOCKER_DEFAULT_PLATFORM=linux/arm64` 到 `.env` |
| 内存不足、容器被 OOM kill | Colima 内存给小了 | `colima stop && colima start --memory 8` |
| `db_postgres` 一直 unhealthy | 数据卷权限 | `docker compose down && rm -rf volumes/db/data && docker compose up -d` |

### Step 6 · 初始化与接入本地模型

**6.1 创建管理员**

浏览器打开 `http://localhost/install`，设置邮箱 + 密码（**密码务必记到密码管理器**，Dify 社区版无找回机制）。

**6.2 拉取中文 Embedding 模型**（向量检索质量的关键）

```bash
ollama pull bge-m3
```

约 1.2GB。`bge-m3` 是当前中文 RAG 场景综合表现最好的开源向量模型之一，比 `nomic-embed-text` 对中文友好得多。

**6.3 验证容器能否访问宿主机 Ollama**

```bash
cd /Users/apple/dify/docker
docker compose exec api curl -s http://host.docker.internal:11434/api/tags | head -c 300
```

- **返回模型 JSON** → 直接进 6.4。
- **连接被拒** → 取宿主机局域网 IP 兜底：

```bash
ipconfig getifaddr en0        # 例如 192.168.1.23
docker compose exec api curl -s http://192.168.1.23:11434/api/tags
```

用这个 IP 作为 Base URL（Colima 虚拟机可路由到宿主机 LAN）。

**6.4 在 Dify 中配置 Ollama**

路径：右上角头像 → **设置 → 模型供应商 → Ollama → 添加模型**

| 字段 | 填写值 |
|---|---|
| 模型类型 | LLM |
| 模型名称 | `qwen2.5:3b-64k`（省内存）或 `qwen2.5:7b`（质量优先） |
| Base URL | `http://host.docker.internal:11434` |
| 上下文长度 | `32000`（3b-64k 填 64000） |
| 模型类型上限 | `4096` |

再添加一个 **Text Embedding** 类型：模型名 `bge-m3`，Base URL 同上。

> **为什么不用 `:cloud` 后缀的模型**：`deepseek-v4-pro:cloud`、`qwen3.5:cloud` 是 Ollama 云端转发的，数据会出本机。治理文档涉密，只能走 `qwen2.5:*` 这类真正本地推理的模型。

### Step 7 · 建立第一个治理知识库

路径：**知识库 → 创建知识库 → 导入已有文本**

按文档类型分别建库，**不要混在一个库里**——分块策略和元数据字段不同，混建会显著拉低检索准确率。

| 文档类型 | 分块方式 | 分段长度 | 重叠 | 关键元数据 | 检索策略 |
|---|---|---|---|---|---|
| 治理制度 / 规范（PDF、Word） | 父子分段 | 父 1200 / 子 400 tokens | 60 | `doc_type` `domain` `version` `effective_date` `page` | 混合检索 + Rerank |
| 数据字典 / 术语表（Excel） | 自定义：按行切 | 每行一条 | 0 | `table_name` `field` `owner` `sensitivity` | 混合检索 |
| 流程文档（L1–L6 拆解） | 按标题层级切 | 600 tokens | 80 | `process_l1`~`process_l6` `owner` | 混合检索 + 元数据过滤 |
| 会议纪要 / 汇报材料 | 按议题切 | 500 tokens | 50 | `meeting_date` `attendees` `topic` | 向量检索 |
| 本体 / 建模笔记 | 按概念切 | 800 tokens | 100 | `concept` `source_book` `page` | 混合检索 + Rerank |

**检索参数建议**（知识库 → 召回设置）：

- 检索模式：**混合检索**（向量 + 关键词），权重向量 0.7 / 关键词 0.3
- Top K：`5`，Score 阈值 `0.35`
- Rerank 模型：暂不启用（16GB 跑 reranker 会挤掉生成模型），等换机器再加 `bge-reranker-v2-m3`

### Step 8 · 验收

```bash
cd /Users/apple/dify/docker

# 1) 容器状态
docker compose ps

# 2) 入口可达
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost

# 3) 虚拟机资源占用
colima list

# 4) 容器实际内存占用（按 MB 排序）
docker stats --no-stream --format "table {{.Name}}\t{{.MemUsage}}"

# 5) 宿主机内存压力
memory_pressure | tail -3
```

**验收标准：**

| 项目 | 通过标准 |
|---|---|
| 全部容器 | 均为 `running`，无 `Restarting` |
| `curl http://localhost` | 返回 `HTTP 200` |
| 登录控制台 | 可正常进入工作台 |
| 模型连通性 | 设置页 Ollama 模型显示绿色对勾 |
| 对话测试 | 输入"介绍一下数据治理的四大支柱"，3b 模型 15 秒内返回 |
| 知识库检索 | 上传 1 份 PDF，命中测试返回相关段落 + 页码 |
| 内存余量 | `memory_pressure` 空闲 ≥ 15%，swap 无持续增长 |
| 端口 | 80 仅监听本机，未暴露到公网 |

---

## 六、日常运维

### 6.1 启停

```bash
cd /Users/apple/dify/docker
docker compose stop          # 停容器，保留数据，释放内存
docker compose start         # 恢复
colima stop                  # 彻底释放 6GB（不用 Dify 时）
colima start                 # 下次使用
```

### 6.2 备份（建议每周，或每次改知识库前）

```bash
cd /Users/apple/dify/docker
mkdir -p /Users/apple/dify-backup

# 数据库
docker compose exec -T db_postgres pg_dump -U postgres dify \
  > /Users/apple/dify-backup/dify-db-$(date +%F).sql

# 文件与向量库
tar czf /Users/apple/dify-backup/dify-volumes-$(date +%F).tar.gz \
  volumes/app volumes/qdrant

# 清理 30 天前的备份
find /Users/apple/dify-backup -name "*.sql" -mtime +30 -delete
find /Users/apple/dify-backup -name "*.tar.gz" -mtime +30 -delete
```

### 6.3 升级

```bash
cd /Users/apple/dify
docker compose -f docker/docker-compose.yaml down     # 先备份！
git fetch --tags
git checkout 1.21.0                                   # 目标版本
cd docker && docker compose pull && docker compose up -d
```

**回滚**：`git checkout 1.20.0 && docker compose pull && docker compose up -d`。数据卷不动，可安全回退；但**跨大版本升级前必须备份**，数据库迁移通常不可逆。

### 6.4 内存调优（Ollama 侧）

```bash
# 模型闲置 5 分钟后卸载，避免长期占用 5GB
launchctl setenv OLLAMA_KEEP_ALIVE 5m
launchctl setenv OLLAMA_MAX_LOADED_MODELS 1
launchctl setenv OLLAMA_NUM_PARALLEL 1
```

设置后需重启 Ollama（菜单栏退出再打开）。验证：`ollama ps` 应只显示 1 个模型。

---

## 七、内存吃紧时的三档降级

| 档位 | 配置 | 容器内存 | 可用模型 | 适用 |
|---|---|---|---|---|
| **A · 标准（推荐）** | `COMPOSE_PROFILES=qdrant,postgresql`，Colima 6GB | ≈ 2–5 GB | qwen2.5:7b | 单人或 2–3 人试用，正式验证 |
| **B · 省内存** | 同上，Colima 4GB，`OLLAMA_KEEP_ALIVE=1m` | ≈ 2–3.5 GB | qwen2.5:3b-64k | 边工作边跑 Dify |
| **C · 极限** | 停 Dify，只用 Ollama + Open WebUI | 0 | qwen2.5:7b | 只做对话，不需要 RAG 编排 |

**B 档操作**：`colima stop && colima start --cpu 3 --memory 4 --disk 60`，同时把 api 的 worker 并发调低（`SERVER_WORKER_AMOUNT=1`）。

**C 档**：`docker run -d -p 8080:8080 --add-host=host.docker.internal:host-gateway -v open-webui:/app/backend/data --name open-webui ghcr.io/open-webui/open-webui:main`——但会失去 Workflow、知识流水线、发布 API 这些 Dify 的核心价值，只作应急。

---

## 八、风险与合规

| 风险 | 影响 | 应对 |
|---|---|---|
| **16GB 内存天花板** | 并发 3 人以上会明显卡顿 | 定位为个人/小组验证环境，正式团队使用需上服务器或买 Dify 企业版 |
| **AGPLv3 协议** | 内部使用无义务开源；**一旦把修改后的 Dify 作为对外服务提供**，须开放源码 | 内部治理平台使用无风险；对外 SaaS 化需评估或购商业授权 |
| **本地模型能力有限** | 7B/3B 模型在复杂推理、长文档归纳上明显弱于云端大模型 | 定位为"检索 + 归纳"，不要指望它做深度分析；关键结论人工复核 |
| **Ollama 云端模型误用** | `:cloud` 模型会把数据发到 ollama.com | 在 Dify 里**只配置本地模型**，不添加 `:cloud` 条目 |
| **单机无高可用** | 机器故障 = 服务中断 | 定期备份到外置盘或内网 NAS；重要知识库文档保留原始文件 |
| **端口暴露** | 80 端口若被局域网访问，等于开放治理数据 | 默认只监听本机；需共享时走内网 + nginx Basic Auth，**不要直接暴露公网** |
| **Dify 无密码找回** | 管理员密码丢失需改数据库 | 密码入密码管理器，另存一份到 1Password/Keychain |

---

## 九、后续演进路线

| 阶段 | 目标 | 关键动作 |
|---|---|---|
| **第 1 周** | 跑通单机验证 | 完成 Step 1–8，建立 1 个制度库，跑 20 个真实问题看命中率 |
| **第 2–3 周** | 治理场景落地 | 建 4 个库（制度/字典/流程/纪要），搭 2 个 Workflow：制度问答、元数据查询 |
| **第 1 个月** | 输出效果评估 | 统计命中率、平均响应时间、人工复核比例，形成可汇报的量化结论 |
| **第 2 个月** | 团队共享 | 迁到内网服务器（32GB+ 起），启用 `collaboration` profile，配 SSO |
| **第 3 个月** | 生产化 | 评估 Dify 企业版（多租户、RBAC、审计日志、国密加密）或阿里云 DMS 托管版 |

---

## 十、一页速查

```bash
# 启动全套
colima start && cd /Users/apple/dify/docker && docker compose up -d

# 看状态
docker compose ps && docker stats --no-stream

# 看日志
docker compose logs -f api

# 停全套（释放内存）
docker compose stop && colima stop

# 备份
docker compose exec -T db_postgres pg_dump -U postgres dify > ~/dify-backup/db-$(date +%F).sql
```

| 地址 | 用途 |
|---|---|
| `http://localhost` | Dify 控制台 |
| `http://localhost/install` | 首次初始化 |
| `http://host.docker.internal:11434` | 容器内访问 Ollama 的地址 |
| `/Users/apple/dify/docker/volumes/` | 全部数据落盘位置 |
| `/Users/apple/dify-backup/` | 备份目录 |

---

*本文档基于 2026-11-19 实测环境与 Dify v1.20.0 官方 compose 编写。镜像版本、profile 名称随 Dify 迭代可能变化，升级前请核对 `docker/.env.example` 与 `envs/` 目录。*
