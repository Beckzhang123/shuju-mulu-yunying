---
name: business-object-identification
description: 业务对象提取识别（华为方法论：四原则+三性+5步SOP+L1-L5归位）。本文件为工程仓库内底稿：live 版位于 /workspace/.claude/skills/business-object-identification/SKILL.md（六阶段工作流+references 三件），本工程产物只进本仓库，沉淀规则先落此页，由仓库所有者同步至 live 版。
---

# 业务对象提取识别技能——工程底稿（防御规则沉淀页）

方法与全文见 live 版 SKILL.md 与 references（methodology.md / templates.md / cases-and-counterexamples.md）；
使用该技能的工程角色底稿：`05_技能底稿/agents/object-matcher.md`（环节5 业务对象匹配员）。
本页承接本工程（反向目录重构·零售试点）QC 防御规则沉淀，逐条注明来源 QC 与批准依据。

## 质量自检断言规范

1. **执行脚本断言必须可失败、禁恒真式**（R-2 沉淀·2026-11-04）：断言须实际校验产物单元格/计数/口径/顺序闸（如「T1→T5 五通道闸按序实存」「终审标记列与叙述一致」），禁止恒真条件、断言体不触及被检对象、或 `assert True` 式写法——恒真式断言＝未断言，断言不可失败则断言体系失效。当事缺陷：环节5 执行脚本断言 A3b 恒真（当事单元格已由 object-matcher 顺手修正，commit `4314175`）。
   - 来源 QC：`03_审计/抽检记录_环节5_L3匹配_零售.csv`（「断言A3b恒真式」条＋C全局「断言禁用恒真式(防御规则：断言必须可失败)」）。
   - 批准依据：MUL-7 人工终审代批裁决 §二 R-2 批准（2026-11-04，评论 `01a1a6af-5180`，南山审核权委托代批）。
