# 流水线状态 — 《智能化数据管理知识体系指南》(IDM-300C)

- book_slug: idm-300c
- 源文件: /workspace/011个人知识库/本体资料/智能化数据管理 知识体系指南 300C P506.pdf
- 形态: 图片版 PDF（无文本层），506 页，334MB，484 条页级书签
- 处理方案: PyMuPDF 渲染 + Tesseract chi_sim OCR + 视觉读图
- 工作目录: /workspace/books/idm-300c/
- 输出模式: pack（exhaustive 模式，14 域全覆盖不漏细节）
- 出版信息: DAMA 大中华区编著，电子工业出版社 2026.7，ISBN 978-7-121-53150-7
- 完成日期: 2026-10-20

## 阶段进度（全部完成）

- [x] 阶段 0 — Adler 整书理解 → BOOK_OVERVIEW.md（14 域 × 统一模板）
- [x] 阶段 1 — 5 类 7 agent 提取 → candidates/（792条：framework230/principle410/case55/counter62/glossary35）
- [x] 阶段 1.5+2 — 5 域组蒸馏 agent 归并验证+写卡 → 26 能力簇全verified + 26 张能力卡（72-140行/张）
- [x] 阶段 1.6 — 晋级门 → destinations.json（7晋级+19路由，软预算8）
- [x] 阶段 3 — Zettelkasten → GLOSSARY.md（35术语）+ also_read（50条关系）
- [x] 阶段 4 — 压力测试（26套test-prompts 182条 + 7晋级49条盲测：should_not 14/14 + cross-skill 7/7 + should_trigger&edge 28主对）
- [x] 阶段 5 — 编译交付（pack编译hard-gate通过 + 8skill安装到/workspace/.claude/skills/ + 宿主已加载 + DIGEST 43608字节≈1.0万字）

## 交付清单

**8 个可发现 skill（已安装 .claude/skills/）：**
- idm-300c-guide（路由入口）
- governance-rules / data-standard / metadata / data-quality / master-data / data-security / maturity-assessment（7晋级）

**配套产物：**
- 26 张能力卡（含19张路由卡经入口可达）
- DIGEST.md 精华长文（43608字节≈1.0万字，14/14域全覆盖）
- GLOSSARY.md（35术语）/ verified.yaml（26簇）/ coverage-audit.md（I-T0~I-T14+I-TX全覆盖）/ destinations.json
- 测试：.cangjie/eval/ 26套test-prompts(182条) + blind/results-7-promoted.json 盲测结果
- 审计：candidates/（792条原始候选）+ 多源交叉勘误记录

## 多源交叉发现（已入卡 B 段与 DIGEST 局限节）

- P-D-O/P-D-C-O/P-C-D-O 三口径冲突（第1/4/8章，glossary+counter+framework 三源确认）
- 集体创作口径不一致：第6章目标节疑从第10章复制(p190)、第12章图12-1标题未净化(p397)
- 章末案例承诺与实际不符：前言承诺每章有，实际仅第6/11/13章专设
- 案例成效未独立核实：c27/c43 无署名聚合成效；c45 数字两读(250% vs 25%-30%)
- OCR 数值存疑：覆盖率93%/95%/98%三读、SMART值、153%疑15%等（卡内标注待核）
- framework-ch8-14.md 第14章条目缺失（maturity-assessment 卡用 principles 补齐）

## 标注

- output评测（with_skill vs without_skill 实际运行对比）未完整做，触发评测已通过
- 持续进化：可喂 darwin-skill `darwin evolve books/idm-300c/` 用 test-prompts 自动进化
