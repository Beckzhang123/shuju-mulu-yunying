# 体系意图 intent.md（T1·2026-11-06 建立）

## Problem
百丽数据目录存量 L1-L5 层级与物理表挂载率不足，需通过反向路线（从 IT 存量元数据出发）补齐目录骨架并产出挂载方案；单靠人工无法在可接受时间内完成九环节×九域规模的分析与治理。

## Proposed Outcome
每域交付四类产物：①注释补全产物（字段级中文名+来源列）②表画像十列③L3/L4/L5 匹配与归并报告④挂接方案三档分 sheet+两模板变更申请件（《业务目录L3变更申请》《业务目录L4L5变更申请》，2026-11-09 收敛；挂载并入 L4L5 物理表名列）——全部经独立质检 PASS、经人工终审、零写库。

## Affected Roles
catalog-lead（调度）/meta-completer/table-profiler/object-matcher/logic-modeler/mount-matcher/template-formatter（执行）/qc-auditor（质检）/fix-runner×2（修复）/architect（架构）/南山（终审+供给+审批）。

## Constraints
七条红线：零写库、T5 终审永远人工、存量变更走 Owner 审批、产物只进仓库、凭证不入库、跨链结论回源本域、无源值转暂缓禁编造。

## Open Questions
①锚点口径 453 vs 614 待裁定；②九域推广节奏与并行度上限；③T0 访谈配合机制（10 表待访）；④信号缺失域（办公系统部）源头治理方案。
