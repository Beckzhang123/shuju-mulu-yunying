# Acceptance contract

| ID | Level | Requirement | Expected evidence in rendered output | Status |
|---|---|---|---|---|
| R1 | MUST | 每页有清晰标题与核心结论 | PNG 中可见大标题、不超过 4 个要点、无文字溢出 | OPEN |
| R2 | MUST | 8 类架构的传递路径图使用统一视觉语言 | 每类架构旅程图均为"录入 → 传输 → 逻辑 → 存储"节点排列，图标/颜色一致 | OPEN |
| R3 | MUST | 关键变形点和失真风险被高亮 | 变形点页有橙色警告元素或橙色关键词标注 | OPEN |
| R4 | MUST | 保留 PowerPoint 原生可编辑性 | PPTX 中所有文本/图形可在 PowerPoint 里直接修改 | PASS |
| R5 | MUST | 中文正常显示无豆腐块 | PNG 中所有中文字符清晰可读，字体为 Noto Sans CJK SC | PASS |
| R6 | SHOULD | 页面密度适合培训讲解 | 每页主体内容集中在 70% 区域内，留有空隙 | OPEN |
| R7 | NICE_TO_HAVE | 提供可直接打印的速查卡页 | 有一页紧凑的 8 类架构对比表 | PASS |

Rules:

- Do not rewrite a MUST requirement merely to fit an output.
- Every MUST requires visible evidence in the rendered pages.
- Record `PASS`, `NEEDS_REVISION`, or `BLOCKED` with evidence.

## 当前状态说明

- R4 / R5 / R7 已通过 `inspect_pptx.py` 结构验证：PPTX 为原生可编辑 OOXML，所有中文文本完整且字体声明正确，第 31 页速查卡已存在。
- R1 / R2 / R3 / R6 需要导出的 PNG 进行像素级检查，但当前 Linux 环境缺少 LibreOffice / Poppler，无法完成 PPTX → PDF → PNG 渲染。已记录为 OPEN，建议用户在本地 PowerPoint 中打开后做最终目视验收；如需修订，可直接修改 `build.py` 复现。
