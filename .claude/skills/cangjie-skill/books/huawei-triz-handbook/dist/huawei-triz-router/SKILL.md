---
name: huawei-triz-router
description: |
  华为 TRIZ 手册来源路由入口。当用户提到 TRIZ、发明问题解决理论、创新方法、华为创新实践，或需要创意心法、资源盘点、九宫格、ARIZ-2017C 总流程等未晋级为独立 Skill 的能力时使用；也用于把具体任务路由到技术矛盾、物理矛盾、IFR、根因分析、40 原则、功能模型、软件 TRIZ 等独立技能。不处理非 TRIZ 的一般咨询。
metadata:
  cangjie.generated-by: cangjie-tools v2.5.0
  cangjie.variant: router
  cangjie.bundle-id: bundle.huawei-triz-handbook
  cangjie.capability-count: 11
  cangjie.entrypoint-count: 8
---
# 华为高质量创新之道：TRIZ实战手册 — 来源路由入口（compact pack）

## 触发与不触发

**适用**：与本书能力域相关的咨询与任务（见下方路由表的意图列）。
**不适用**：
- 书摘、读后感、作者角色扮演
- 高级别 TRIZ 工具（物场分析、76 标准解、MSA/FAA——原书一级框架不涉及）
- TRIZ.huawei.com / IWB 平台界面操作（外部不可复现，已本地化替代）

## 核心原则（常驻速览，概览类问题读到这里即可回答）

1. 创新可工程化：先定义理想（IFR），再倒推障碍与资源，不从试错开始
2. 矛盾是机会：技术矛盾查矩阵得原则，物理矛盾用四大分离原则，两者可转化
3. 先看清问题再求解：根因树、资源盘点、九宫格、功能建模是四个分析透镜
4. 40 发明原则是跨行业专利提炼的通用解法字典，矩阵推荐结果需结合工程判断具体化
5. 原书为 ITRIZS 一级框架，矩阵推荐是经验概率启发而非标准答案

## 能力路由（先读本表，按意图加载 1 张能力卡）

| 用户意图 | 先读 | 补读/备注 |
|---|---|---|
| 没有创新灵感怎么办；如何产生好点子；如何训练创新思维 | references/capabilities/triz-idea-mindset.md | — |
| 定义理想方案；这个问题怎么破局；从最终目的倒推方案；设计新系统从哪入手 | references/capabilities/triz-ifr-seven-steps.md | 已晋级为独立 Skill `triz-ifr-seven-steps`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 为什么会出现这个问题；找到根本原因；问题反复出现怎么解；做根因分析 | references/capabilities/triz-root-cause-tree.md | 已晋级为独立 Skill `triz-root-cause-tree`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 盘点可用资源；低成本解决问题；还有什么资源可以利用 | references/capabilities/triz-resource-analysis.md | references/capabilities/triz-ifr-seven-steps.md、references/capabilities/triz-nine-windows.md |
| 换个角度看这个问题；系统性思考这个问题；还有什么没考虑到的维度 | references/capabilities/triz-nine-windows.md | references/capabilities/triz-resource-analysis.md |
| 发明原则X是什么；有哪些创新思路可以借鉴；矩阵推荐了原则怎么用；查 TRIZ 原则 | references/capabilities/triz-40-principles.md | 已晋级为独立 Skill `triz-40-principles`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 既要A又要B怎么解；改善X会导致Y恶化；技术权衡怎么破；查矛盾矩阵 | references/capabilities/triz-technical-contradiction.md | 已晋级为独立 Skill `triz-technical-contradiction`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| X要大又要小怎么办；同一参数有相反要求；物理矛盾怎么解；分离原则怎么用 | references/capabilities/triz-physical-contradiction.md | 已晋级为独立 Skill `triz-physical-contradiction`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 分析这个系统的问题结构；画功能模型图；系统建模找创新方向；这个问题太复杂怎么理清 | references/capabilities/triz-functional-model.md | 已晋级为独立 Skill `triz-functional-model`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 完整走一遍TRIZ创新流程；做一个创新项目；从需求收集到方案落地 | references/capabilities/triz-ariz-2017c.md | references/capabilities/triz-ifr-seven-steps.md、references/capabilities/triz-root-cause-tree.md、references/capabilities/triz-functional-model.md、references/capabilities/triz-technical-contradiction.md、references/capabilities/triz-physical-contradiction.md |
| 软件架构权衡怎么破；软件的性能和可靠性矛盾；用TRIZ解软件问题；接口慢和安全检查多的权衡 | references/capabilities/triz-software.md | 已晋级为独立 Skill `triz-software`（已安装时优先直接使用；本卡仅作原文与背景补充） |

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

- 问题不是技术矛盾/创新问题（如纯执行类任务）时停止并说明
- 矛盾无法翻译为工程参数时，转物理矛盾路径或声明缺口
- 需要精确 24×24 软件矩阵数据时，声明需 Bukhman 原著并给降级方案
