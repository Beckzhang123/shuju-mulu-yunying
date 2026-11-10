# S2 片C 表画像·审计说明（MUL-240·第2.4批）

- **范围**：70 表＝mdm_db 49＋shop_ms_se 15＋U_PT_IIDS 2＋U_PT_PFR 2＋retail_pgs 2（仅本 5 库；cms/retail_pms 未触碰）
- **规则版本**：K16@4c261fd（R-A41 唯一入口／R-A45 报表看内容／R-A42 快照族各自成行／R-A43 消息族四步／R-A40 字典三层／R-N14 三类分流／R-N5 字符集）；SP@3ab0dfe
- **输入基线**：commit `5457afd`。开工实测 `git diff --quiet 5457afd -- 20261110_第2.4批_跨域挂载/输入/` → **exit 0**（基线一致，无竞态）
- **产物**：`产物/S2_表画像_片C_mdm零散.csv`（70 行 × 17 列，md5 `4744f36b`）
- **自证**：`审计/S2_片C_自证件_快速版.csv`（20 断言，PASS 20／FAIL 0，含 8 项注入反例）
- **脚本**：`审计/S2_片C_执行脚本.py`（可独立复跑，exit 0＝全绿）

## 一、数据面实测与对账

| 项 | 实测 | 对账基准 | 结论 |
|---|---|---|---|
| 表数 | 70（(库,表) 精确去重） | 派发单 70；`批次范围_表级明细.json` 70 | 一致 |
| 字段行 | 1,283（624+274+131+60+194） | 输入件 1,283；明细 json 1,283 | 一致 |
| 表中文名来源 | ①输入件 64＋②存档匹配 6 | 四级优先级；③④零使用，零新造名 | 一致 |
| 存档命中 | 70/70 | `参考_第二批切片_S2预判.csv` | 一致 |

**同名跨库两对**：`nc_org_orgs`、`nc_managing_city` 在 mdm_db 与 shop_ms_se 各出现一次，按物理表口径（表名+库名）各占一行，未合并。实测两对字段集均 **5/5 逐字全等**（同构对），BI 根名与判定已统一（断言 A12／V16）。

**字段行重复登记（源数据事实，非本批引入）**：`retail_pgs.week_org_staff_prac_data` 源登记 104 行＝52 字段×2、`week_org_item_dtl` 90 行＝45 字段×2。已按源原值计入字段数（1,283 口径与输入件逐行对账一致），并在此留痕；去重后有效字段为 52／45。这两张表的表中文名与字段集均取自第二批 S1 存档切片。

## 二、终裁分布与跨列一致性

| 终裁处置 | 行数 | 是否非业务表=是 | BI=无（技术实现表） |
|---|---|---|---|
| NORMAL | 41 | 0 | 0 |
| T2 | 22 | 0 | 0 |
| EXCLUDE | 7 | 7 | 7 |
| **合计** | **70** | **7** | **7** |

- 互斥硬规则（skill §8.3）：`是否非业务表=是` ⇔ `所属BI业务项=无（技术实现表）`，双向 **违例 0**。
- R-A21b 跨列同向：`是 ⟹ 终裁∈{T1,T2,EXCLUDE}` 违例 **0**；`否 ⟹ 终裁≠EXCLUDE` 违例 **0**。
- **本批 T1＝0**。全 70 表经 R-A45 召回器扫描，表名/中文名命中报表关键词的为 **0 张**，故无候选进入 T1 字段面三分；`tbl_commodity_query_extend`（商品查询宽表）与 `week_org_*`（周粒度明细）虽有聚合外观，但字段面含业务主体键与可归属业务事项的度量，按 R-A45 落 NORMAL。
- **列义（MUL-140）**：第 11–14 列（`处置类(R-A21)`／`非业务判定`／`判据层`／`排除理由`）为**第二批存档口径对照列，不作终裁断言**；第 16 列 `终裁处置` 是本批 K16 终裁列。二者不一致的 15 行均已在 `仲裁依据` 写明改判依据（断言 A18）。

## 三、沿袭 6 表核定（R-N1/R-A9：只核定不重判，逐表一行）

| # | 键 | 源自 | 前批终裁 | 本批核定 | 字段 diff |
|---|---|---|---|---|---|
| 1 | `shop_ms_se.base_dict_list` | 2.2 批 | T2 | **T2**（不变） | 8 字段；键值三件套 `dict_code+field_name+field_value`，零度量，R-N14 字典类挂靠。派生列按 R-A41 更正：2.2 批写作「是」系二分口径残留，本批为「否」；BI 由「无（技术实现表）」更正为「基础字典关联」以满足互斥硬规则 |
| 2 | `shop_ms_se.im_project` | 2.2 批 | NORMAL | **NORMAL**（不变） | 43 字段；项目编码/店铺/商场/开业与道具到货日期族，字段面无变化 |
| 3 | `shop_ms_se.org_organ` | 2.2 批 | NORMAL | **NORMAL**（不变） | 16 字段；组织树（parent/level/path/valid_flag），字段面无变化 |
| 4 | `shop_ms_se.org_organ_region` | 2.2 批 | NORMAL | **NORMAL**（不变） | 9 字段；地区维度（region_no/code/name/status），字段面无变化 |
| 5 | `mdm_db.ecommerce_brand_detail_mdm_relation` | 2.3 批 | T2 | **T2**（不变） | 2.3 批 11 字段含 `conversion_flag`，本批 10 字段无；数据源由 `dct_客户运营部_10_242_0_106_3306` 变更为 `商品系统部_10_250_81_87_3306`。关系形态不变，终裁不变 |
| 6 | `mdm_db.express_company` | 2.3 批 | NORMAL | **NORMAL**（不变） | 2.3 批含 `conversion_flag` 无 `tenant_no`，本批相反（源登记变更）；维度字典形态不变，终裁不变 |

沿袭面**零新名、零重复建模**：6 表键集与 `审计/跨批交叉预检.json` 的 `2.2`（4 键）＋`2.3`（2 键）**6/6 全等**（断言 A11）。

## 四、与存档口径不一致的 15 行（改判留痕）

存档口径＝`参考_第二批切片_S2预判.csv` 的 `处置类(R-A21)` 列，属 K16 前旧判。逐行改判依据已写入产物 `仲裁依据` 列。

| 键 | 存档 | 本批 K16 | 改判根因 |
|---|---|---|---|
| mdm_db.asn_deal_pool | NORMAL | EXCLUDE | R-N11 技术中间态强制排除：排队池/异步任务，零业务主体零度量 |
| mdm_db.asn_deal_pool_ok | NORMAL | EXCLUDE | 同上，且与主池字段集 19/19 逐字全等（完成态分区） |
| mdm_db.asn_deal_pool_ok_his | NORMAL | EXCLUDE | 主表即技术池，R-A42「挂主表同一 L4」无 L4 可挂，回落 EXCLUDE |
| mdm_db.asn_deal_pool_pro_attribute | NORMAL | EXCLUDE | 排队池附属扩展（外键+属性编号，零度量） |
| mdm_db.asn_deal_pool_pro_attribute_su | NORMAL | EXCLUDE | 附属完成态，与上表字段集 9/9 逐字全等 |
| mdm_db.oth_mq_message_track | NORMAL | EXCLUDE | R-A43 四步：表中含投递态字段且零规则键、无业务单号键、零投放内容 → 纯投递态 |
| mdm_db.oth_http_url | NORMAL | T2 | R-A21 T2「配置」：地址簿 `url_no+url_name+status`，零业务主体零度量 |
| mdm_db.oth_brand_dept_rel | NORMAL | T2 | R-N14 关系型配置 → 按 R-A21 落 T2 挂靠（存档 NORMAL 为旧判） |
| mdm_db.pro_scheme | NORMAL | T2 | 编码生成规则定义（取位/截长），不可实例化 |
| mdm_db.ecommerce_pro_category_attribute | NORMAL | T2 | 类别↔属性关系配置 + 必填校验规则 |
| mdm_db.ecommerce_pro_category_attribute_value | NORMAL | T2 | 类别↔属性↔属性值三级关系配置，零度量 |
| mdm_db.ecommerce_brand_detail_mdm_relation | NORMAL | T2 | 沿袭 2.3 批片3 终裁 T2（存档列 NORMAL 系 2.3 前旧判） |
| mdm_db.pro_barcode_sequence | EXCLUDE | **NORMAL** | 反向改判：存档「处置类=EXCLUDE 而终裁=NORMAL」自相矛盾；字段含 `sequence_type` 业务序号类型与货号/年份/季节/款号分配记录，R-A45 字段面含主体键+业务序号分配 → NORMAL（与 `oth_sequence` 纯发号器区分） |
| shop_ms_se.con_change_key_field | NORMAL | T2 | 字段树展示规则配置（`field_name/level/sort`），零度量零实例 |
| shop_ms_se.sys_message_note | T2 | **NORMAL** | R-A43 四步：业务单号键 `biz_no`（合同业务枚举）命中 → 业务流转证据，非纯投递态 |

**一处与派发/存档判读的分歧主动上报**：`mdm_db.org_organ_affiliation` 存档判 T2（依据中文名含「配置表」）。本席按 R-A21 判 **T2 不变**（未翻转），但理由取字段面（`organ_type_no+organ_type_name+status` 为系统本部登记簿）而非中文名——R-A45 同源原则「名字只作召回」。该行已按此写依据，若 QC 认为应改判 NORMAL（本部为管理架构业务维度），请以字段面复核裁定，本席接受回炉。

## 五、R-A42／R-A43／R-A40 适用面逐条交代

- **R-A42 快照族**：本片命中年份类后缀的仅 `asn_deal_pool_ok_his`（主表为技术池 → EXCLUDE，见上）与 `org_organ_normal_dif_his`（主表 `org_organ_normal_dif` 为业务差异台账 → **各自成行、挂主表同一 L4，标「时点副本」，不判 EXCLUDE**）。族内 diff 留痕：`_his` 较主表 **多 2 列**（`country_organ_polyline`／`mdm_polyline` 边界坐标）、少 0 列，diff≠0。
- **R-A43 消息族**：触发面 2 张（`oth_mq_message_track`／`sys_message_note`），四步分别落 EXCLUDE／NORMAL，见上表。
- **R-A40 字典三层**：T2 挂靠 22 行中技术字典 4 张（`cdc_sys_code_base`／`oth_sys_code_base`／`mdm_sys_code_base`／`base_dict`），一律不建 L3、不建独立 L4；业务维度字典（属性/类目/尺码/城市/组织/国家等）判 NORMAL 可作 L4 候选。
- **R-N14 三类分流**：关系型配置 5 张（`oth_brand_dept_rel` 等双外键+审计零度量）按 R-A7 保留 L4，属性不足 8 也不降级；单表单例（如 `org_tenant`）准入条件另见 S4。

## 六、自证 20 断言（PASS 20／FAIL 0）

| ID | 断言 | 结果 |
|---|---|---|
| A1 | 行数对账 70＝70（mdm49+shop15+零散6） | PASS |
| A2 | 字段行对账 Σ=1,283 | PASS |
| A3 | 17 列零空值 | PASS（空格 0） |
| A4 | 互斥：是 ⇔ BI=无（技术实现表） | PASS（违例 0，含注入反例） |
| A5 | R-A21b-1：是 ⟹ 终裁∈{T1,T2,EXCLUDE} | PASS（是∧NORMAL＝0，含注入） |
| A6 | R-A21b-2：否 ⟹ 终裁≠EXCLUDE | PASS（含注入） |
| A7 | 终裁列辨明（MUL-140）：终裁∈四分类 | PASS（含注入） |
| A8 | 主语合规：∈五类∪白名单31 | PASS（含注入「业务人员」返红） |
| A9 | 句式模板 X 在 Y 场景下 Z，用于 W | PASS（含注入） |
| A10 | 沿袭 6 表终裁＝前批终态 | PASS（6/6） |
| A11 | 沿袭零新名：键集＝跨批交叉预检 6/6 | PASS |
| A12 | V16 跨库同构逐对统一（2 对） | PASS（字段集各 1 种＋BI 根/判定统一） |
| A13 | V17 同库同源系统唯一 | PASS（5 组单值） |
| A14 | 字段数＝批次范围_表级明细.json 逐表 | PASS（违例 0） |
| A15 | 表中文名四级优先级零造值 | PASS（①64＋②6，③④零使用） |
| A16 | EXCLUDE 行仲裁依据含排除依据 | PASS（7 行） |
| A17 | R-A45 表名只作召回＋T1 行须带字段面依据 | PASS（召回命中 0，T1＝0，假行注入被抓出） |
| A18 | 终裁≠存档口径行须写明改判依据 | PASS（15 行，缺留痕 0） |
| A19 | R-N5 字符集执行面 | PASS（本批零新建实体名；补全 cn 为存档引用豁免） |
| A20 | 产物回读逐格相等 | PASS（70×17，含篡改注入自证） |

断言实现见 `审计/S2_片C_执行脚本.py`，可用 `python3 审计/S2_片C_执行脚本.py` 独立复跑（口径：openpyxl 逐行读输入件；(库,表) 元组去重）。

## 七、边界与移交

- **仅本 70 表**：cms（片A／片B 面）、retail_pms 未触碰；沿袭 6 表未新建名、未重复建模。
- **下游提示**：`是否非业务表=是` 仅 7 行（全为 EXCLUDE），可直接过滤；其余 63 行进挂载匹配。BI 业务项 61 个 distinct 名称供 S3/S4 作 L4 候选锚点（业务项 ≠ 逻辑实体，禁画等号）。
- **待 QC 复核项**：第四节末条的 `org_organ_affiliation`（T2 依据取字段面而非中文名）为唯一主动上报的口径分歧点。
