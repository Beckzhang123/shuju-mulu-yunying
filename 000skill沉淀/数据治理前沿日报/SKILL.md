---
name: data-governance-daily
description: 数据治理行业前沿日报推送。每天 08:00 由定时任务自动触发，搜索最近 24-48 小时数据治理/数据目录/AI 赋能的最新方向，生成轻量简报并通过钉钉推送给用户本人（未绑定钉钉身份时降级发群），归档到工作空间。触发词：数据治理日报、行业日报、发送数据治理最新方向、生成行业月报（月度深度版）。
---

# 数据治理行业前沿日报 Skill（v2，由月报升级为日报）

## 定位

每日早晨通过钉钉向用户推送数据治理最新方向简报；月末可汇总生成深度月报。升级自《数据治理行业前沿月报 Skill》。

## 触发方式

* **自动触发**：每天 08:00，由 Knodo 定时任务触发（推送到钉钉）
* **手动触发**：对 Claude 说"发送数据治理日报"、"看看今天数据治理有什么新方向"
* **月度深度**：说"生成行业月报"时，汇总当月日报产出完整月报（见文末）

## 日报格式规范（对齐《行业报告月报_20261012》样式，全文 800-1500 字）

### 版式模板（严格沿用月报样式）

```
# 数据治理行业前沿日报（YYYY年M月D日）

**报告期**：最近 24–48 小时（放宽时如实注明范围）　|　**编制**：数据中台部·数据治理组　|　**日期**：YYYY年M月D日

> 本期核心信号：**一句话概括当日最重要的方向信号**。

---

## 一、行业前沿动态

### 1.1 国际厂商动态
- **主体：标题**（日期）：1-2 句说明。（来源：[名称](链接)）
**对百丽的启示**：……

### 1.2 国内厂商与政策
……
**对百丽的启示**：……

### 1.3 标准 / 规范 / 会议
……（当日哪类有货写哪类，不必硬凑）
**对百丽的启示**：……

## 二、AI 与数据治理双向动态
（AI 赋能治理 / 治理赋能 AI，1-3 条）
**对百丽的启示**：……

## 三、今日一评（百丽数据目录指导建议）
- **建议主题**：……（语气委婉，1-2 条）

---

*本日报由数据中台部·数据治理组基于公开行业信息编制，来源已在各条目中标注；信息窗口以最近 24–48 小时为主，不足时如实注明范围，不作编造；涉及厂商产品能力以官方发布信息为准。*
```

### 内容维度（速览条目覆盖，当日哪类有干货就多写哪类）

* **国际厂商动态**：Atlan / Alation / Collibra / Informatica / dbt / Snowflake 等的发布、融资、功能更新
* **国内厂商与政策**：数语科技 Datablau / 瓴羊 Dataphin / 百分点 / 国家数据局政策 / 数据产权登记 / 资产入表
* **标准 / 规范 / 会议**：DAMA / DCMM 评估 / 信通院白皮书 / 行业大会
* **AI 赋能数据治理**：LLM 元数据管理、AI 数据质量、Data Agent、Text-to-SQL、语义层/知识图谱
* **数据治理赋能 AI**：高质量数据支撑大模型、数据目录助力 AI 数据发现、血缘与可解释性、治理合规保障 AI

**搜索关键词参考**：

* `data governance news`、`data catalog AI 2026`、`Collibra OR Alation OR Atlan announcement`
* `AI data governance automation`、`Data Agent metadata`、`data quality AI`
* `数据治理 最新`、`数据资产管理 政策`、`DCMM 信通院 数据`

## 生成规则

1. **时效性**：优先最近 24 小时内的消息；信息不足时放宽到 48-72 小时并在简报中注明
2. **无动态兜底**：若当日确无重大动态，明确写"今日无重大动态"，另列 1-2 条近一周值得回顾的方向，**严禁编造新闻**
3. **实质内容**：每条要有厂商名、产品名、具体功能，不写空泛描述
4. **来源标注**：每条速览必须附可点击的来源链接

## 推送流程

### Step 1：生成并归档双格式

```bash
# 1. 按月报样式版式生成 Markdown，写入按月归档目录（不存在则创建）
#    /workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.md
# 2. 转 Word（与月报样例同为 pandoc 产物，样式一致）
pandoc /workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.md \
  -o /workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.docx
```

### Step 2：钉钉推送（主渠道，单聊优先、群聊降级）

**2a. 解析当前用户钉钉身份**（search 值必须 URI 编码）：

```bash
curl -s -H "Authorization: Bearer $JAVIS_AUTH_TOKEN" \
  "$JAVIS_FRONTEND_BASE_URL/api/v1/organizations/current/members?search=$(python3 -c 'import os,urllib.parse; print(urllib.parse.quote(os.environ["JAVIS_LOGIN_USERNAME"]))')"
```

取返回 `data.list[0].user.ssoSummary.dingTalk.userId`（不要输出完整值，仅用于发送参数）。

**2b. 已绑定 → 单聊发给本人（双格式：完整版 MD 消息 + Word 文件）**：

```bash
python3 /plugins/dingtalk-robot/skills/dingtalk-robot/scripts/dingtalk_send_text.py \
  --content "$(cat /workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.md)" \
  --title "[数据治理日报] YYYY-MM-DD 最新方向" \
  --markdown --dingtalk-user-id "<2a解析到的userId>"

python3 /plugins/dingtalk-robot/skills/dingtalk-robot/scripts/dingtalk_send_file.py \
  --send-file "/workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.docx" \
  --dingtalk-user-id "<2a解析到的userId>"
```

**2c. 未绑定（userId 为空）→ 降级发群（双格式：完整版 MD 消息 + Word 文件，不以摘要卡片代替）**：

```bash
# 完整版 MD 作为消息正文
python3 /plugins/dingtalk-robot/skills/dingtalk-robot/scripts/dingtalk_send.py \
  --config /workspace/.dingtalk.json \
  --file /workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.md \
  --title "[行业报告] 数据治理·前沿日报（YYYY-MM-DD）" \
  --robot "数据目录行业报告助手"

# Word 版作为文件附件
python3 /plugins/dingtalk-robot/skills/dingtalk-robot/scripts/dingtalk_send_file.py \
  --send-file "/workspace/99.行业调研报告/YYYYMM/行业日报_YYYYMMDD.docx" \
  --conversation-name "数据目录机器人测试群"
```

> 若因消息超长发送失败（钉钉单条 Markdown 有长度限制）：先用 pandoc 把完整版转 docx，改用 `dingtalk_send_file.py --conversation-name "<群名>"` 发文件，再补发一条 3-5 要点的短摘要卡说明"完整版见附件"。

> 注意：群机器人凭证存于 `/workspace/.dingtalk.json`（加签模式，secret 已配置；发送命令务必带 `--config` 显式路径）。标题保留关键词"行业报告"作为命名规范，以防未来机器人更换为关键词安全模式；单聊走 OpenAPI 通道，无此限制。
> 用户完成钉钉企业身份绑定（钉钉扫码登录 Knodo 或组织管理员同步成员）且组织配置 IM Bot 后，次日推送自动切换为单聊。

## 百丽背景知识（撰写"对百丽的启示"时参考）

### 组织架构（百丽时尚 > 科技中心）

| 平台 | 部门 | 与数据目录的关系 |
| ---- | ---- | ---- |
| 技术平台 | 数据中台部（数据治理组、数据仓库组） | **核心**：目录运营主体 |
| 技术平台 | 技术中台部（AI 模型组） | AI 技术支撑 |
| 服务平台 | 数据应用部（BI/大麦/采集分析） | 目录消费方 |
| 业务平台 | 零售/电商/商品/供应链/业务中台 | 数据源/业务认责方 |
| 管理平台 | 办公系统部、财务系统部 | 数据源/业务认责方 |
| 协同创新 | 创新规划部 | 创新探索 |

### 治理现状要点

* 联邦式治理（DAMA + 信通院 4 层模型）：决策层 → 管理层 → 执行层（数据治理组）→ 操作层（业务部门）
* 已建立 L1-L3 高阶业务数据目录 + 指标数据目录（7385+ 条指标），L1 共 9 个数据域
* 平台：DataFacts 数据目录平台；方法论：华为数据资产目录 + 百丽业务数据目录融合
* 常见优化点：L4 逻辑实体合并（避免与物理表 1:1 映射碎片化）、L3 颗粒度（每 L3 至少 2 个 L4）、物理表挂载标准化、指标与业务目录联动、元数据 AI 智能补齐
* 详细知识库见工作空间：`000百丽知识库`、`001AI与DATA`、`002AI数据治理体系`、`003AI时代元数据管理` 等目录

## 月度深度报告（保留能力）

月末或手动触发"生成行业月报"时：读取当月 `/workspace/99.行业调研报告/YYYYMM/` 下所有日报 + 补充搜索，产出 3000-5000 字完整月报（四段结构：行业前沿动态 / AI 赋能数据治理 / 数据治理赋能 AI / 百丽数据目录指导建议），钉钉 ActionCard + Word 附件推送，归档 `行业报告月报_YYYYMMDD.md/.docx`。

## 注意事项

1. 日报贵在**快与新**，月报贵在**全与深**，不要把日报写成月报
2. 每条速览控制在 2-3 行内，方便手机端钉钉阅读
3. 建议部分语气委婉，以建议为主、不强管控
4. 归档目录按月创建（YYYYMM），便于月末汇总
