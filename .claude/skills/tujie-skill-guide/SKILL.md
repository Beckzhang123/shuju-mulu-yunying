---
name: tujie-skill-guide
description: |
  《图解 Skill——AI 提效实战指南》（宝玉）方法论路由入口。当用户想系统学习或查阅"技能（Agent Skills）制作"任何环节时使用：从零做技能（五步走/三类操作/三问判断）、写 SKILL.md 与 description、按需加载与上下文管理、三型技能写作模板、工作流编排与子智能体、设计/评测/迭代/版本策略、技能安全红线。本书另有 7 个独立晋级 Skill 处理高频独立意图（description 写作、值不值得判断、任务拆解、模型脚本分工、安全、评测循环、工作流编排）；本入口覆盖其余 9 张能力卡并承担"从头到尾做一个技能"的全流程导览。不用于具体某个环节的深入执行（直接用对应晋级 Skill），不讨论与 Agent Skills 无关的提示词技巧。
metadata:
  cangjie.generated-by: cangjie-tools v2.5.0
  cangjie.variant: router
  cangjie.bundle-id: bundle.tujie-skill-ai-guide
  cangjie.capability-count: 16
  cangjie.entrypoint-count: 8
---
# 图解 Skill——AI 提效实战指南 — 来源路由入口（compact pack）

## 触发与不触发

**适用**：与本书能力域相关的咨询与任务（见下方路由表的意图列）。
**不适用**：
- 与 Agent Skills 无关的提示词技巧
- 具体平台安装步骤（时效性强，以官方文档为准）
- 其他书的通用数据治理方法论

## 核心原则（常驻速览，概览类问题读到这里即可回答）

1. 技能=经验资产化：写一次复用无数次，可迭代可分享
2. description 是技能被发现的唯一开关：写好触发条件才能被正确调用
3. 动手前先五步走：拆任务→值不值得→模型脚本分工→选工具→守安全
4. 技能要迭代进化：日常小改三步验证，版本升级靠评测循环防退化
5. 安全是头等大事：技能有执行代码权限，三道闸不可省

## 能力路由（先读本表，按意图加载 1 张能力卡）

| 用户意图 | 先读 | 补读/备注 |
|---|---|---|
| 写技能描述；修改description；技能不触发排查；技能误触发抢活 | references/capabilities/description-writing.md | 已晋级为独立 Skill `description-writing`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 判断任务该不该做成技能；技能化决策；想做技能不知从哪下手 | references/capabilities/worth-it-judgment.md | 已晋级为独立 Skill `worth-it-judgment`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 拆解任务；分析任务环节；任务到技能第一步 | references/capabilities/task-decomposition.md | 已晋级为独立 Skill `task-decomposition`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 这步交给模型还是脚本；技能里要不要写脚本；固化方式选择 | references/capabilities/model-vs-script.md | 已晋级为独立 Skill `model-vs-script`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 安装第三方技能安全吗；技能安全清单；防止技能泄密；发布技能前安全自查 | references/capabilities/security-gates.md | 已晋级为独立 Skill `security-gates`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 测试技能好不好；给技能建立评测；升级后防退化；对比打分 | references/capabilities/eval-loop.md | 已晋级为独立 Skill `eval-loop`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| 把多个技能串起来；搭建工作流；技能接力；自动化流水线 | references/capabilities/workflow-composition.md | 已晋级为独立 Skill `workflow-composition`（已安装时优先直接使用；本卡仅作原文与背景补充） |
| SKILL.md怎么写结构；技能文件夹怎么组织；关联文件怎么放 | references/capabilities/skill-structure.md | references/capabilities/progressive-disclosure.md、references/capabilities/description-writing.md |
| 装了很多技能AI变笨；上下文管理；技能瘦身；token预算 | references/capabilities/progressive-disclosure.md | references/capabilities/skill-structure.md |
| 从零设计一个技能；技能需求分析；写技能前想清楚什么 | references/capabilities/skill-design.md | references/capabilities/skill-authoring.md、references/capabilities/v1-v3-iteration.md |
| 写技能正文；技能正文怎么组织；三种技能类型 | references/capabilities/skill-authoring.md | references/capabilities/skill-design.md、references/capabilities/skill-structure.md |
| 改技能；修技能问题；技能小迭代 | references/capabilities/iterate-and-verify.md | references/capabilities/eval-loop.md、references/capabilities/v1-v3-iteration.md |
| 新技能从哪个版本做起；技能版本升级规划；V1V2V3 | references/capabilities/v1-v3-iteration.md | references/capabilities/iterate-and-verify.md、references/capabilities/eval-loop.md、references/capabilities/skill-design.md |
| 派子智能体干活；并行任务分工；子智能体怎么用 | references/capabilities/subagent-delegation.md | references/capabilities/workflow-composition.md |
| 做数据分析技能；分析报告技能；三阶段分析法 | references/capabilities/analysis-skill-pattern.md | references/capabilities/v1-v3-iteration.md、references/capabilities/direction-not-params.md |
| 怎么给智能体提需求；提示词写目标还是步骤；需求描述改写 | references/capabilities/direction-not-params.md | references/capabilities/skill-design.md、references/capabilities/model-vs-script.md |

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

- 任务不在"做技能"范畴时改用领域专用 skill
- 需要具体某环节深入执行时直接调对应晋级 Skill（description/worth-it/task/model-script/security/eval/workflow）
