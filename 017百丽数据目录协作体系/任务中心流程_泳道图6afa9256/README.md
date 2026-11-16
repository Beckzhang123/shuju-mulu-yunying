# 任务中心流程 · 泳道图6afa9256 映射交付

**日期**：2026-11-16 ｜ **来源**：ProcessOn `数据目录协作体系泳道图`（chartId 6afa9256e4590e491e323010，画布名仍为「画布1」）
**目标**：数据工作台（data-gov-platform v3.0.1）任务中心，走 ⇧YAML 官方导入通道，零代码改动（PRD COND-01 合规）。

## 导入三步

1. 从工作空间下载 `数据目录协作体系·批次挂载全流程（泳道图6afa9256）-v1-draft.dgp.yaml` 到本机
2. 打开 数据工作台 → 任务中心 → 共创侧栏（右侧）→ 固化区 → 点 **⇧YAML** 选择该文件
3. 流程以草稿落画布（↩ 撤销可整批回退）→ 沙盘/八门复核 → 发布

## 泳道图 → 流程站点映射（19 站 = 13 注册表工序 + 6 自建CX）

| # | 泳道图步骤 | 站点 | 类型 | 主责席 | 关键绑定 |
|---|---|---|---|---|---|
| 01 | 检测元数据新增→钉钉提醒→意图复述 | CX-1 | 自建 | Mika+catalog-lead | mention-instant-reply；T05 |
| 02 | S0 域级表剖析 | S0 | 注册表 | table-profiler | domain-pack；T09 |
| 03 | S1 元数据补全 | S1 | 注册表 | meta-completer | K05词根+K06成品；AS-01 |
| 04 | S2 表画像 | S2 | 注册表 | table-profiler | K03画像基准 |
| 05 | S3 归属L4判定 | S3 | 注册表 | object-matcher | 语义匹配+对象判定 |
| 06 | S4 业务对象归属L3判定 | S4 | 注册表 | object-matcher | T1-T6五通道 |
| 07 | S5 概念模型 | S5 | 注册表 | logic-modeler | R-N15三判据 |
| 08 | S6 双法互证（闸①） | S6 | 注册表 | object-matcher+logic-modeler | 双签异源R-U30 |
| 09 | S7 AI无法决策→决策卡多轮互动 | CX-2 | 自建 | catalog-lead+Mika | decision-card；R-D2拍板落规则 |
| 10 | S8 确定完整的挂载方案 | S7 | 注册表 | mount-matcher | 五级级联；margin<10转人工 |
| 11 | S9 填写变更申请表 | S8 | 注册表 | template-formatter | 官方模板原件；AS-13/19/20 |
| 12 | S10 生成待挂载导入清单 | CX-3 | 自建 | template-formatter | AS-03对账+AS-19逐格；T08 |
| 13 | S11 全量质检（闸②） | S9 | 注册表 | qc-auditor+qc-2 | qaGate异源；K18断言全量跑分 |
| 14 | 质检不通过→修复环 | S11 | 注册表 | fix-runner×2 | SP7三轮上限 |
| 15 | 复核是否通过→终裁 | S12 | 注册表 | qc-auditor+qc-2 | 终裁7值枚举 |
| 16 | 导入审批（数据治理专员） | CX-4 | 自建 | catalog-lead+vice-lead-quality | 双签审批；T02 |
| 17 | 目录挂载任务执行 | CX-5 | 自建 | mount-matcher+fix-runner | AS-09幂等重跑 |
| 18 | 状态正确？错误→重新挂载 | CX-6 | 自建 | qc-2 | AS-12md5回读；T07 |
| 19 | 终审回写+钉钉完成通知 | S10 | 注册表 | catalog-lead+Mika | 终审回写台账；T01 |

注：图中 S8/S9/S10 为体系步骤视角，注册表按 S7 定方案 / S8 填两张表对位（S8 拆为「申请表+导入清单」两站对应图中两步）；返工/复核回路以 S11→S12 站点表达。

## 引擎验证（verify_import.mjs，2026-11-16 全绿）

- parseDsl ✓ 19站6自建 ｜ importFromDsl ✓ 序列保持插入序
- **八门 8/8 = 100%**（V1完整性/V2能力绑定含断言/V3版本锚/V4存在性/V5异源纪律双签两席不同模型/V6可行性19.8h/V7齐套性/V8红线5/5）
- K19 估窗 19.8h（轮次2.2/并行13席）｜ emit↔parse 往返恒等（DSL铁律）
- 复跑：`node --experimental-strip-types verify_import.mjs`

## 参数占位说明

表数/域/死线未设（tables=0）——对应 CX-1 意图复述站职责：批次发起时由该站确认后填参数卡；表数>200 时 V7 会要求分片≥3。

## 文件清单

- `数据目录协作体系·批次挂载全流程（泳道图6afa9256）-v1-draft.dgp.yaml` — 导入件
- `派发单_泳道图6afa9256流程.md` — 引擎生成的五件套派发单
- `verify_import.mjs` — 引擎级验证脚本（复跑用）
- `泳道图原图_6afa9256.png` — ProcessOn 导出存档（免费账号带水印）
