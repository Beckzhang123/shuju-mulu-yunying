# S2 片B·retail_pms 56 表表画像 审计说明（MUL-239）

**交付件**：`产物/S2_表画像_片B_pms.csv`（56 行 × 17 列，md5 `0907f686087ab801dfef04b6cc21420c`）
**输入基线**：commit `5457afd`；开工校验 `git diff --quiet 5457afd -- 20261110_第2.4批_跨域挂载/输入/` → **rc=0**
（输入件逐件 md5：xlsx `23469308`、S2 预判 `558a913d`、S1 存档 `825c92b6`，与派发单一致）
**规则版本**：K16@4c261fd（R-A41／R-A45／R-A40／R-A42／R-A43／R-N14／R-N5）；SP@3ab0dfe
**执行**：`审计/S2_片B_执行脚本.py`（可复跑、幂等，复跑 md5 不变）＋ `审计/S2_片B_判定表.py`（56 表逐表判定规格）

---

## 一、范围与实测事实（可复跑）

| 项 | 实测 | 对账 |
|---|---|---|
| 表数 | 56（retail_pms 单库，全为全新面） | 输入件 (库,表) 精确切片，差集 `[]`（A3） |
| 字段行 | 891 | Σ字段数＝891（A2） |
| 数据源 | 56 行同一数据源 `商品系统部_10_250_81_113_3306` | 源值零改写（A15） |
| 沿袭面 | **0** | 跨批交叉预检.json 的 `2.2`／`2.3` 两段均无 retail_pms 键 |

**所属系统口径**：数据源名 `商品系统部_10_250_81_113_3306` 是「部门＋IP:端口」机器别名，本身无系统语义；
取**在册友好名**＝`20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv` 行 438
（`retail_pms.brand_unit`，同一数据源）在册值 **`零售商品管理系统（PMS）`**，不新造系统名；
56 行单值（A16，V17）。证据指针在 `执行脚本.py` 的 `SYS` 常量注释内。

---

## 二、终裁分布与存档口径差异

| 终裁处置 | 本片 | 存档预判 | 说明 |
|---|---|---|---|
| NORMAL | 17 | 34 | 存档把配置/字典类大量判 NORMAL，见 §三 |
| T2 | 35 | 21 | R-A21 规则/配置/字典定性入口 |
| T1 | 0 | 1 | `ini_sample_comment` 按 R-A45 改 NORMAL |
| EXCLUDE | 4 | 0 | 异步队列池族（2026-11-10 技术中间态强制排除） |
| 合计 | **56** | 56 | |

**逐行差异留痕**：`审计/S2_片B_差异对账.csv`（56 行；终裁变化 25 行、非业务判定变化 29 行，各带变化归因）。
**存档两列只作对账不作判据**：`处置类(R-A21)`／`非业务判定(R-A19)` 两列存第二批存档预判值（召回与对账用），
**终裁列＝`终裁处置`**（MUL-140 列义教训：取错列即误判对照基准）。本片存档口径与终裁不同 25 行，已逐行归因。

---

## 三、判定口径要点（逐条对应字段证据）

1. **R-A41 唯一入口**：定性只走 `EXCLUDE→T1→T2→NORMAL`；`是否非业务表` 为派生列
   （EXCLUDE→是＋BI=无；T1/T2/NORMAL→否＋BI 出值）。故本片 `是否非业务表=是` 仅 4 行且全为 EXCLUDE（A6/A7/A8）。
2. **R-A45 报表识别看内容**：`ini_sample_comment`（中文名「商品评价报表」）字段面为
   订货会编码＋样品＋评价人＋评价长文的明细，无指标值与维度聚合 → **NORMAL**，不按名判 T1。
   中文名与字段面不符属源值陷阱 2，**表中文名按源值保留零改写**，留痕于该行仲裁依据。
3. **R-A40 字典三层**：技术字典（`code+name+order_no` 三件套、零度量、零业务主体）→ T2 挂靠，
   本片 9 张（lookup／lookup_entry／lookup_pms／lookup_entry_pms／lookup_rel 父表族、lookup_pms_brand、
   lookup_entry_pms_brand、organ_type、item_attribute、ini_material_set）；业务维度字典（颜色／节假日，
   有独立业务属性、可作分析维度）→ NORMAL 2 张（`color_group`、`bs_holidays_set`）。
4. **R-N14 三类分流**：关系型配置（零度量＋双外键＋审计）→ 10 张判 T2 并保留实体资格
   （`lookup_rel`／`category_brand_unit`／`item_maker_rel`／`color_group_rel`／`recommend_dtl`／
   `recommend_zone_info`／`zone_info_label`／`bs_brand_zone_sort_set`／`category_size_relationship`／
   `api_app_url_relation`）；`item_access` 因含 `qty` 用量度量**不满足零度量** → NORMAL（不是关系型配置）。
5. **2026-11-10 技术中间态强制排除**：`asn_deal_pool`／`un_asn_deal_pool`／`asn_deal_pool_extension`／
   `un_asn_deal_pool_extension` 4 张异步队列池表，字段全为 `queue_status/exec_status/failure_count/
   failure_reason/exec_milli/alarm_flag` 投递链路控制位，`transfer_qty`／`exp_transfer_qty` 源注「已作废」，
   无有效业务度量 → **EXCLUDE**（不因有 `bill_no` 就判业务表；单据本体在各目标系统在册，排除不丢业务语义）。
   族内两组字段集逐字全等（21/21、14/14，diff 0），同族同判（A22）。
6. **R-A43 消息族四步**：`bs_message_send_set` 命中消息族，但**无投递态字段**、含规则定义键
   （`message_type/im_config_id/business_code/online_date`）→ 命中第②步 **T2**，不判 EXCLUDE。
7. **R-A42 快照族**：本库 56 表名无一命中 `_his/_snap/_history/_backup/_bk\d{6,8}/_\d{8}` → 本片 0 例。
8. **陷阱 5/6 防御（字段族惯性、单字段小表）**：逐表过字段清单，不按族前缀外推。
   反例：存档把 `item_access` 判 T2（按「关系设置表」名），字段面 `qty` 用量度量证伪 → NORMAL；
   存档把 `sample_mixtureratio` 判 T2（按中文名「设置」），字段面订货会＋样品＋尺码＋数量证伪 → NORMAL。

---

## 四、V16 跨库同构逐对统一（与并行片A cms 对齐）

本批 retail_pms 与 cms 同名的 6 张中，**5 对字段集逐字全等**（同构对）：

| 表 | 字段集 | 片A(cms) BI 根名 | 本片 BI 根名 | 是否非业务表 |
|---|---|---|---|---|
| `item` | 75/75 diff 0 | 商品基础信息 | 商品基础信息 | 否 / 否 |
| `item_sku` | 18/18 diff 0 | 商品SKU信息（尺码与条码） | 同 | 否 / 否 |
| `lookup` | 11/11 diff 0 | 数据字典（码表） | 同 | 否 / 否 |
| `lookup_entry` | 18/18 diff 0 | 数据字典项 | 同 | 否 / 否 |
| `organ` | 24/24 diff 0 | 管理城市与经营城市组织关系 | 同 | 否 / 否 |

第 6 张 `coding_rule` 与 cms 版 **diff=2**（本表多 `create_user/update_user`），**非同构对**，
按同族变体归并 BI 根名「单据编号规则」但各自成行（A17/A18 已断言）。
（角色：片A 产物于本片开工前落件，本片按其已交付值对齐，不代改片A。）

---

## 五、断言与注入反例

`审计/S2_片B_自证件_快速版.csv`：**23 项实质断言 ＋ 16 项注入反例 ＝ 39 项，FAIL 0**。
每项注入均使目标断言返红（I10 初版仅使 A11 返红，已把 A12 改为**独立硬编码 31 岗位白名单正本** `CANON31`
——防止白名单被误扩充后 A11 静默放行；修正后 A11/A12 双返红）。

自校验覆盖（摘）：行数/字段行/表集合对账（A1-A3）、17 列非空与排除理由互斥（A4-A5）、
互斥与 R-A21b 双向（A6-A8）、四分类合计（A9）、句式与主语五类/31 白名单/模糊主语（A10-A13）、
中文名与数据源零改写（A14-A15）、同库同源系统单值 V17（A16）、V16 同构逐对（A17）、
变体字段 diff 留痕（A18）、R-A45（A19）、U+FFFD（A20）、S1 并行 delta（A21）、
队列池族统一（A22）、存档列与终裁列口径分离（A23）。

**S1 并行 delta 对齐**：S1（MUL-235）件已落件，取 `产物/S1_注释补全.csv` retail_pms 段
表级中文名与本片逐格比对，**56/56 一致、delta 0**（A21）；输入件 retail_pms 表中文名 56/56 非空，
故本片取值序第①级（源值）即达成，无需回落第②级存档切片。

---

## 六、未决/观察项（交下游与质检）

1. **`item_attribute` 定性边界**：判 T2（属性定义＝元数据字典）而非 NORMAL（业务维度字典）。
   依据：字段含 `is_null/input_type/attribute_pool_no` 等录入约束控制位，不承载商品事实，
   与 `item_u010101/2/5`（属性取值实例，NORMAL）形成「定义 T2／实例 NORMAL」的清晰分工。
   若质检认为属性池应同 2.3 批 `pro_attribute_pool`（NORMAL）口径，改判仅需一条规格变更，不影响其他 55 行。
2. **`bs_certificate_expire_set` 定性边界**：判 T2（推送证书与描述文件运维配置）。
   依据：字段 `identifiers＋profiles（描述文件）＋apply/expire/remind_date` 为 APP 推送证书运维要素，
   无商品/授权主体键；若后续证实其承载品牌授权证照档案，应改 NORMAL。
3. **`sample_info_model`（样品模板）** 判 NORMAL：字段不含文件大小/OSS 桶/分片标志等附件技术要素，
   不落 2.3 批 `cps_file` 附件族 EXCLUDE 口径；其 `model_path` 为业务模板引用路径。
4. **存档差异 25 行**均为口径升级（R-A41 入口 + R-A45 + 技术中间态排除），非源数据变化；
   逐行归因见 `审计/S2_片B_差异对账.csv`，qc 可独立复算。
