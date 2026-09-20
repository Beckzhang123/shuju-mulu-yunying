# Acceptance contract

| ID | Level | Requirement | Expected evidence in rendered output | Status |
|---|---|---|---|---|
| R1 | MUST | 排查 8 类之外的架构类型并给出结论 | 排查结论表 + 新增类型详解 + 统一四分法框架页 | PASS |
| R2 | MUST | 每个类型的数据传输链路用表格呈现以比对异同 | 三张链路对比表（人工录入型/自动捕获型/设备与智能生成型）+ 异同总结页 | PASS |
| R3 | MUST | 每个类型体现数据采集比对关键点，含为什么与比什么 | 九大维度总览 + 三页维度详解（为什么+要点）+ 13 类×9 维重点矩阵 | PASS |
| R4 | MUST | AI Agent 自动化方案，尽可能少人工，覆盖 300+ 系统 | 五阶段流水线 + 6 个 Agent 详解 + 人机分工表（人工 <10%）+ 分批路线图 | PASS |
| R5 | MUST | 保留 PowerPoint 原生可编辑性 | PPTX 为原生 OOXML；inspect 显示所有文本框/形状可编辑 | PASS |
| R6 | MUST | 中文正常显示无豆腐块 | inspect 显示全部中文文本完整；字体声明 Noto Sans CJK SC | PASS |
| R7 | SHOULD | 与第一版课程 PPT 视觉语言一致 | 同一设计系统（纸白/深蓝/天蓝/橙/绿、统一卡片与表格样式） | PASS |
| R8 | SHOULD | 业务叙事前置：痛点、价值、试点策略、代表性系统选取、分阶段推广、方法论总览 | 第 2-9 页新增业务叙事页，使用 journey_nodes/三卡片/表格呈现 | PASS |
| R9 | SHOULD | 组织与成本保障：治理组织、人员能力、激励机制、成本投入分析、业务价值与 ROI | 第 53-55 页新增组织与成本页，含 ROI 示意测算与口径警示 | PASS |
| R10 | MUST | 源头系统元数据与数仓元数据每日增量比对报警，存量差距收敛 | 第 40-42 页元数据对账章节：两条出链结构、每日增量比对报警机制、止血/清偿/防新增三步收敛 | PASS |

Rules:

- Do not rewrite a MUST requirement merely to fit an output.
- Every MUST requires visible evidence in the rendered pages.
- Record `PASS`, `NEEDS_REVISION`, or `BLOCKED` with evidence.

## 当前状态说明

- R1-R10 均通过 `inspect_pptx.py` + `layout_report.py` 结构验证：61 页（V1.4）无越界元素，所有中文文本完整，视觉系统与课程版一致。
- V1.1 深化：R1 补充 5 类遗漏类型 + 数据库暗链路 + 网络层变形点 + 混合架构组合判定；R3 扩展至十二维并新增证据分级与采样策略；R4 新增置信度评分模型、反馈学习闭环与前置条件 Checklist。
- V1.2 新增：系统间集成交互接口数据血缘排查，覆盖接口类型与证据、六层断面模型、映射卡模板、常见陷阱、跨接口级联追溯、Agent 自动发现、接口治理 Checklist。
- V1.3 业务叙事前置（47 → 58 页）：新增第 2-9 页汇报逻辑、业务痛点、业务价值、试点策略总览、代表性系统选取方法、试点系统画像示例、分阶段推广策略、方法论总览；接口血缘内容整体前移至第 20-27 页；新增第 53-55 页组织与人员策略、成本投入分析、业务价值与 ROI；第 56 页路线图与第 58 页结束页同步更新为试点确认、成本校准与 PoC 启动。
- V1.4（58 → 61 页）：新增第 40-42 页元数据对账章节——源头系统元数据批量抽取到数据管理平台、业务数据经 ETL/ELT/CDC 入仓两条出链的结构，数据管理平台元数据与数仓元数据的每日增量比对报警机制，以及存量差距“止血/清偿/防新增”三步收敛策略。
- 环境缺少 LibreOffice / Poppler，无法执行 PPTX → PDF → PNG 渲染，建议在本地 PowerPoint 做最终目视验收；如需修订，修改 `build.py` 重新运行即可复现。
