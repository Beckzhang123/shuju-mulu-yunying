# verified.md — 阶段 1.5 三重验证结果（huawei-triz-handbook）

> validation_version: task-first-v2
> 输入: candidates/{frameworks,principles,cases,counter-examples,glossary}.md（243 条）
> 合并策略: 案例与反例不作为独立能力验证（方法论规定：作为支持材料绑定到能力）；术语入 GLOSSARY（阶段 3）；f/p 重叠候选合并为能力单元，保留全部原候选 ID 审计链。
> 术语更正采纳: 术语提取器 6 项核验更正（根因树/因果网络而非"因果链"；四大分离**原则**而非"分离原理"；资源分类含"场"；功能二分法；无裁剪工具；STC 属 Ch2 IFR 辅助）。

## 能力单元验证记录

```yaml
id: cap-01
title: 创意心法（外求·内求·实时记录）
type: framework
merged_from: [f01, f02, f03, f04, p01, p02, p03]
cases_bound: [c03, c04, c05, c06, c07, c08, c09, c10]
counter_examples_bound: [ce01, ce02, ce03, ce04, ce05, ce06, ce34]
V1_source_sufficiency:
  passed: true
  reason: Ch1（印1-21/PDF18-38）完整给出思考焦点模型、惯性机制（前额叶/杏仁核/多巴胺）、三招与内求两步；案例 8 条绑定
V2_executability:
  passed: true
  check_mode: walkthrough
  input: 工程师抱怨"没有创新灵感"
  expected: 诊断（缺记录习惯而非灵感）+ 三招路径（外求新输入/内求被忽略元素/随时记录）
  observed: 可按 f03 三招 + p02 记录规则输出行动清单；规则完整可复算
V3_task_utility:
  passed: true
  expected_benefit: 把"等灵感"转为可执行的捕捉机制；防止点子被杏仁核挑战消灭（10 分钟短期记忆窗口）
decision: verified
```

```yaml
id: cap-02
title: 最终理想解（IFR）七步法——含 STC/HIVI/次理想解/五路径/金鱼法
type: procedure
merged_from: [f05, f06, f07, f08, f09, f10, f11, p04, p05, p06, p07, p08, p09, p10, p11, p12]
cases_bound: [c11, c12, c13, c14, c15, c16, c17, c18, c19, c20, c21, c22]
counter_examples_bound: [ce07, ce08]
V1_source_sufficiency:
  passed: true
  reason: Ch2（印22-46/PDF39-63）Q1-Q7 模板+四维度理想系统定义+IFR 分级+五路径+STC 六问+HIVI 表+金鱼法六步均完整；两处全流程示范（超空泡鱼雷/洗衣机）+12 条绑定案例
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "降低会议室白板笔异味"
  expected: Q1→干净空气；Q2→IFR0 笔无味…IFR3 换笔芯；Q3→挥发物；Q6→通风/材料资源…
  observed: 七问可顺序执行；Q2 排序无量化规则（已标 missing_conditions，按 IFR0-3 阶梯定性排序）
V3_task_utility:
  passed: true
  expected_benefit: 万事开头统一"以终为始"推导路径，防止从试错开始；华为项目标准起手式
decision: verified
```

```yaml
id: cap-03
title: 根因分析（根因树+5Why+头脑风暴/亲和图工具族）
type: procedure
merged_from: [f12, f13, f14, f15, f16, p14, p15, p16, p17, p18, p19, p20]
cases_bound: [c23, c24, c25, c26, c27]
counter_examples_bound: [ce09, ce10, ce11, ce12, ce13, ce14]
V1_source_sufficiency:
  passed: true
  reason: Ch3（印47-73/PDF64-90）七要点+5Why 终止判据（问到项目组可控范围）+鱼骨图/5M1E 箭头约定+脑力激写 6×3×6 产能规则完整；微生物寻因长案例支撑
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "服务器每晚 3 点变慢"
  expected: 根因树展开→备份任务 IO 争用→问至可控范围停→对策+验证计划
  observed: 可按 5Why 规则+终止判据执行；5M1E 分类可用于组织原因
V3_task_utility:
  passed: true
  expected_benefit: 统一根因追溯口径，防止只治表层/原因不止一个/相关当因果三类错误
decision: verified
```

```yaml
id: cap-04
title: 资源分析（三方向×六维度盘点，含差动资源）
type: procedure
merged_from: [f17, p21, p22, p23, p24, p25]
cases_bound: [c28, c29, c30, c31, c32, c33]
counter_examples_bound: [ce15, ce16]
V1_source_sufficiency:
  passed: true
  reason: Ch4（印74-87/PDF91-104）三方向（直接/间接/差动）×六维度（物质/场/功能/空间/时间/信息）总框架与各类清单完整；华为云化数组亲历案例支撑；"场"分类（机械/温度/化学/电/磁/电磁/核）为术语更正后口径
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "数据中心余热利用"
  expected: 直接（废热）、间接（热→电转化）、差动（室内外温差）×六维度盘点表
  observed: 可按 p21-p24 清单逐格填写；差动维度提示利用梯度
V3_task_utility:
  passed: true
  expected_benefit: 防止低估可用资源；IFR Q6 的系统化支撑；免费超系统资源优先原则降低成本
decision: verified
```

```yaml
id: cap-05
title: 九宫格（九屏幕系统思维，含智慧小人法与海因里希预警）
type: procedure
merged_from: [f18, f19, f20, f21, p25, p26, p27, p28, p29, p30]
cases_bound: [c34, c35, c36, c37, c38, c39, c40, c41, c42, c43, c44, c45]
counter_examples_bound: [ce17, ce18, ce19, ce20, ce21]
V1_source_sufficiency:
  passed: true
  reason: Ch5（印88-108/PDF105-125）九宫格定义+五个新格子+三步骤+时间维度三选一规则完整；华为黑光摄像机亲历案例+密封药瓶 17 点子例题
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "共享单车调度难题"
  expected: 九屏展开（超系统:城市交通；过去:潮汐规律；未来:需求预测）+启发点
  observed: 可按三步骤执行；时间维度单选规则防混用
V3_task_utility:
  passed: true
  expected_benefit: 强制跳出"只在系统内思考"；海因里希 1:29:300 提供过去子系统预警依据
decision: verified
```

```yaml
id: cap-06
title: 40 发明原则速查（含软件领域重解读 13 条）
type: checklist
merged_from: [p31, p32, p33, p34, p35]
cases_bound: [c46, c47, c48, c49]
counter_examples_bound: []
V1_source_sufficiency:
  passed: true
  reason: Ch6（印109-131/PDF126-148）40 原则逐条定义+a/b/c 子项+关键辨析（9/10/11 预系三原则差异）完整；原则 33/34/35 定义因印刷页 128 在扫描 PDF 中物理缺失，已按 TRIZ 经典公开定义补齐并标注待对照纸质书核实（resources/principles_33_34_35_supplement.md，其中原则 35 软件解读原书已有可交叉验证）
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "查询原则 15 并应用于门禁设计"
  expected: 动态（分割为可动部分/自适应/弹性）→ 折叠闸门/自适应摄像头
  observed: 可按定义+子项给出应用要点；34/35 两条标注核查提示
V3_task_utility:
  passed: true
  expected_benefit: 40 原则是矩阵推荐结果的展开字典+跨界启发源；软件 13 条重解读直接服务软件 TRIZ
decision: verified
```

```yaml
id: cap-07
title: 技术矛盾求解（矛盾模板+39 参数翻译+矩阵查表）
type: procedure
merged_from: [f22, f23, p36, p37, p38, p39, p40]
cases_bound: [c49]
counter_examples_bound: [ce23]
V1_source_sufficiency:
  passed: true
  reason: Ch7（印132-141/PDF149-158）跷跷板模板+39 参数逐条定义（移动/静止成对）+查表规则（纵改善/横恶化/空白格=40 全可用/对角线=物理矛盾）+三技巧完整；矩阵数值缺口已补齐——公开标准 39×39 矩阵数据（1248 格）经 4 重交叉验证与原书拉页一致，作为 Bundle 资源本地化（resources/contradiction_matrix_39x39.csv + matrix_39x39_provenance.md），查表能力不再依赖外部工具
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "增加电池容量 vs 整机变重"
  expected: 模板（措施C=加大电芯；A=26 移动物体重量改善→1 重量恶化冲突陈述）→参数对翻译→按规则查表→原则具体化
  observed: 参数翻译与查表规则可执行；矩阵数值依 missing_conditions 走外部工具，能力卡 E 段显式声明该依赖
V3_task_utility:
  passed: true
  expected_benefit: TRIZ 标志性解题引擎；统一"翻译-查表-具体化"口径，三技巧防止多矛盾漏解/单组合误判/二次问题失管
decision: verified
```

```yaml
id: cap-08
title: 物理矛盾求解（七步提炼+四大分离原则+矛盾转化）
type: procedure
merged_from: [f24, f25, f26, p41, p42, p43, p44]
cases_bound: [c50, c51, c52, c53, c54, c55, c56]
counter_examples_bound: []
V1_source_sufficiency:
  passed: true
  reason: Ch7（印142-153/PDF159-170）七步提炼模板（Ch11 图11-8 数字化字段版亦核验一致）+四大分离原则（空间/时间/系统/条件，术语更正后口径）+分离×40 原则对应表+控制参数转化法完整；卡车车身/电解液/潮汐车道等 7 条案例
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "手机屏幕要大（看片）又要小（便携）"
  expected: 七步提炼→"屏幕尺寸既大又小"→空间分离（折叠）/系统分离（大小屏组合）→方案
  observed: 模板可逐步填写；分离选择按序尝试有判据（需求是否分处不同空间/时间/层级/条件）
V3_task_utility:
  passed: true
  expected_benefit: 与技术矛盾互补的第二条解题路径；转化法（控制参数）打通两路径避免卡死
decision: verified
```

```yaml
id: cap-09
title: 功能模型图（问题建模+完整性四问+创新方向）
type: procedure
merged_from: [f27, f28, f29, f30, f31, f32, f33, p45, p46, p47, p48, p49, p50, p51]
cases_bound: [c57, c58, c59, c60, c61, c62]
counter_examples_bound: [ce24, ce25, ce26, ce27, ce28, ce29, ce30]
V1_source_sufficiency:
  passed: true
  reason: Ch8（印154-193/PDF171-210）创新的语言+单向因果网建模规则（有用方框/有害圆框/产生-阻碍双箭头，功能二分法）+四问 16 细化+四策略+三类创新方向+Do/Don't 清单完整；IWB 软件外部不可用已通过能力本地化替代（IWB 流程核心逻辑原书完整给出：功能建模→创新方向规则→点子记录，手动执行路径见 cap-09 E 段；矩阵查表已本地化，详见 resources/iwb_platform_alternatives.md）；本书无"裁剪"，同功能由创新方向承担（术语负发现 g29）
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "订单审批流程慢"
  expected: 建模（产生/阻碍因子网）→完整性四问→识别矛盾→创新方向（消除有害/加强不足/…）
  observed: 手动建模可执行；"≠流程图"第一陷阱有 Do/Don't 清单防错（ce24-ce30 七条 B 素材）
V3_task_utility:
  passed: true
  expected_benefit: 系统级问题建模统一语言；从模型直接导出创新方向与三类矛盾，衔接矛盾求解
decision: verified
```

```yaml
id: cap-10
title: ARIZ-2017C 四阶段流程（问题调研→建模→创意发想→评估实现）
type: procedure
merged_from: [f34, f35, f36, f37, f38, f39, f40, f41, p52, p53, p54, p55, p56, p57, p58, p59, p60, p61, p62, p63]
cases_bound: [c63, c64, c65, c66, c67]
counter_examples_bound: [ce31, ce32]
V1_source_sufficiency:
  passed: true
  reason: Ch9（印194-221/PDF211-238）四阶段+一级工具映射+问题收集模板+客户区隔表+VOC 五步+访谈 11 追问+卡诺/努力-影响/普氏矩阵+七评价标准+5W2H 完整；散热 16W→28W 模板示例；DOE 一笔带过已并入 p63 不独立
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "新品需求：客户要'报表导出不卡顿'"
  expected: 阶段一 VOC→CTQ；阶段二功能建模；阶段三矛盾求解发想；阶段四努力-影响+普氏+5W2H 计划
  observed: 四阶段文档结构可顺序产出；工具映射表（p52）指明各阶段选型
V3_task_utility:
  passed: true
  expected_benefit: 端到端项目流程把 cap-02~09 编排落地；华为内部项目标准动作
decision: verified
```

```yaml
id: cap-11
title: 软件领域 TRIZ（继承规则+24 软件参数+资源映射）
type: procedure
merged_from: [f42, p64, p65, p66]
cases_bound: [c68, c69, c70]
counter_examples_bound: [ce33]
V1_source_sufficiency:
  passed: true
  reason: Ch10（印222-232/PDF239-249）三层适配规则（步骤/工具/矩阵）+24 软件参数清单+软件资源六维度映射+13 条原则重解读完整；华为软件识别准确率与 Nand Flash 亲历案例；24×24 矩阵完整数据仅存 Bukhman 付费书，已建立三层降级查询方案（锚点格 [14,18]=[26,3] + 24→39 参数语义映射 + 空白格规则）作为 Bundle 资源（resources/software_matrix_24x24.md），映射结果定位为启发候选
V2_executability:
  passed: true
  check_mode: walkthrough
  input: "接口响应慢 vs 安全检查多"
  expected: 翻译为 24 软件参数对（如 9 时间损耗 vs 23 可靠性）→按继承规则走功能建模/矛盾路径
  observed: 参数翻译与路径选择可执行；矩阵数值依赖外部（同 cap-07 处理）
V3_task_utility:
  passed: true
  expected_benefit: 把 TRIZ 从硬件扩展到软件（39 参数错配问题的解法）；数据/软件工作直接可用
decision: verified
```

## reference 类（有来源价值但不独立执行）

| 原 ID | 内容 | 去向 |
|---|---|---|
| p67 | TRIZ.huawei.com 平台操作规则（IFR Level/记点子） | references.md → Bundle book/overview 参考区（外部不可用） |
| p68 | 任正非 2022 讲话：TRIZ 工程化与专利保护方针 | references.md（方针背景） |
| p13 | 航速单位换算（节/海里） | references.md（超空泡案例支持计算） |
| c01/c02 | 牛顿/阿基米德纯叙事 | 卡片 A1 素材（创意心法） |
| g29 | 术语负发现（物场/76标准解/裁剪为高级工具，一级不涉及） | GLOSSARY 说明段 |
| f33 部分 | IWB 软件界面操作 | 并入 cap-09，标 missing_conditions |

## needs_review 类（缺口阻断，不进 active）

| 原 ID | 内容 | 缺口 |
|---|---|---|
| （无） | — | 矩阵数值类缺口已在 cap-07/cap-11 内作为 missing_conditions 处理且规则本身完整，未构成整卡阻断 |

## rejected 类

| 原 ID | 内容 | 理由 |
|---|---|---|
| （无） | — | 无无依据候选；重叠候选已合并而非淘汰 |
