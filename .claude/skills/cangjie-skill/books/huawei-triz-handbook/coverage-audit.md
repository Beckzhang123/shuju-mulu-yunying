# coverage-audit.md — 原书关键任务覆盖审计（huawei-triz-handbook）

> 基准: BOOK_OVERVIEW.md 的 14 项原书关键任务（阶段 0 建立，不从 verified 反推）
> 审计时点: 阶段 1.5 完成后

| task_id | 读者任务 | 原文位置 | 候选 | decision | 最终去向 |
|---|---|---|---|---|---|
| task-01 | IFR 七步推导理想解 | Ch2 印22-46 | f05-f11, p04-p12, c11-c22, ce07/08 | verified | cap-02 |
| task-02 | 因果链→根因树根因分析 | Ch3 印47-73 | f12-f16, p14-p20, c23-c27, ce09-14 | verified | cap-03（术语更正：根因树+因果网络） |
| task-03 | 资源盘点 | Ch4 印74-87 | f17, p21-p25, c28-c33, ce15/16 | verified | cap-04（含"场"与差动资源更正） |
| task-04 | 九宫格系统思维 | Ch5 印88-108 | f18-f21, p26-p30, c34-c45, ce17-21 | verified | cap-05 |
| task-05 | 39 参数翻译+矩阵查表 | Ch7 印132-141+封二拉页 | f22/f23, p36-p40, c49, ce23 | verified | cap-07（矩阵数值缺口→外部工具，规则完整） |
| task-06 | 物理矛盾提炼+分离求解 | Ch7 印142-151 | f24/f25, p41-p43, c50-c55 | verified | cap-08 |
| task-07 | 技术↔物理矛盾转化 | Ch7 印151-153 | f26, p44, c56 | verified | 并入 cap-08（独立意图不足以单列） |
| task-08 | 40 发明原则应用 | Ch6 印109-131 | p31-p35, c46-c49 | verified | cap-06（34/35 OCR 缺失已标注） |
| task-09 | 功能模型图构建+创新方向 | Ch8 印154-193 | f27-f33, p45-p51, c57-c62, ce24-30 | verified | cap-09（IWB 外部不可用已标注） |
| task-10 | ARIZ-2017C 四阶段 | Ch9 印194-221 | f34-f41, p52-p63, c63-c67, ce31/32 | verified | cap-10 |
| task-11 | 软件 TRIZ+24×24 | Ch10 印222-232 | f42, p64-p66, c68-c70, ce33 | verified | cap-11（24×24 数值在 Bukhman 著作，已标注） |
| task-12 | STC 算子 | Ch2（STC 属 IFR 辅助） | f08, p10, c16-c19 | verified | 并入 cap-02（书内定位即辅助工具） |
| task-13 | 创意心法 | Ch1 印1-21 | f01-f04, p01-p03, c03-c10, ce01-06/34 | verified | cap-01 |
| task-14 | （参考）TRIZ 数字化平台 | Ch11 印233-241 | p67 | reference | references.md（外部不可用，仅综述） |

## 覆盖结论

- **14/14 任务全部有去向**：11 个 verified 能力单元 + 2 个并入项 + 1 个 reference
- **数据缺口补齐记录（2026-10-15，用户要求全部补齐后执行）**:
  1. ~~39×39 矩阵单元格数值~~ → **已补齐**：引入公开标准矩阵数据（1248 格，GitHub caolvfeng 仓库），经 4 重交叉验证与原书拉页一致（5G 案例格 (12,8)=[7,2,35] 完全吻合、拉页 OCR 残片 2 格吻合、300dpi 高清目视 5 格逐一吻合、空白格规则吻合）。资源：`resources/contradiction_matrix_39x39.{py,csv}` + `resources/matrix_39x39_provenance.md`
  2. ~~24×24 软件矩阵数值~~ → **降级方案补齐**：完整数据仅存于 Bukhman 付费书（Springer ISBN 978-981-16-1041-7），公开渠道确认无结构化版本。已建立三层降级查询方案（锚点格直查 + 24→39 参数语义映射查 39×39 + 空白格规则），锚点验证 (14,18)=[26,3] 与映射格 (26,27)=[18,3,28,40] 交集非空。资源：`resources/software_matrix_24x24.md`
  3. ~~原则 34/35 定义 OCR 缺失~~ → **根因查明并补齐**：印刷页 128 在扫描 PDF 中物理缺失（PDF 143=印 127，PDF 144=印 129），影响原则 33/34/35 三条。按 TRIZ 经典公开定义补齐（35 的软件解读原书已有可交叉验证），标注待对照纸质书核实。资源：`resources/principles_33_34_35_supplement.md`
  4. ~~IWB/TRIZ.huawei.com 不可复现~~ → **能力本地化替代**：矛盾矩阵查表已本地化（见 1）；IWB 流程与创新方向生成按原书规则给出完整手动执行路径；平台六大功能均给出手动等效工具。资源：`resources/iwb_platform_alternatives.md`
- **术语核验更正 6 项**（术语提取器提供，已生效）: 根因树/因果网络、四大分离原则、资源含"场"、功能二分法、无裁剪、STC 定位
