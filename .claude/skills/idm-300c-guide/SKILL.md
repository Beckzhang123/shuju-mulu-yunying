---
name: idm-300c-guide
description: |
  《智能化数据管理知识体系指南》（DAMA大中华区编著，电子工业2026）方法论路由入口。当用户想系统学习或查阅"AI/智能化数据管理"任何功能域时使用：14大域（体系总览/建章立制/数据标准/数据架构/数据建模/元数据/数据质量/主数据参考数据/非结构化/数据安全/数仓BI/数据资产/数据科学AI项目/成熟度评估）的智能化活动-方法-工具-度量-实施路径。本书另有7个独立晋级Skill处理高频独立意图（建章立制/数据标准/元数据/数据质量/主数据/数据安全/成熟度评估）；本入口覆盖其余19张能力卡并承担"从总览到某域落地"的全流程导览。不讨论非AI的传统数据管理（用DMBOK原书），不做具体平台产品操作。
metadata:
  cangjie.generated-by: cangjie-tools v2.5.0
  cangjie.variant: router
  cangjie.bundle-id: bundle.idm-300c
  cangjie.capability-count: 26
  cangjie.entrypoint-count: 8
---
# 智能化数据管理知识体系指南 — 来源路由入口（compact pack）

## 触发与不触发

**适用**：与本书能力域相关的咨询与任务（见下方路由表的意图列）。
**不适用**：
- 非AI的传统数据管理（DMBOK原书范畴）
- 具体平台产品操作步骤
- 与数据管理无关的通用AI话题

## 核心原则（常驻速览，概览类问题读到这里即可回答）

1. AI是参与者/协作者而非辅助工具：人机协同新范式
2. 五原则：目标导向/赋能增效/流程内嵌/协同作战/质量筑基
3. 每域按统一模板智能化：概念→驱动→原则→输入→活动→输出→方法→工具→度量→实施
4. 度量先行：效率/质量/成本/价值四类指标体系
5. 智能化是演进：试点→复制→优化，四阶段/三阶段递进

## 能力路由（先读本表，按意图加载 1 张能力卡）

| 用户意图 | 先读 | 补读/备注 |
|---|---|---|
| 建立数据管理智能化总体认知与顶层叙事；评审智能化方案是治理模式重构还是外挂工具；用四大问题诊断组织现状痛点；设计治理职责的人机让渡分工 | references/capabilities/intel-paradigm.md | references/capabilities/five-principles.md、references/capabilities/pdoc-activity.md |
| 判断某场景该不该上AI（三筛选条件）；设计人机分工与责任归属；检验方案是流程内嵌还是孤岛外挂；组建AI专家×数据管理专家×业务专家团队；检查AI训练数据质量与样本代表性 | references/capabilities/five-principles.md | references/capabilities/intel-paradigm.md、references/capabilities/pdoc-activity.md |
| 编排智能化项目从规划到优化的全流程；做活动优先级排序与场景识别筛选；评价智能化应用效果并排查效果波动；建立智能化活动规范与智能体模型台账 | references/capabilities/pdoc-activity.md | references/capabilities/sipoc-context.md、references/capabilities/metrics-build.md |
| 解析本书/DMBOK任一章的语境关系图骨架；为某数据管理域写智能化方案的标准结构；评审域方案的要素完整性与跨域输入输出链；用六边形1目标+6要素做立项/审计检查表 | references/capabilities/sipoc-context.md | references/capabilities/pdoc-activity.md、references/capabilities/metrics-build.md |
| 为智能化项目设计KPI与验收标准；计算效率提升率/周期压缩/人员依赖减少；把人力与培养成本节约折算为ROI；为某域方案写度量指标章节；评审指标体系的口径/基线/前提/阈值 | references/capabilities/metrics-build.md | references/capabilities/sipoc-context.md、references/capabilities/impl-path.md |
| 制定组织级智能化实施路线图与阶段划分；选择试点域/场景并设计试点验收门；规划试点成功后的标准复制与推广机制；定位组织当前演进阶段与人机配比深度 | references/capabilities/impl-path.md | references/capabilities/metrics-build.md、references/capabilities/pdoc-activity.md |
| 起草或重构数据管理制度/管理办法/流程文件；规划制度流程体系（盘点、差距分析、四视角交叉审视、路线图）；设计制度评审机制与智能体评审打分；建立制度运营机制（会议/报告/激励/增删改查触发）与效率度量；为治理域设计智能体提示词体系（人设/系统/用户三层） | references/capabilities/governance-rules.md | 已晋级为独立 Skill `governance-rules`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 从零建设数据标准体系（现状评估/框架设计/路线图）；制定与评审数据标准条目（三属性+双轨评审+外部标准内化）；存量数据字典补全与标准符合性检核；构建标准知识库与知识图谱、训练智能推荐服务；建立落标率监控、告警阈值与增量 CI/CD 阻断门禁；辨析数据标准与数据质量/元数据的职责边界 | references/capabilities/data-standard.md | 已晋级为独立 Skill `data-standard`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 数据架构选型与演进决策（湖仓一体/Data Mesh/向量数据库等）；架构病症诊断（孤岛/迟缓/质量黑盒/成本膨胀/智能无处生根）；制定数据架构路线图（智能需求采集/现状盘点/差距与成熟度评估/MVP/投资估算）；敏感数据智能分类分级与 DSMM 安全策略落地；数据架构智能运维与上下文感知优化建议闭环 | references/capabilities/data-architecture.md | references/capabilities/data-modeling.md、references/capabilities/data-standard.md |
| 存量数据字典与已发布标准的全量冲突扫描定位；设计冲突修复分层策略（哪些自动修、哪些人确认、哪些例外）；修复效果度量（检测准确率/修复准确率/漏检率口径区分）；修复后的业务+技术双验证与生产迁移方案 | references/capabilities/data-standard-conflict-repair.md | references/capabilities/data-standard.md |
| 把业务需求转化为数据模型；存量数据库逆向还原模型；模型评审与发布门禁；多源模型融合与实体对齐；建模环节自动化落标 | references/capabilities/data-modeling.md | references/capabilities/metadata.md、references/capabilities/data-architecture.md |
| 规划元数据管理智能化体系；数据目录智能化升级；元数据质量监控与自愈；合规规则自动校验(PaC)；元数据指标体系与验收 | references/capabilities/metadata.md | 已晋级为独立 Skill `metadata`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 构建字段级血缘图谱；元数据智能打标与分类分级；变更前影响分析门禁；数据目录混合检索找数 | references/capabilities/metadata-lineage.md | references/capabilities/metadata.md、references/capabilities/data-quality.md |
| 设计数据质量管理体系；海量数据质量检核提效；质量问题根因排查；质量修复工单分级调度；数据质量与AI模型性能联动；高质量数据集建设 | references/capabilities/data-quality.md | 已晋级为独立 Skill `data-quality`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 从业务文档自动生成质量检核规则；质量规则分级部署与阻断策略；构建质量评价指标体系与得分模型；质量问题溯源与业务化报告；大模型幻觉数据侧归因 | references/capabilities/data-quality-rules.md | references/capabilities/data-quality.md |
| 多系统客户/供应商/物料数据去重与黄金记录整合；主数据智能化方案设计与阶段规划；参考数据编码治理与国标对齐；主数据 AI 治理的验收指标制定（直通率/F1/介入率/ROI）；AI 自动合并/编码推荐的护栏与回滚设计 | references/capabilities/master-data.md | 已晋级为独立 Skill `master-data`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 文档/图片/音视频等非结构化数据治理规划；高质量训练数据集构建与标注质量管控；语义检索/知识图谱/知识库问答技术路线设计；数据增强与合成数据的选型及质量评估；非结构化项目 KPI 制定（自动化率/干预率/成本节约率） | references/capabilities/unstructured-data.md | references/capabilities/data-asset.md、references/capabilities/data-science-ai.md |
| 数据安全体系从零搭建或重构（五环节全流程）；数据分类分级与核心/重要/一般数据判级；定量风险评估（SLE/ALE）与应对策略选择；安全运营分级响应 SLA 与误报治理设计；法规要求转可执行检查规则（合规即代码）与 DSMM 评估；云/AI 训练数据/供应链/可信数据空间场景安全设计 | references/capabilities/data-security.md | 已晋级为独立 Skill `data-security`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 权限治理与僵尸账号清理；职责分离（SoD）合规设计与毒性组合检测；新系统角色-权限模型设计（日志反推最小权限）；人员变动后的权限矩阵重算；最小权限落地的可计算审计证据 | references/capabilities/security-crud-matrix.md | references/capabilities/data-security.md、references/capabilities/privacy-computing.md |
| 跨机构/跨部门数据协作的技术方案（联合风控/联合统计）；数据要素流通"可用不可见"路径选型；含 PII 数据训练的防记忆泄露设计（DP-SGD）；隐私计算与合成数据两条路线的取舍；隐私计算平台的合规治理（DPIA/计算合约/审计） | references/capabilities/privacy-computing.md | references/capabilities/data-security.md、references/capabilities/security-crud-matrix.md |
| 数仓智能化规划；模糊需求转标准指标；数仓质量风险闭环管控；ETL 智能开发；BI 产品选型与分层运营 | references/capabilities/dw-bi.md | references/capabilities/data-asset.md、references/capabilities/data-science-ai.md |
| 数据资产盘点建目录；数据确权与责任分工；数据资产化管理方案设计；差异化治理策略；资产管理组织与制度设计 | references/capabilities/data-asset.md | references/capabilities/data-asset-value.md、references/capabilities/dw-bi.md |
| 数据科学项目全流程管理；模型选型与评估；模型漂移监控与再训练；灰度发布设计；训练数据集质量评估；AI 工具组织推广 | references/capabilities/data-science-ai.md | references/capabilities/maturity-assessment.md、references/capabilities/dw-bi.md |
| 设计成熟度评估框架；评估自动化与常态化监控；评分规则化与判级；评估效能度量汇报；行业专项评估适配 | references/capabilities/maturity-assessment.md | 已晋级为独立 Skill `maturity-assessment`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| AI 考核评分系统上线前伦理检查；算法公平性审计；黑箱评分可解释性改造；防刷分反作弊设计；人机回圈与申诉机制设计 | references/capabilities/ai-ethics-robustness.md | references/capabilities/maturity-assessment.md、references/capabilities/data-security.md |
| 数据资产估值；估值方法选型；数据治理 ROI 论证；资产优先级与预算分配；数据资产绩效考核 | references/capabilities/data-asset-value.md | references/capabilities/data-asset.md |

**非能力类查询**：
- 书名/作者/章节/整书概览 → references/overview.md
- 术语解释 → references/glossary.md
- 决策规则速查（不需要原文依据时） → references/cheatsheet.md
- 完整意图与关键词索引（本表未覆盖的意图先查这里） → references/capability-index.md

## 加载规则

- 每次任务先读本文件，再按路由表加载 **1** 张能力卡；任务明确跨域时最多加载 2 张。
- 概览/书名类问题不加载能力卡，用「核心原则」与 overview.md 回答。
- 路由表与 capability-index.md 都无法命中的意图，明确告知超出本书范围，不要硬套。

## 边界与判停

- 任务在传统数据管理（非智能化）范畴时改用DMBOK
- 需要具体某域深入执行时直接调对应晋级Skill
- 平台特定操作以官方文档为准
