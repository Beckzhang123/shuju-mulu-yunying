# S2 片A·cms 98 表表画像 审计说明（快速版）

- 任务：MUL-238（父站 MUL-227 第 2.4 批跨 7 库 224 表）
- 规则版本：**K16@4c261fd**（R-A41 唯一入口／R-A42 快照族／R-A43 消息族／R-A45 报表看内容／R-A40 字典三层／R-N14 三类分流／R-N5 字符集）；SP 锚 @3ab0dfe
- 输入基线：**commit 5457afd**；输入件 `输入/需要挂载的表20261109_第2.4批.xlsx`（md5 23469308e751ae30c4a7da3b74f42b94）
- 开工基线校验：`git diff --quiet 5457afd -- 20261110_第2.4批_跨域挂载/输入/` → exit 0（三件切片＋输入件均未在基线后变更）
- 产物：`产物/S2_表画像_片A_cms.csv`（98 行 × 17 列）
- 修订：MUL-238 首检（FAIL@af1ac97）M1–M6 必改项已全数修复，修复对照见 §7.1
- 自证件：`审计/S2_片A_自证件_快速版.csv`（35 条断言，含 9 条注入反例）
- 可复跑：`python3 审计/S2_片A_执行脚本.py && python3 审计/S2_片A_断言.py`

## 一、结果统计

| 维度 | 值 |
|---|---|
| 表数 | 98（沿袭 34 ＋ 新面 64） |
| 字段行 | 2078（＝输入件 cms 字段行 2,078，对账零差） |
| 终裁处置 | NORMAL 72／T2 22／T1 3／EXCLUDE 1 |
| 是否非业务表 | 是 1／否 97 |
| BI 业务项（去重） | 69 个（含 1 个技术表口径「无（技术实现表）」） |
| 所属系统 | 1 值：零售内容管理系统（cms库） |

功能模块分布：品牌营销预算管理 17；项目立项管理 14；市场费用管理 10；基础资料管理 8；展卖分析 7；市场VM管理 6；报价管理 6；多品联动与周年庆分析 5；品牌宣传管理 5；组织架构管理 4；权限管理 3；市场情报管理 3；零售营销费用管理 2；商品主数据 2；模板配置管理 2；竞品与渠道监测 1；任务中心 1；汇率管理 1；渠道管理 1。

## 一之一、`判据层` 取值词表（18 值·MUL-238 M6 补）

> **口径声明（必读）**：本列 L 前缀是**判据形态标记**（L1 技术无业务面／L1.5 报告内容／L2 业务实体形态／L3 规则配置形态），
> **不是**治理体系的 `L1库 / L2域 / L3实体 / L4对象` 归属层级，禁作分层结论引用。

| 判据层取值 | 含义（字段面证据形态） | 对应终裁类 | 行数 |
|---|---|---|---|
| `L1-附件元数据` | 仅文件元数据（名称/路径/大小/文件ID/类型）＋关联业务编码，零度量零业务文本 | EXCLUDE | 1 |
| `L1.5-报告内容` | 仅记录主键＋报告 JSON 全文，零业务主体键、零度量 | T1 | 3 |
| `L2-业务主体键` | 含唯一业务主体键（商品/品牌部/组织/渠道编码）＋多属性，可实例化 | NORMAL | 7 |
| `L2-业务主体键+度量` | 业务主体键＋可归集金额/数量度量 | NORMAL | 6 |
| `L2-业务事项+度量` | 业务事项键（报价日期/币种对）＋事项级度量 | NORMAL | 1 |
| `L2-业务事项键` | 业务事项键（项目/预算编码）＋事项级属性值，无金额度量 | NORMAL | 2 |
| `L2-业务事项键+度量` | 业务事项键＋费用/目标金额度量 | NORMAL | 13 |
| `L2-业务工作项` | 任务内容＋人工接收人＋计划/实际完成时间＋状态 | NORMAL | 1 |
| `L2-业务维度字典` | 有层级/分类/日期属性的可分析维度（非 code+name+sort） | NORMAL | 2 |
| `L2-单据主表` | 单号＋日期＋状态生命周期＋审批态，标准单据主体 | NORMAL | 5 |
| `L2-单据流转` | 审批实例全生命周期（发起/状态/结束时间） | NORMAL | 1 |
| `L3-关系型配置` | 零度量、双侧编码对编码、审计为主（R-N14 关系型） | T2 | 3 |
| `L3-字典三件套` | code+name(+sort/type) 三件套、零度量、零业务主体（R-A40 技术字典） | T2 | 7 |
| `L3-权限配置` | 员工/角色＋多维权限范围编码，授权关系形态 | T2 | 2 |
| `L3-权限配置（时点副本）` | 同上，表名命中 `_YYYYMMDD`（R-A42 时点副本，挂主表同一 L4） | T2 | 1 |
| `L3-规则配置` | 规则/参数/权重/模板定义，不可实例化为业务事件 | T2 | 9 |
| `沿袭-2.2批结论` | 沿用 2.2 批 PASS 结论，本批未重判（R-N1/R-A9） | NORMAL | 34 |

映射自洽（脚本 A6/A20 背书）：`L1*`→EXCLUDE／`L1.5`→T1／`L2*`→NORMAL／`L3*`→T2，无跨类混用。

## 二、R-A21 列义辨析（复算必看·R-A21b）

本件 17 列中两处置列并存，**终裁列＝`终裁处置`**：

| 列 | 口径 | 用途 |
|---|---|---|
| `机械分类器(R-A21)` | 仓库分类器 `挂载处置分类器.py` 机械输出（表名/中文名正则） | **存档/召回口径，非终裁**；列名自带口径标记 |
| `已废止信号(R-A19)` | R-A19 四层文本信号（R-A41 已于 2026-11-10 废止） | **存档信号列，不参与定性**；列名标注「已废止」 |
| `终裁处置` | 逐表过字段清单后的 R-A21 四分类结论 | **本批终裁列**；A6 断言即以此列跑 R-A21b |

两列差异 **44 行**，全部为机械口径改判（示例：linkage_anniv_zone_year 机械=T1→终裁=NORMAL）。逐行映射见 `审计/S2_片A_两处置列差异映射.csv`（44 行）；`已废止信号(R-A19)` 与派生列 `是否非业务表` 矛盾 **50 行**，逐行不再采信理由见 `审计/S2_片A_R-A19信号矛盾映射.csv`。注意两组集合**不同**：44 行＝两处置列之差（含 brand_unit_sequence 机械 EXCLUDE→NORMAL），50 行＝R-A19 信号与派生列之差（含 34 张沿袭表被 R-A19 记 T1），不可互相替代。R-A21b 自检以终裁列为准：`是∧NORMAL` **0 行**、`否∧EXCLUDE` **0 行**。

## 三、R-A45 落地：报表关键词只作召回

机械分类器按「STA_/REPORT/汇总/报表/统计」正则给出 T1 **34 行**；终裁按字段面三分后 T1 仅 **3 行**。

| 表 | 机械口径 | 终裁 | 字段面证据 |
|---|---|---|---|
| market_mp_competitor_record_content | T1 | T1 | 仅 record_id＋report_content（JSON 报告全文），零业务主体键/度量 → 报告内容本体 |
| market_mp_hot_word_record_content | T1 | T1 | 同上（2 字段同形，§5 陷阱 8 全族统一） |
| market_mp_story_record_content | T1 | T1 | 同上（2 字段同形） |
| 沿袭 34 表（品宣/展卖/费用/VM/多品联动汇总族） | T1（机械） | NORMAL（沿袭） | 见 §四 与 §六 观察项 |

即：机械 T1 的 34 行中，**31 行为沿袭面**（沿用 2.2 批 PASS 的 NORMAL，见 §四），3 行为报告内容本体。本片无「仅凭表名判 T1」的终裁行（A17 断言背书）。

## 四、沿袭面 34 表一致性核定（R-N1／R-A9，逐表一行）

口径：沿袭面＝`审计/跨批交叉预检.json` 键 `2.2` 的 cms 段（34 表）。处置＝**沿用 2.2 批 PASS 结论**（BI 根名/作用/场景/中文名/数据源逐字零改写，禁新名禁重复建模）。字段集复核：2.2 输入件字段集 ⊆ 2.4 输入件字段集，30 表增量仅 id＋四项审计列，2 表（anniversary_linkage_annual／exhibit_sell_monthly_efficiency）另增 same_period_profit（同期利润额），**业务字段零缺失**。

| 表英文名 | 表中文名 | 功能模块 | BI 业务项 | 终裁 | 与 2.2 结论 | 2.2 字段数 | 2.4 字段数 | 字段增量 |
|---|---|---|---|---|---|---|---|---|
| anniversary_linkage_annual | 周年庆&渠道多品联动年度报表 | 多品联动与周年庆分析 | 周年庆及多品联动项目费用 | NORMAL | 一致 | 23 | 29 | id、same_period_profit、create_user、create_time、update_user、update_time |
| brand_publicity_city_month | 品宣-管理城市按月汇总 | 品牌宣传管理 | 品牌宣传投放与产出 | NORMAL | 一致 | 17 | 22 | id、create_user、create_time、update_user、update_time |
| brand_publicity_city_year | 品宣-管理城市按年汇总 | 品牌宣传管理 | 品牌宣传投放与产出 | NORMAL | 一致 | 15 | 20 | id、create_user、create_time、update_user、update_time |
| brand_publicity_zone_month | 品宣-地区按月汇总 | 品牌宣传管理 | 品牌宣传投放与产出 | NORMAL | 一致 | 14 | 19 | id、create_user、create_time、update_user、update_time |
| brand_publicity_zone_year | 品宣-地区按年汇总 | 品牌宣传管理 | 品牌宣传投放与产出 | NORMAL | 一致 | 12 | 17 | id、create_user、create_time、update_user、update_time |
| brand_publicize_annual | 品牌宣传年度表 | 品牌宣传管理 | 品牌宣传投放与产出 | NORMAL | 一致 | 16 | 21 | id、create_user、create_time、update_user、update_time |
| exhibit_sell_monthly_efficiency | 展卖月度效率报表 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 19 | 25 | id、same_period_profit、create_user、create_time、update_user、update_time |
| exhibition_sale_detail_zone_month | 展卖明细-地区按月汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 14 | 19 | id、create_user、create_time、update_user、update_time |
| exhibition_sale_detail_zone_year | 展卖明细-地区按年汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 14 | 19 | id、create_user、create_time、update_user、update_time |
| exhibition_sale_head_city_month | 展卖分析-管理城市按月汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 19 | 24 | id、create_user、create_time、update_user、update_time |
| exhibition_sale_head_city_year | 展卖分析-管理城市按年汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 18 | 23 | id、create_user、create_time、update_user、update_time |
| exhibition_sale_head_zone_month | 展卖分析-地区按月汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 16 | 21 | id、create_user、create_time、update_user、update_time |
| exhibition_sale_head_zone_year | 展卖分析-地区按年汇总 | 展卖分析 | 展卖活动销售与费用 | NORMAL | 一致 | 15 | 20 | id、create_user、create_time、update_user、update_time |
| expence_details_zone_month | 费用明细-地区按月汇总 | 市场费用管理 | 市场费用项目费用明细 | NORMAL | 一致 | 11 | 16 | id、create_user、create_time、update_user、update_time |
| expence_details_zone_year | 费用明细-地区按年汇总 | 市场费用管理 | 市场费用项目费用明细 | NORMAL | 一致 | 11 | 16 | id、create_user、create_time、update_user、update_time |
| expence_progress_city_month | 费用进度-管理城市按月汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 19 | 24 | id、create_user、create_time、update_user、update_time |
| expence_progress_city_year | 费用进度-管理城市按年汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 19 | 24 | id、create_user、create_time、update_user、update_time |
| expence_progress_zone_month | 费用进度-地区按月汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 16 | 21 | id、create_user、create_time、update_user、update_time |
| expence_progress_zone_year | 费用进度-地区按年汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 16 | 21 | id、create_user、create_time、update_user、update_time |
| expence_summary_city_month | 费用汇总-管理城市按月汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 19 | 24 | id、create_user、create_time、update_user、update_time |
| expence_summary_city_year | 费用汇总-管理城市按年汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 18 | 23 | id、create_user、create_time、update_user、update_time |
| expence_summary_zone_month | 费用汇总-地区按月汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 16 | 21 | id、create_user、create_time、update_user、update_time |
| expence_summary_zone_year | 费用汇总-地区按年汇总 | 市场费用管理 | 市场费用预算执行情况 | NORMAL | 一致 | 15 | 20 | id、create_user、create_time、update_user、update_time |
| linkage_anniv_city_month | 多品联动&周年庆-管理城市按月汇总 | 多品联动与周年庆分析 | 周年庆及多品联动项目费用 | NORMAL | 一致 | 35 | 40 | id、create_user、create_time、update_user、update_time |
| linkage_anniv_city_year | 多品联动&周年庆-管理城市按年汇总 | 多品联动与周年庆分析 | 周年庆及多品联动项目费用 | NORMAL | 一致 | 35 | 40 | id、create_user、create_time、update_user、update_time |
| linkage_anniv_zone_month | 多品联动&周年庆-地区按月汇总 | 多品联动与周年庆分析 | 周年庆及多品联动项目费用 | NORMAL | 一致 | 32 | 37 | id、create_user、create_time、update_user、update_time |
| linkage_anniv_zone_year | 多品联动&周年庆-地区按年汇总 | 多品联动与周年庆分析 | 周年庆及多品联动项目费用 | NORMAL | 一致 | 32 | 37 | id、create_user、create_time、update_user、update_time |
| market_vm_analysis | 市场VM分析金额表 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 19 | 24 | id、create_user、create_time、update_user、update_time |
| market_vm_city_month | 市场VM分析-管理城市按月汇总 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 27 | 32 | id、create_user、create_time、update_user、update_time |
| market_vm_city_year | 市场VM分析-管理城市按年汇总 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 25 | 30 | id、create_user、create_time、update_user、update_time |
| market_vm_efficiency | 市场VM效率报表 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 15 | 20 | id、create_user、create_time、update_user、update_time |
| market_vm_zone_month | 市场VM分析-地区按月汇总 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 24 | 29 | id、create_user、create_time、update_user、update_time |
| market_vm_zone_year | 市场VM分析-地区按月汇总 | 市场VM管理 | 店铺视觉陈列(VM)市场投入 | NORMAL | 一致 | 22 | 27 | id、create_user、create_time、update_user、update_time |
| rival_channel_follow | 竞品渠道跟进表 | 竞品与渠道监测 | 竞品渠道结构覆盖 | NORMAL | 一致 | 31 | 35 | id、create_user、create_time、update_user |

核定结论：**34/34 一致**，无新增名、无重复建模、无字段缺失（A15／A16 断言背书）。

## 五、新面 64 表判定要点（按处置类）

**NORMAL（38）**：商品主数据（item／item_sku）、组织主数据（org_operate／org_operate_organ／org_platform_all_unit_merge／organ／sales_channel）、品牌部档案（brand_unit／brand_unit_sequence）、汇率行情（bip_bd_exchangerate，R-A44 行情面）、日历维度（weekday_holiday_date_info）、营销预算填报与目标族（market_brand_*／market_retail_*／marketing_brand_*）、项目立项族（project_*）、报价单与明细（quotation_sheet*）、任务中心（task_center_info）。

**T2（22）**：技术字典（lookup／lookup_entry／sys_standard／bsgroups，R-A40 三层：不建 L3/L4 挂靠）、规则配置（coding_rule／customize_template_module[_field]／market_target_score_weight／marketing_brand_allocation_rule／marketing_brand_exec_nature／project_allocation_rule／project_allocation_dimension／project_custom_field）、分类与科目映射（marketing_brand_category／quotation_normal_category／quotation_specialty_contrast）、关系型配置（project_related_parties／project_spare_part／quotation_spare_part，R-N14）、权限族（sid_center_power／sid_center_power_lwh_20230925／permission_center_power_after）。

**T1（3）**：market_mp_*_record_content 三表（报告 JSON 内容本体）。

**EXCLUDE（1）**：project_attachment（附件元数据，AUX-附件；与 2.3 批 cps_file/cpp_file/ssp_file/md_file 同口径）。

## 六、观察项（交 catalog-lead / QC 裁定，不在本单自行改判）

1. **沿袭面与 R-A45 的口径张力（重要）**：34 张沿袭表按 R-A45 字段面三分，多为「地区/城市/品牌维度＋销售额/费用指标列、无业务主体键与业务单号」的月度/年度汇总形态，字段面接近 T1（纯指标值＋维度组合）。本单按契约「沿袭面只做一致性核定、沿用 2.2 批 PASS 结论」**不重判**，以免与本批已 PASS 产物冲突、并避免重复建模。**建议**：由 catalog-lead 决定是否另开 E11 增量单，对这 34 表按 R-A45 复判 T1/NORMAL（若改判，影响面＝34 行定性列，不涉字段与场景句）。
2. **task_center_info 定性**：字段含任务内容、人工接收人、计划/实际完成时间与「线下任务」类型，判 NORMAL（业务工作项）；若下游认定其为通用工作流引擎表，可回炉改判（已在该行 `仲裁依据` 留观察标注）。
3. **源中文名与字段形态矛盾（R-N13 留痕，源值不改写）**：`project_spare_part`「市场营销项目配件表」、`quotation_spare_part`「报价单配件表」——字段 parts_type 枚举为品牌/地区/财年/运营组织/管理分区（组织主体维度），非实物配件；定性按字段事实（关系型配置 T2），源中文名按「保持源值」要求原样保留。
4. **`market_vm_zone_year` 中文名**：源值为「市场VM分析-地区按月汇总」而英文名与字段为 years（年度），2.2 批已在「表的作用」内留痕说明；本单沿用，中文名列不改写。
5. **S1 中文名 delta 对齐**：本批 cms 98 表**输入件表中文名 100% 有值**（98/98），S1 补全件对本片不产生取值变更；S1 落件后仅需按 E11 逐格 diff 复核（当前状态＝无 delta 待补）。

## 七、自校验结论

`审计/S2_片A_自证件_快速版.csv`：**35 条断言 PASS 35 / FAIL 0**（QC 首检后由 31 条扩至 35 条）。覆盖：行数/字段数/表集合三重对账、无空值、互斥（A5）、R-A21b 跨列同向（A6）、句式与主语白名单（A7–A9）、源值零改写（A10–A11）、V17 系统唯一且取值实名（A12）、沿袭面集合与零改写（A13–A16）、R-A45/R-A42/R-A43/R-A40 专项（A17–A20）、同族一致性（A21–A23）、BI 口径（A24）、EXCLUDE 限域（A25）、字符集（A26）、注入反例 **9 条**（A27–A35）。

### 7.1 MUL-238 首检必改项的修复对照（M1–M6）

| 必改 | 修法 | 落点 | 自证 |
|---|---|---|---|
| **M1** 两处置列无口径标记 | CSV 列名改为 `机械分类器(R-A21)` / `已废止信号(R-A19)`（口径写在列名里，裸读即自明）；并补 44 行「两处置列差异映射」 | `产物/S2_表画像_片A_cms.csv` 表头；`审计/S2_片A_两处置列差异映射.csv` | 44/44 逐行，含差异方向与终裁依据 |
| **M2** R-A19 与派生列矛盾 50 行 | 列名标「已废止」；补 50 行「源信号为何不再采信」一行一理由 | `审计/S2_片A_R-A19信号矛盾映射.csv` | 50/50 逐行，按「非业务表」/「报告数据表(T1)」两类分别给废止理由 |
| **M3** A9 恒真（违 R-2） | 改为对**全量 98 行**断言主语 ∈ {31 岗位白名单 ∪ 五类派生主体}，不再用白名单自我过滤 | `S2_片A_断言.py` A9 | 注入「产品经理」→ A9+A7 双返红（A35） |
| **M4-a** A12 声明宽于实现 | 判据由 `len(set)==1` 改为 `set == {'零售内容管理系统（cms库）'}` | 同上 A12 | 注入错系统名 → A12 返红（A32） |
| **M4-b** A21 声明宽于实现且「BI 根名一致」为事实错 | 删「BI 根名一致」半句，改为「终裁族内统一为 T1（BI 各自独立成 L4）」 | 同上 A21 | 族内改 NORMAL → A21 返红（A33） |
| **M4-c** A18 声明宽于实现 | 判据补「终裁与主表逐对相等」＋「禁 EXCLUDE」双条件 | 同上 A18 | 快照改 T1 → A18 返红（A34） |
| **M5** 注入取样偏差 | 注入由 5 条扩至 **9 条**，新增 4 条专门压测弱断言（A12/A21/A18/A9） | 同上 A32–A35 | 4/4 命中各自目标断言 |
| **M6** 判据层 17 值无词表 | 审计说明新增「一之一 判据层取值词表」章节（值→含义→终裁类→行数），并声明 L 前缀非治理分层 | 本文件「一之一」 | 17 值全覆盖，与终裁类映射自洽 |

### 7.2 修订范围声明（回应 QC 第五节的「若触及判定值请显式说明」）

**本次修订未改动任何一行判定值。** 逐格 diff 证据：以 `af1ac97` 产物为基准，新产物 98 行 × 17 列，除 2 个列头改名外，**判定值差异单元格 0**（脚本化比对，按列头映射后逐格相等）。修订面＝列头 2 处 ＋ 审计说明 ＋ 断言脚本 ＋ 新增 2 张映射件。

## 八、与存档 S2 预判的差异对账（44 行，明细见 `审计/S2_片A_差异对账.csv`）

存档预判分布：NORMAL 54／T1 34／T2 10。本站终裁与存档终裁差异 **44 行**，三类全部可解释：

| 差异类型 | 行数 | 构成 | 依据 |
|---|---|---|---|
| T1→NORMAL | 31 | 全部为**沿袭面**汇总族 | 沿袭通道（R-N1/R-A9）沿用 2.2 批 PASS 的 NORMAL；存档预判按表名/中文名报表关键词给 T1，未走 R-A45 字段面复核。**见 §六 观察项 1** |
| NORMAL→T2 | 12 | 全为新面：lookup／bsgroups／customize_template_module／project_custom_field／project_related_parties／project_spare_part／quotation_spare_part／quotation_normal_category／quotation_specialty_contrast／marketing_brand_category／marketing_brand_exec_nature／market_target_score_weight | R-A40 技术字典（lookup／bsgroups）、R-A21 规则配置（模板/权重/执行性质）、R-N14 关系型配置（相关方/拆解维度）、分类科目映射字典 |
| NORMAL→EXCLUDE | 1 | project_attachment | AUX-附件；与 2.3 批 cps_file/cpp_file/ssp_file/md_file 同口径，存档预判为 NORMAL 属漏检 |

其中存档 T1 的 34 行里 **3 行为新面报告内容本体（market_mp_*_record_content）终裁仍为 T1**（与存档一致），31 行为沿袭面改判 NORMAL。**新面 64 表中无一行「仅凭表名判 T1」**。
