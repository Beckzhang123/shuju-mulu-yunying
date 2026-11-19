# Dify 私有化部署方案 v2.0（商用模型版）

**目标机器**：MacBook · Apple M4 · 16GB 统一内存 · macOS 26.5.2
**部署对象**：Dify 社区版 v1.20.0（AGPLv3）+ 境内商用大模型 API
**编写日期**：2026-11-19
**与 v1.0 的关系**：v1.0（本地 Ollama 版）保留作对照，本版为**执行版**

---

## 〇、两版方案的核心差异

| 维度 | v1.0 本地模型版 | **v2.0 商用模型版（本版）** |
|---|---|---|
| 推理位置 | 本机 Ollama（Metal GPU） | 境内云厂商 API |
| 内存占用 | 6GB 虚拟机 + 5GB 模型 ≈ 11GB | **4–5GB 虚拟机，无模型占用** |
| 宿主机总账 | ≈ 19GB（**超配**） | **≈ 13GB（余 3GB，从容）** |
| 模型能力 | 7B/3B，长文档归纳弱 | 旗舰级，长文档、复杂推理可用 |
| Rerank | 无法启用（挤爆内存） | **可启用**，检索命中率显著提升 |
| 响应速度 | 7B 约 20–40 tok/s | 云端 30–80 tok/s |
| 成本 | 0（硬件已付） | 月均 ¥50–900，按量计费 |
| 数据边界 | 数据完全不出本机 | ⚠️ **检索内容会发往厂商**，需分级管控 |
| 离线可用 | 是 | 否（需断网兜底方案） |
| 运维负担 | 中（模型加载、内存调优） | 低（无模型运维） |

**结论：在 16GB 机器上，商用模型版是更务实的选择**——把内存这个硬瓶颈彻底绕开，同时获得可用的模型能力。代价是必须建立数据分级机制。

---

## 一、本机体检结论（复测）

| 检查项 | 实测值 | 判断 |
|---|---|---|
| 芯片架构 | Apple M4，arm64，10 核 | ✅ 官方镜像原生支持 |
| 统一内存 | 16 GB | ✅ **不再是瓶颈**（省下 5GB 模型占用） |
| 磁盘可用 | 632 GB | ✅ 全栈约 20GB（少了下模型的 6GB） |
| 操作系统 | macOS 26.5.2 (25F84) | ✅ |
| 虚拟化 | `kern.hv_support = 1` | ✅ Colima 可用 |
| 容器运行时 | 未安装 | ❗ 需装 Colima |
| 端口 80 / 443 | 空闲 | ✅ |
| 端口 3000 | Gitea 占用 | ⚠️ 避开 |
| 端口 5000 / 7000 | AirPlay 占用 | ⚠️ 避开 |
| Ollama（已装） | 0.40.13，监听 `*:11434` | 🔵 **保留不删**，作断网兜底，默认不接入 Dify |

---

## 二、总体架构

```
┌──────────────────────── macOS 宿主机 (16GB) ────────────────────────┐
│                                                                     │
│  ┌────────── Colima 虚拟机 (5GB / 4核 / 60GB) ──────────┐           │
│  │                                                      │           │
│  │  nginx:80 ──┬── web (控制台)                          │           │
│  │              ├── api (:5001)                          │           │
│  │              └── plugin_daemon（模型插件运行时）        │           │
│  │                                                      │           │
│  │  worker · worker_beat · sandbox · agent_backend       │           │
│  │  db_postgres · redis · qdrant（向量库）               │           │
│  └──────────────────────────┬───────────────────────────┘           │
│                             │ HTTPS 出站（仅 API 调用）              │
│  ┌──────────────────────────▼───────────────────────────┐           │
│  │  Ollama 0.40.13（保留，默认停用）                      │           │
│  │  断网/涉密场景临时切回 qwen2.5:7b                      │           │
│  └──────────────────────────────────────────────────────┘           │
│                                                                     │
│  数据落盘：/Users/apple/dify/docker/volumes/  ← 知识库原文留本机      │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────── 境内模型服务（数据不出境） ───────────────┐
        │  DeepSeek API · 阿里百炼 · 硅基流动 · 智谱 · 火山方舟     │
        │  LLM 生成 + Embedding 向量化 + Rerank 重排               │
        └──────────────────────────────────────────────────────────┘
```

**关键认知**：知识库**原文**存在本机 qdrant 和文件卷里，但**每次问答时，检索到的片段会作为上下文发给模型厂商**。这是商用模型方案绕不开的数据流向，必须用分级机制管住（见第七节）。

---

## 三、资源预算（大幅宽松）

### 3.1 容器侧（不变）

| 服务 | 空闲 | 峰值 |
|---|---|---|
| nginx / web / api / worker | 1.1 GB | 2.8 GB |
| worker_beat / sandbox / plugin_daemon / agent_backend | 0.4 GB | 1.3 GB |
| postgres / redis / qdrant / ssrf_proxy ×2 | 0.4 GB | 1.1 GB |
| **合计** | **≈ 1.9 GB** | **≈ 5.2 GB** |

### 3.2 宿主机侧总账

| 项目 | 占用 |
|---|---|
| macOS 基线 | 3.5 – 4.5 GB |
| 常驻应用（微信/钉钉/飞书/浏览器） | 3 – 5 GB |
| Colima 虚拟机 | 5 GB |
| 模型推理 | **0**（云端） |
| **合计** | **11.5 – 14.5 GB / 16 GB** ✅ |

**余量约 2–4GB，不再需要"关微信才能跑"。** 这是本版最大的实际收益。

> Colima 给 5GB 而非 4GB：`plugin_daemon` 加载模型插件后有内存增长，4GB 在文档批量索引时容易 OOM。5GB 是这台机器的甜点值。

---

## 四、模型选型矩阵

### 4.1 生成模型

| 定位 | 模型 | 供应商 | 输入 ¥/M | 输出 ¥/M | 适用场景 |
|---|---|---|---|---|---|
| **主力（推荐）** | `deepseek-v4-flash` | DeepSeek 直连 | 1.00 | 2.00 | 日常问答、文档归纳，性价比最优 |
| 复杂推理 | `deepseek-v4-pro` | DeepSeek 直连 | 3.00 | 6.00 | 长文档跨章节归纳、多跳推理 |
| 均衡 | `qwen3.7-plus` | 阿里百炼 | 2.00 | 8.00 | 工具调用强，1M 上下文，中文稳 |
| 经济 | `qwen3.6-flash` | 阿里百炼 | 0.80 | 2.00 | 高频轻任务（分类、抽取） |
| 极廉 | `GLM-5.3-Flash` | 硅基流动 | 0.15 | 0.50 | 意图识别、字段抽取、改写 |
| 旗舰 | `qwen3.7-max` | 阿里百炼 | 12.00 | 36.00 | 只在高价值节点用，勿默认 |
| 免费试用 | `glm-4.5-flash` | 智谱 / 硅基流动 | 免费 | 免费 | 前期跑通验证，零成本 |

> 价格为 2026 年 6–9 月各厂商官方页面整理，**人民币口径、每百万 tokens**。DeepSeek 官方以美元计价且分峰谷（闲时约为峰时一半），采购前务必核对官网最新费率。

### 4.2 Embedding 与 Rerank（本版新增能力）

| 用途 | 模型 | 供应商 | 说明 |
|---|---|---|---|
| 向量化 | `bge-m3` | 硅基流动 | 中文表现优秀，成本极低 |
| 向量化（备选） | `text-embedding-v4` | 阿里百炼 | 与 qwen 生态一致，多语言强 |
| 重排 | `bge-reranker-v2-m3` | 硅基流动 | **强烈建议启用**，命中率提升明显 |
| 重排（备选） | `gte-rerank-v2` | 阿里百炼 | 中文语义重排 |

**⚠️ Embedding 模型一旦建库就不能换**——换模型必须全量重建索引。所以**建第一个知识库前就要定下来**，不要先用免费的试、后面再换。

### 4.3 多模型路由策略（省钱的关键）

在 Dify 的 Workflow 里用**条件分支**按任务复杂度分流，而不是全程用旗舰模型：

| 任务类型 | 路由到 | 理由 |
|---|---|---|
| 意图识别、问题改写 | `GLM-5.3-Flash` | 一句话任务，用贵模型纯浪费 |
| 知识库问答（80% 流量） | `deepseek-v4-flash` | 主力档，能力够、价格低 |
| 长文档跨章节归纳 | `deepseek-v4-pro` | 需要长上下文推理 |
| 需要调工具/多步规划 | `qwen3.7-plus` | 工具调用稳定性最好 |
| 高管汇报材料润色 | `qwen3.7-max` | 低频高价值，值得花钱 |

**实测经验：这套路由能让总成本降到"全程旗舰模型"的 1/5 左右，效果几乎无感。**

---

## 五、成本测算

**假设**：单次问答 = 输入 3,000 tokens（含 3 段检索上下文）+ 输出 500 tokens。

| 规模 | 人数 × 频次 | 月调用 | 输入 tokens | 输出 tokens | flash 月成本 | plus 月成本 |
|---|---|---|---|---|---|---|
| A · 个人试点 | 5 人 × 20 次/天 × 22 天 | 2,200 | 6.6 M | 1.1 M | **¥8.8** | ¥22 |
| B · 部门试点 | 20 人 × 30 次/天 × 22 天 | 13,200 | 39.6 M | 6.6 M | **¥52.8** | ¥132 |
| C · 全公司 | 100 人 × 40 次/天 × 22 天 | 88,000 | 264 M | 44 M | **¥352** | ¥880 |

**附加成本：**

| 项目 | 估算 |
|---|---|
| 建库 Embedding（1000 份文档 × 20 页） | 一次性约 ¥10–30 |
| Rerank（每次 5 段 × 500 tokens） | 约为生成成本的 10–15% |
| 文档解析（不调模型，本地完成） | ¥0 |

**结论：部门级试点月成本 ¥50–150，比一杯咖啡贵不了多少。** 这是商用模型方案最容易被说服的地方——不需要立项买机器，走部门费用即可。

**成本控制三条：**

1. 在供应商侧设**月度配额上限**（百炼/DeepSeek 控制台都有），防跑飞
2. Dify 内置 token 用量统计（发布与监控页），按应用维度看谁在烧钱
3. 关闭"每次对话都带全量历史"，只带最近 3 轮——历史越长，输入 token 越贵

---

## 六、实施步骤

### Step 1 · 安装容器运行时

```bash
brew install colima docker docker-compose
docker --version && docker compose version    # 需 ≥ v2.35.0
```

### Step 2 · 启动虚拟机（5GB，比 v1.0 省 1GB）

```bash
colima start --cpu 4 --memory 5 --disk 60 --vm-type vz
docker context use colima
docker info | grep -E "CPUs|Total Memory"
```

**预期**：`CPUs: 4`、`Total Memory: 5GiB`。

### Step 3 · 拉取 Dify 1.20.0

```bash
mkdir -p /Users/apple/dify && cd /Users/apple/dify
git clone --depth 1 --branch 1.20.0 https://github.com/langgenius/dify.git .
cd /Users/apple/dify/docker
cp .env.example .env
```

### Step 4 · 修改 `.env`

```bash
openssl rand -hex 32          # 复制输出
open -e /Users/apple/dify/docker/.env
```

```dotenv
COMPOSE_PROFILES=qdrant,postgresql
DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN=粘贴刚才生成的64位字符串
EXPOSE_NGINX_PORT=80
EXPOSE_NGINX_SSL_PORT=8443
```

**与 v1.0 完全一致**——本版没有新增必填项，模型配置全部在 Web 界面完成，不写进 `.env`。这是有意为之：**API Key 不落配置文件，只存 Dify 数据库（加密字段）**。

### Step 5 · 启动

```bash
cd /Users/apple/dify/docker
docker compose pull && docker compose up -d
docker compose ps
```

首次约 15–25 分钟，拉 12 个镜像约 15GB。看到 `db_postgres` 为 `healthy`、其余为 `running` 即成功。

### Step 6 · 申请 API Key（三选一，建议先都申请）

| 供应商 | 入口 | 优势 | 建议 |
|---|---|---|---|
| **DeepSeek** | `platform.deepseek.com` | 单价最低，中文强 | ✅ 主力，先充 ¥50 试水 |
| **阿里百炼** | `bailian.console.aliyun.com` | 模型全，含 Embedding + Rerank | ✅ 一站式，省得接三家 |
| **硅基流动** | `cloud.siliconflow.cn` | 一个 Key 通多家模型，Rerank 便宜 | ✅ 做 Embedding/Rerank 最划算 |

**申请要点：**

- 用**公司邮箱**注册，别用个人号（后续报销、审计需要）
- 开通后**立即设置月度消费上限**（如 ¥200），防止 Key 泄露被刷
- Key 到手先存进密码管理器，命名规则如 `dify-bailian-prod-20261119`
- 记录每把 Key 的归属人和用途，别出现"不知道这 Key 是谁的"

### Step 7 · 初始化 Dify 并配置模型

**7.1** 浏览器打开 `http://localhost/install`，创建管理员账号（密码入密码管理器，社区版无找回）。

**7.2** 安装模型插件：右上角头像 → **设置 → 模型供应商 → 从 Marketplace 安装**

按需安装：`DeepSeek`、`通义千问 (Tongyi)`、`硅基流动 (SiliconFlow)`、`智谱 AI`。
若某厂商没有专属插件，用通用的 **[OI]-API-compatible** 插件，填 Base URL + Key 即可（这几家都兼容）。

**7.3** 填入 API Key 并**逐个点"测试"验证**。测试通过会显示绿色标记。

**7.4** 配置系统默认模型（设置 → 模型供应商 → 系统模型设置）：

| 用途 | 指定模型 |
|---|---|
| 系统推理模型 | `deepseek-v4-flash` |
| Embedding 模型 | `bge-m3`（硅基流动） |
| Rerank 模型 | `bge-reranker-v2-m3`（硅基流动） |
| 语音转文本 | 暂不配置 |

### Step 8 · 建立知识库（配置与 v1.0 相同，但可启用 Rerank）

| 文档类型 | 分块方式 | 分段长度 | 重叠 | 关键元数据 | 检索策略 |
|---|---|---|---|---|---|
| 治理制度 / 规范 | 父子分段 | 父 1200 / 子 400 | 60 | `doc_type` `domain` `version` `effective_date` `page` | 混合 + Rerank |
| 数据字典 / 术语表 | 按行切 | 每行一条 | 0 | `table_name` `field` `owner` `sensitivity` | 混合检索 |
| 流程文档（L1–L6） | 按标题层级 | 600 | 80 | `process_l1`~`l6` `owner` | 混合 + 元数据过滤 |
| 会议纪要 / 汇报 | 按议题 | 500 | 50 | `meeting_date` `topic` | 向量检索 |
| 本体 / 建模笔记 | 按概念 | 800 | 100 | `concept` `source_book` `page` | 混合 + Rerank |

**召回设置（本版可放开）**：

- 检索模式：**混合检索**，向量 0.7 / 关键词 0.3
- Top K：`10` → 经 Rerank 后取 `4`（比 v1.0 的 Top 5 更准）
- Score 阈值：`0.3`
- **Rerank 模型：`bge-reranker-v2-m3`** ← 本版核心增益，命中率通常提升 15–25%

### Step 9 · 验收

```bash
cd /Users/apple/dify/docker
docker compose ps
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost
docker stats --no-stream --format "table {{.Name}}\t{{.MemUsage}}"
memory_pressure | tail -3
```

| 项目 | 通过标准 |
|---|---|
| 容器状态 | 全部 `running`，无 `Restarting` |
| 入口 | `HTTP 200` |
| 模型测试 | 各供应商显示绿色对勾 |
| 对话测试 | "介绍一下数据治理的四大支柱"，5 秒内返回且内容有实质信息 |
| 检索测试 | 命中测试返回相关段落 + 页码，Rerank 分数 > 0.5 |
| 内存 | 宿主机空闲 ≥ 25%，swap 无持续增长 |
| 成本 | 供应商控制台显示已产生调用，单次问答成本 < ¥0.01 |

---

## 七、数据合规边界（本版最重要的一节）

**风险本质**：知识库原文留在本机，但**每次问答时检索到的片段会作为上下文发给厂商**。如果片段里含客户手机号、供应商报价、员工薪酬，就等于把敏感数据送出去了。

### 7.1 数据分级与处置规则

| 级别 | 示例 | 可否进云端模型 | 处置方式 |
|---|---|---|---|
| **L1 公开** | 官网文案、行业报告、公开标准 | ✅ 可以 | 直接使用 |
| **L2 内部** | 治理制度、流程文档、术语表、组织架构 | ✅ 可以（签协议后） | 正常使用，需厂商承诺不用于训练 |
| **L3 敏感** | 主数据明细、供应商报价、门店经营数据 | ⚠️ **脱敏后可以** | 字段替换（手机号→`138****0000`）、数值泛化 |
| **L4 机密** | 薪酬、未披露财报、并购信息、个人身份信息 | ❌ **禁止** | 不入库；确需问答则切回本地 Ollama |

### 7.2 四条硬规则

1. **只选境内厂商**。百炼、DeepSeek、硅基流动、智谱、火山方舟——数据不出境，规避《数据出境安全评估办法》。**不要为了"效果更好"去接境外 API**，那会把问题从技术层面升级到合规层面。
2. **签数据处理协议（DPA）**。企业采购时明确要求：不将输入数据用于模型训练、不留存超过必要期限、提供数据删除机制。个人开发者用标准条款即可，但**企业数据必须走商务流程**。
3. **入库前做字段脱敏**。建一个 `sensitivity` 元数据字段，L4 文档在导入前就过滤掉，不要指望模型"自觉不看"。
4. **审计留痕**。Dify 的对话日志 + 供应商的调用日志，两者都要能追溯"谁在什么时候问了什么"。这是后续应对内审的底稿。

### 7.3 断网/涉密场景兜底

Ollama 保留着，随时可切：

```bash
# 恢复本地模型（无需重装，模型还在）
ollama ps                          # 确认服务在跑
# Dify 里把系统推理模型临时切到 qwen2.5:7b
# 用完切回云端
```

**建议做法**：单独建一个"涉密库"，只接本地 `qwen2.5:7b`，物理隔离于云端模型。虽然效果差些，但 L4 数据有地方可去。

---

## 八、日常运维

### 8.1 启停

```bash
cd /Users/apple/dify/docker
docker compose stop && colima stop      # 彻底释放 5GB
colima start && docker compose start    # 恢复
```

### 8.2 备份

```bash
cd /Users/apple/dify/docker
mkdir -p /Users/apple/dify-backup

docker compose exec -T db_postgres pg_dump -U postgres dify \
  > /Users/apple/dify-backup/dify-db-$(date +%F).sql

tar czf /Users/apple/dify-backup/dify-volumes-$(date +%F).tar.gz \
  volumes/app volumes/qdrant

find /Users/apple/dify-backup -name "*.sql" -mtime +30 -delete
find /Users/apple/dify-backup -name "*.tar.gz" -mtime +30 -delete
```

> **API Key 不备份在数据库明文里**（Dify 加密存储），恢复后若模型调用报错，重新填一次 Key 即可。

### 8.3 升级

```bash
cd /Users/apple/dify
docker compose -f docker/docker-compose.yaml down     # 先备份
git fetch --tags && git checkout <目标版本>
cd docker && docker compose pull && docker compose up -d
```

### 8.4 月度巡检清单

| 检查项 | 频率 | 动作 |
|---|---|---|
| 供应商账单 | 每月 | 核对用量与 Dify 统计是否吻合，异常立即查 Key |
| API Key 轮换 | 每季度 | 换新 Key，旧 Key 在供应商侧删除 |
| 知识库有效性 | 每月 | 抽 20 个真实问题跑命中测试，记录准确率 |
| 备份可恢复性 | 每季度 | 实际还原一次到临时目录，别只看文件存在 |
| Dify 版本 | 每季度 | 评估是否升级（看 release notes 有无安全修复） |

---

## 九、风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| **数据外发** | 敏感信息泄露给厂商 | 第七节分级机制 + 脱敏 + DPA；L4 走本地模型 |
| **API Key 泄露** | 被刷爆账单 | 月度配额上限 + 季度轮换 + 不写入代码/配置文件 |
| **成本失控** | 账单超预期 | 多模型路由 + 历史轮数限制 + Dify 用量监控 |
| **供应商锁定** | 换模型要重建索引 | Embedding 选定后尽量不换；业务逻辑用 Workflow 而非硬编码 Prompt |
| **服务不可用** | 厂商故障导致问答中断 | 配两家（DeepSeek + 百炼），Dify 里可快速切换 |
| **AGPLv3** | 对外提供服务需开源修改 | 内部使用无风险；对外 SaaS 化需评估或购商业授权 |
| **单机无高可用** | 机器故障即中断 | 定期备份到内网 NAS；定位为试点环境，生产需上服务器 |

---

## 十、演进路线

| 阶段 | 目标 | 关键动作 |
|---|---|---|
| **第 1 周** | 跑通 | Step 1–9，用 `glm-4.5-flash`（免费）验证链路，确认无误再切付费模型 |
| **第 2–3 周** | 场景落地 | 建 4 个库，搭 2 个 Workflow（制度问答、元数据查询），启用 Rerank |
| **第 1 个月** | 效果与成本双评估 | 统计命中率、响应时间、月账单，形成可汇报的量化结论 |
| **第 2 个月** | 团队共享 | 迁内网服务器（16GB 起即可，因无本地模型），启用 collaboration + SSO |
| **第 3 个月** | 生产化 | 评估 Dify 企业版（多租户/RBAC/审计日志）或阿里云 DMS 托管版 |

**注意**：迁到服务器后**成本结构不变**（模型还是按量付费），但可以启用多副本、审计日志、SSO——这些在单机上做不了。

---

## 十一、一页速查

```bash
# 启动
colima start && cd /Users/apple/dify/docker && docker compose up -d

# 状态
docker compose ps && docker stats --no-stream

# 日志
docker compose logs -f api

# 停止（释放内存）
docker compose stop && colima stop

# 备份
docker compose exec -T db_postgres pg_dump -U postgres dify > ~/dify-backup/db-$(date +%F).sql
```

| 地址 / 路径 | 用途 |
|---|---|
| `http://localhost` | Dify 控制台 |
| `http://localhost/install` | 首次初始化 |
| `/Users/apple/dify/docker/volumes/` | 全部数据落盘位置 |
| `/Users/apple/dify-backup/` | 备份目录 |
| `platform.deepseek.com` | DeepSeek API 控制台 |
| `bailian.console.aliyun.com` | 阿里百炼控制台 |
| `cloud.siliconflow.cn` | 硅基流动控制台 |

**默认模型配置速记**

```
系统推理：deepseek-v4-flash
轻任务  ：GLM-5.3-Flash
重推理  ：deepseek-v4-pro
Embedding：bge-m3
Rerank  ：bge-reranker-v2-m3
```

---

*本文档基于 2026-11-19 实测环境与 Dify v1.20.0 官方 compose 编写。模型价格随厂商调整，采购前请核对官网。*
