# S2 表画像 片C 审计说明（2.4批·MUL-240）

- 执行席：flex-executor-2（机动席·本单临时授权 table-profile）｜交付日：2026-11-10
- 规则版本：K16@4c261fd（R-A45/R-A21/R-A39/R-A42/R-N14/R-N5）；SP@3ab0dfe；技能正本 `05_技能底稿/skills/table-profile/SKILL.md`（含「2026-11-10 规则更新」节）
- 输入基线：commit 5457afd（开工实测 `git diff --quiet 5457afd -- 输入/` 干净；xlsx md5 23469308／S2预判 md5 558a913d／S1存档 md5 825c92b6 逐件核对一致）
- 首跑冒烟硬门：**GS-06**（`04_知识/evals/黄金集/00_选材扫描与30条清单_V1.0.md` 环节3-4 快档，黄金@3236c3f）——派发令未附用例号，按调度协议§授予依据自选目标岗黄金集快档。复跑 `黄金集回归_GS06_执行脚本_重跑.py` exit=0、判卷 `黄金集回归_GS06_判卷脚本.py` 逐格 diff=0、md5 三方一致（39e3d829…），复跑后 `git checkout --` 还原，`20261104_零售表挂接测试/` 回到 committed 态零残留。**冒烟 PASS 后开工正式件**。

## 一、R-U3 批间意图复述（≤100字）

片C=mdm_db 49＋shop_ms_se 15＋U_PT_IIDS 2＋U_PT_PFR 2＋retail_pgs 2 共70表，出十列画像＋K16 处置类（R-A45 字段面重判，存档预判只作对照）；沿袭6表只核定不重判标来源；产物只进本批 产物/审计 两夹。

## 二、交付件与列义

| 件 | 说明 |
|---|---|
| `产物/S2_表画像_片C_mdm零散.csv` | 70行×17列：skill 十列在前＋处置类(R-A21)／非业务判定／判据层／排除理由／字段数／终裁处置／仲裁依据 |
| `审计/S2_片C_自证件_快速版.csv` | 20 项断言（含 8 项实跑注入反例），全部 PASS |
| `审计/S2_片C_执行脚本.py` | 可复跑（exit 0=全绿）；产物 md5=fd5a4855（复跑两次一致） |

**列义（MUL-140 先辨终裁列）**：第 11-14 列（处置类(R-A21)／非业务判定／判据层／排除理由）＝**第二批存档口径对照列**，逐字誊抄自 `参考_第二批切片_S2预判.csv`，不作终裁断言；**第 16 列「终裁处置」＝本批 K16 终裁列**，R-A21b 断言只跑该列；第 8 列「是否非业务表」＝R-A41 派生列（EXCLUDE→是，T1/T2/NORMAL→否）。第 12 列名不带 (R-A19) 尾注：R-A19 已废止（引用即返红），本列仅为存档对照值的载体。

## 三、终裁分布与改判面

- 终裁分布：NORMAL 41／T2 22／EXCLUDE 7／T1 0（本批召回面命中 0——无 STA_/REPORT/汇总 类表名，R-A45 召回器实测见 A17）。
- 与存档口径列不一致（改判留痕）15 行，逐行仲裁依据写明规则与字段证据：

| 改判 | 表 | 规则依据 |
|---|---|---|
| NORMAL→EXCLUDE | mdm_db.asn_deal_pool／_ok／_ok_his／_pro_attribute／_pro_attribute_su | R-N11 排队池技术中间态强制排除（2.3批同形态「异步单据处理信息」不立实体先例；_his 经 R-A42 diff=0 核验后随族排除——主表即技术池无 L4 可挂） |
| NORMAL→EXCLUDE | mdm_db.oth_mq_message_track | R-A43 纯投递态（status/send_time/receive_time/failure_count；object_no 为同步对象键非业务单号；零规则键零内容键） |
| NORMAL→T2 | mdm_db.oth_http_url／pro_scheme／oth_brand_dept_rel／ecommerce_pro_category_attribute／ecommerce_pro_category_attribute_value | R-A40 技术字典／R-A21 规则数据／R-N14 关系型配置（零度量字段面） |
| NORMAL→T2 | shop_ms_se.con_change_key_field | R-A21 字段定义配置（field_name/level/sort/business_type） |
| T2→NORMAL | shop_ms_se.sys_message_note | R-A43 step③ 业务单号键 biz_no（合同枚举）命中→业务流转证据 |
| EXCLUDE(存档列)→NORMAL | mdm_db.pro_barcode_sequence | R-A45 字段面：业务主体键＋业务序号分配（采纳存档终裁列 NORMAL，存档口径列 EXCLUDE 系旧判） |

## 四、沿袭 6 表核定（R-N1/R-A9·逐表一行）

| 表 | 源 | 核定结论 |
|---|---|---|
| shop_ms_se.base_dict_list | 源自2.2批 | 与2.2批终态一致（是否非业务表=是＋键值字典）；终裁 T2=R-N14 字典类挂靠；本批字段面核定一致（8字段零度量）。**注**：派生列按前批终态保留「是」（R-A21b 允许 是∧T2），不按 R-A41 机械派生覆盖前批结论 |
| shop_ms_se.im_project | 源自2.2批 | 与2.2批终态一致（业务表）；43字段项目单据面核定一致，终裁 NORMAL |
| shop_ms_se.org_organ | 源自2.2批 | 与2.2批终态一致（业务表）；16字段组织树，终裁 NORMAL |
| shop_ms_se.org_organ_region | 源自2.2批 | 与2.2批终态一致（业务表）；9字段地区维度，终裁 NORMAL |
| mdm_db.ecommerce_brand_detail_mdm_relation | 源自2.3批 | 采纳2.3批片3终裁 T2（推翻存档 NORMAL）；字段 diff=1（2.3批含 conversion_flag、本批无，源登记由 dct_客户运营部_10_242_0_106_3306 变为 商品系统部_10_250_81_87_3306），关系形态不变终裁不变 |
| mdm_db.express_company | 源自2.3批 | 与2.3批片3终裁一致 NORMAL（业务维度字典·快递公司在册先例）；字段 diff=2（conversion_flag↔tenant_no 互换，源登记变更），形态不变 |

零新名零重复建模：沿袭键集与 `审计/跨批交叉预检.json` 6 键逐一对齐（断言 A11）。

## 五、表中文名四级优先级补全（标来源）

①输入件自带 64 表（源值零改写）→②存档匹配 6 表：retail_pgs.week_org_item_dtl／week_org_staff_prac_data 取**第二批 S1 存档切片**；U_PT_IIDS/U_PT_PFR 4 表（S1 存档亦空）取**第二批 S2 存档切片**（`参考_第二批切片_S2预判.csv` 表中文名列原值）；③同表回填④语义推断**零使用、零新造名**。逐行来源标于仲裁依据尾注（`表中文名=②存档匹配…`）；补全值逐名核与本批字段面语义一致（OSI14=近14天／EX_OSI_MID=含撤柜店，陷阱1 窗口后缀核对）。

## 六、其他实测留痕

1. **所属系统解析**（§6.2 数据源权威＋跨批归一 §6.3）：mdm_db→主数据管理系统（mdm_db库）（2.3批在册名沿袭）；shop_ms_se→零售FAS公共库（shop_ms_se库）／retail_pgs→零售商品练货系统（retail_pgs库）（2.2批在册名沿袭）；U_PT_IIDS＋U_PT_PFR（同源 商品系统部_iids_1521）→**DPP智能补货系统**——基线 v2 终版 U_PT_IIDS 库在册名「DPP系统（商品系统部）」＋§6.3 归一「DPP系统→DPP智能补货系统」＋DPP_/DRS_ 前缀内容证据；V17 断言 5 组全单值（A13）。
2. **V16 跨库同构**：nc_org_orgs／nc_managing_city 双库副本字段集 5对5 全等，BI 根与判定统一（A12 注入自证）。
3. **retail_pgs 字段重复登记**：week_org_staff_prac_data 104 行=52 字段×2、week_org_item_dtl 90 行=45 字段×2（源登记重复；与 `批次范围_表级明细.json` 计数一致，字段数列按源行数 104/90 落表，去重事实在此留痕）。
4. **空字段名行**：org_organ_affiliation／pro_category_ecommerce／pro_brand_internat_size_extend 各含 1 个空字段名行（F2 所述 3 行），按源行数计入字段数，不入字段键切片（先例）。
5. **R-N5**：本批 S2 层零新建实体名；6 个补全 cn 为存档引用（引用≠新建，R-N5 边界豁免），其中 2 个含括注（存档原值保真）。
6. **R-A39/SP3**：本批零暂缓行（70 表全部定性，无 <0.45 中置信单表簇悬空）；SP3 无法判定转 S5 面为空。
7. 与 S1（MUL-235）并行口径：S1 补全件落件后按 E11 只做 delta 对齐（cn 列逐格 diff，不一致以 S1 件为准并留痕），不整表重出——本单交付评论已报待 delta 状态。
8. 白名单自证：本单改动仅 `20261110_第2.4批_跨域挂载/{产物,审计}/` 下 4 件（产物 CSV＋审计 3 件），白名单外零改动（`git status` 复核见交付评论）。
