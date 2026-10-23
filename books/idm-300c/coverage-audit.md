# coverage-audit.md — IDM 原书关键任务 → 候选 → 判定 → 去向

> 基准: BOOK_OVERVIEW 任务清单 I-T0~I-T14 + I-TX 跨域通用（exhaustive 模式，14 域全覆盖）
> 分母: 全量扫描候选 792 条（framework 230 + principle 410 + case 55 + counter 62 + glossary 35）

| task_id | 任务 | 原文位置 | 候选 | 判定 | 最终去向 |
|---------|------|---------|------|------|---------|
| I-T0 | 智能化数据管理整体认知与框架 | 第1章 | f01-f15, p01-p033, g01-g08 | verified | intel-paradigm + five-principles + pdoc-activity + sipoc-context + metrics-build + impl-path（6簇跨域通用，路由） |
| I-T2 | 建章立制智能化 | 第2章 | f16-f32, p034-p075 | verified ★核心 | governance-rules（晋级） |
| I-T3 | 数据标准智能化 | 第3章 | f33-f50, p076-p113 | verified ★核心 | data-standard（晋级）+ data-standard-conflict-repair（路由特色） |
| I-T4 | 数据架构智能化 | 第4章 | f51-f62, p114-p136 | verified | data-architecture（路由） |
| I-T5 | 数据建模智能化 | 第5章 | f63-f75, p137-p161 | verified | data-modeling（路由） |
| I-T6 | 元数据智能化 | 第6章 | f76-f92, p162-p192 | verified ★核心 | metadata（晋级）+ metadata-lineage（路由特色） |
| I-T7 | 数据质量智能化 | 第7章 | f93-f107, p193-p222 | verified ★核心 | data-quality（晋级）+ data-quality-rules（路由特色） |
| I-T8 | 主数据参考数据智能化 | 第8章 | f108+, p50-p95 | verified ★核心 | master-data（晋级） |
| I-T9 | 非结构化数据智能化 | 第9章 | p96-p132 | verified | unstructured-data（路由） |
| I-T10 | 数据安全智能化 | 第10章 | p133-p158 | verified ★核心 | data-security（晋级）+ security-crud-matrix + privacy-computing（路由特色） |
| I-T11 | 数仓BI智能化 | 第11章 | p159-p178 | verified | dw-bi（路由，含滇池绿道应急案例） |
| I-T12 | 数据资产管理智能化 | 第12章 | p179-p195 | verified | data-asset + data-asset-value（路由） |
| I-T13 | 数据科学AI项目智能化 | 第13章 | p196-p212 | verified | data-science-ai（路由，含快递/女装电商案例） |
| I-T14 | 成熟度评估智能化 | 第14章 | p213-p237 | verified ★核心 | maturity-assessment（晋级）+ ai-ethics-robustness（路由特色） |
| I-TX | 跨域通用（实施路径/度量/RACI/知识工程/智能体引入） | 各章实施指南 | 47+条跨章标注 | verified | metrics-build + impl-path + pdoc-activity + sipoc-context（路由通用层） |

## 覆盖结论

- I-T0~I-T14 全部 verified 且去向明确；I-TX 跨域通用层独立成簇
- 26 能力簇 = 7 晋级 + 19 路由（经 idm-300c-guide 入口可达）
- exhaustive 模式 14 域全覆盖，无遗漏域

## 缺口与待核查（不虚报）

| 缺口 | 说明 | 处理 |
|------|------|------|
| framework-ch8-14.md 第14章条目缺失 | 文件在 f172（第13章中部）截尾，第14章框架类候选（评估平台架构/DMKG构建步骤等）整体缺失 | maturity-assessment 卡已用 principles p213-p237 + cases + counter 补齐；framework 缺口不影响能力卡完整性 |
| 章末案例承诺与实际不符 | 前言承诺每章有实战案例，实际仅第6/11/13章专设章末案例 | cases.md 已如实登记55条（散布正文），DIGEST 已标注此缺口 |
| P-D-O/P-D-C-O/P-C-D-O 三口径冲突 | 第1章 P-D-O-C vs 第4章 P-C-D-O vs 第8章 P-D-C-O（Plan-Do-Check-Operate） | pdoc-activity 卡 B 段标注歧义，以第1章为准；需对 p134 图像最终核验 |
| 集体创作口径不一致 | 第6章目标节疑从第10章复制(p190)、第12章图12-1标题未净化(p397) | 相关卡 B 段如实标注引用警示 |
| 案例成效未独立核实 | c27/c43 无署名聚合成效宣称；c45 数字两读(250% vs 25%-30%) | 卡内降权为"原书自述/示例值"，DIGEST 标注 |
| OCR 数值存疑 | 覆盖率93%/95%/98%三读、SMART值、153%疑15%等 | 卡内标注待核，不擅改 |
| 公式参数留白 | 血缘抽样方法/质量得分权重/参考数据健康度权重原书未给 | 标注"需组织约定，不冒充原书标准" |
