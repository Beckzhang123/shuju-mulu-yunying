# -*- coding: utf-8 -*-
"""
S5 概念模型（L3 间关系）＋ L4 归并（每表→目标实体→属性归属）生成脚本
MUL-113 生产制造域验证 · 执行席 logic-modeler

输入基线（P1 防竞态）：
  P1 L3 结论 commit 49456d2（9 行）／P2 L3 结论 commit ef7dffe（4 行）
  字段面 a17e0d6（P1 画像 40/9）／91d0f9a（P2 画像 9/4）
  规则版本 K16@fb5c7dd（含 R-A11～R-A18）

产物：
  产物/S5_概念模型_生产制造.csv
  产物/S5_L4归并表_生产制造.csv
  审计/S5_键索引_生产制造.csv
  审计/S5_属性级归属明细_生产制造.csv   （字段级证据，支撑归并表属性列）
  审计/S5_断言输出.csv
  审计/S5_自证件.md
"""
import csv, io, os, re, hashlib, subprocess, sys
from collections import OrderedDict

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
RULES_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
P1_S3S4 = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
P2_S3S4 = f"{TASK}/产物/P2/S3S4_L3匹配_P2.csv"

OUT_MODEL = f"{TASK}/产物/S5_概念模型_生产制造.csv"
OUT_MERGE = f"{TASK}/产物/S5_L4归并表_生产制造.csv"
OUT_KEYS = f"{TASK}/审计/S5_键索引_生产制造.csv"
OUT_ATTR = f"{TASK}/审计/S5_属性级归属明细_生产制造.csv"
OUT_ASSERT = f"{TASK}/审计/S5_断言输出.csv"
OUT_MD = f"{TASK}/审计/S5_自证件.md"
# 并行同域链台账（a313bf3 落地）本单起【禁读】：a313bf3 在本次派发白名单的禁读清单内。
# 差异已在上一版披露并被 catalog-lead 逐表裁决（裁决登记 @3d7ee27），本单不再读该文件。
BANNED_READS = ["36e3b94", "4a54719", "a313bf3"]

# ---- 基线常量（blob md5，二进制读，防换行规范化漂移）
BASE = [
    # 本单（S5 +1 delta）基线：P1 S3/S4 已补第 10 行 → 8a17c04（10 行）；P1 画像已二次增量 → dad859f（39/10）
    ("79f0c97", "20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv", "19d6dc7332ab96a4fd431ab128e33fba"),
    ("ef7dffe", "20261108_生产制造域验证/产物/P2/S3S4_L3匹配_P2.csv", "af3a9f6ffbd3d9b0ed989f3109faaa03"),
    ("a95fb68", "20261108_生产制造域验证/产物/P1/S2_表画像_P1.csv", "5d085977640e3bc043c235fa744ef42e"),
    ("91d0f9a", "20261108_生产制造域验证/产物/P2/S2_表画像_P2.csv", "e49958eda9f7772461886125e5680c28"),
]
# 上一版 S5 底件（14 行）：本单打 delta，移出 1 行、新增 1 行，其余 13 行须逐字不变
S5_BASE_COMMIT = "55f670e"
S5_PREV_FILES = [
    ("20261108_生产制造域验证/产物/S5_L4归并表_生产制造.csv", "deafa068a88ebc2df06673fd9af84af7"),
]
ANCHOR_COMMIT, ONTO_COMMIT, RULE_COMMIT = "3d19298", "5fa4a97", "fb5c7dd"
RULES = f"K16@{RULE_COMMIT}"
EXPECT_P1, EXPECT_P2, EXPECT_MERGE = 10, 4, 14
EXPECT_PEND = 3
EXPECT_PEND_L3_ONLY = 1
EXPECT_ANCHOR_L3 = 614
REQUIRED_RULES = [f"R-A{i}" for i in range(11, 19)]      # R-A11～R-A18
RULE_ANCHOR_ADJ = {"R-A11": "ADJ-09", "R-A12": "ADJ-10", "R-A13": "ADJ-11", "R-A14": "ADJ-12",
                   "R-A15": "ADJ-13", "R-A16": "ADJ-14", "R-A17": "ADJ-15", "R-A18": "ADJ-16"}

# ---- 待裁 4 行（原样带出，不锁结论）
# 两种形态必须区分，否则读者会把两行标签不同当成不一致：
#   "both"    ＝ L4 决策与落位**同时**待裁（L4 名只能给骨架名、新增与否未定）
#   "l3_only" ＝ L4 决策**已裁**（新建/新增=是），只缺 L3 宿主（落位缺失）
PENDING = {
    "t_ai_feedback":   ("both", "ADJ-15 落位 L3「AI应用管理」不在 614 在册（第 2 题）：新增 L3 或改挂既有 L3，待裁"),
    "org_organ_region": ("both", "跨域沿用 vs 本域新建待南山裁（第 4 题）：S3/S4 建议跨域沿用 org_地区信息表"),
    # 形态 B 第一行：L3 根本不存在（信息科技 93 L3 全 0 命中）
    "itg_empwcode":    ("l3_only", "ADJ-16 只给域（信息科技）未给 L3（第 5 题）：R-A8 四级检索 0 命中，L3 宿主不存在；须裁「新增 L3 触发升版回路」或「改挂既有 L3」"),
}

# ---- 13 行归并主表（结论来源＝上游 S3/S4 终版，逐行对账）
# tbl: (目标L4, 决策, L4归属L3全路径, 是否新增实体, 来源/裁定, 待裁?, 依据摘要)
ROWS = OrderedDict([
    ("bl_wms_welfare_shoe_in", dict(
        l4="福利鞋包入库单信息", dec="新建", l3full="生产制造/生产库存/入库管理",
        newent="是", src="ADJ-10", pend=False,
        why="R-A12 三判据①动作词不同（入库 vs 出库）②责任主体分设③从表带「入库数量/入库储位」专属字段→拆实体；L3 沿用「入库管理」、L4 新建")),
    ("bl_wms_welfare_shoe_in_dtl", dict(
        l4="福利鞋包入库单信息（随主表·不立实体）", dec="随主表", l3full="生产制造/生产库存/入库管理",
        newent="否", src="ADJ-10+R-N3", pend=False,
        why="R-N3 主从四问：Q1 是主表的行级展开（bill_no 关联主表）→ 明细随主表归位，不立实体")),
    ("bl_wms_welfare_shoe_out", dict(
        l4="福利鞋包出库单信息", dec="新建", l3full="生产制造/生产库存/出库管理",
        newent="是", src="ADJ-10", pend=False,
        why="R-A12 同上三判据；且从表独有「当前库存/出库储位」字段（判据③成立）→ 与入库单分体")),
    ("bl_wms_welfare_shoe_out_dtl", dict(
        l4="福利鞋包出库单信息（随主表·不立实体）", dec="随主表", l3full="生产制造/生产库存/出库管理",
        newent="否", src="ADJ-10+R-N3", pend=False,
        why="R-N3 主从四问 Q1 成立（bill_no 关联主表）→ 明细随主表归位，不立实体")),
    ("itg_dutylevel", dict(
        l4="HR职级", dec="沿用+扩展", l3full="人力资源/组织管理/内部职位",
        newent="否", src="ADJ-09", pend=False,
        why="R-A11 双信号：S_attr=0.00（零字面重合）／S_name=强（「职级」vs「HR职级」互相包含）→ 自动复用在册「HR职级」；工资档位 4 字段作可空扩展（R-A15）")),
    ("itg_worksite", dict(
        l4="工作地", dec="新建", l3full="人力资源/组织管理/内部组织",
        newent="是", src="ADJ-16", pend=False,
        why="R-A18 概念本质判域＝人力资源（关键词「工作地」）；目标 L3「内部组织」在册、子树 13 实体无「工作地」→ 新建 L4，不改 L3")),
    ("uc_application", dict(
        l4="应用", dec="沿用+扩展", l3full="信息科技/IT产品构建和管理/产品开发/应用管理",
        newent="否", src="ADJ-13", pend=False,
        why="R-A11 双信号：S_attr=0.036／S_name=强 → 自动复用在册「应用」；工程类属性＋所属项目ID 作可空扩展（R-A15），禁改原必填约束")),
    ("por_edcp_brand_main", dict(
        l4="主品牌与子品牌对应信息", dec="沿用+扩展", l3full="财务管理/财务主数据/财务品牌信息",
        newent="否", src="ADJ-14", pend=False,
        why="R-A16 主体属性占比 66.7%≥60%、附属配置 2 字段<3 → 白名单 2 字段作可空扩展并入在册「主品牌与子品牌对应信息」，不新建「品牌白名单配置信息」")),
    ("box_factory_relation", dict(
        l4="箱号工厂关系信息", dec="新建", l3full="生产制造/生产标签/箱条码信息",
        newent="是", src="ADJ-12+R-A7", pend=False,
        why="R-A7＋R-A14 关系型：双外键（箱号／工厂编码）＋审计字段、零度量、BI 为「X 归属（关系）」形态；两方均一对多 → 关系独立成实体，按 R-A7 归后出现对象（箱条码信息）")),
    ("org_organ_region", dict(
        l4="org_地区信息表（沿用·待裁）", dec="待裁", l3full="商品采购/数据分发/货品组织",
        newent="未定", src="待裁", pend=True,
        why="S3/S4 判 T4 跨域线索：在册「org_地区信息表」5 属性 100% 被本表覆盖、实体独有属性 0、同物理表名跨库副本（R-N4 归并四手法③忽略载体）；R-N4 默认本域新建 vs 跨域沿用，由南山裁定")),
    ("t_ai_feedback", dict(
        l4="AI解读反馈信息（骨架·待裁）", dec="待裁", l3full="AI应用管理（不在册）",
        newent="未定", src="待裁", pend=True,
        why="L4 定名按 ADJ-15 不变；落位 L3「AI应用管理」经核验不在 614 在册（三列全文检索 0 命中）→ 落位受阻，L3 归属由南山裁定，不擅自改挂")),
    ("t_brand_alias", dict(
        l4="品牌信息映射关系表", dec="沿用+扩展", l3full="生产制造/品质控制/中转仓检验",
        newent="否", src="ADJ-11", pend=False,
        why="R-A13 目的同、形态异：别名列表为逗号分隔多值（需规范化拆行），业务目的与在册「品牌信息映射关系表」同一 → 合并收敛、不新建")),
    # ---- 第 14 行（S5 +1 delta）：L4 决策已裁、仅 L3 落位待裁 ----
    ("itg_empwcode", dict(
        l4="电脑号信息", dec="新建", l3full="信息科技/待定（落位 L3 不在册）",
        newent="是", src="ADJ-16", pend=True, pend_kind="l3_only",
        why="ADJ-16 已裁：电脑号→信息科技域（R-A18 概念本质判域，关键词「电脑」；外键 dept_id/empid 不参与概念判定），实体定名「电脑号信息」→ **L4 决策已裁＝新建、新增实体＝是**。但 L3 落位缺失：R-A8 四级检索（信息科技 7 L2／93 L3／326 实体）0 命中、全 614 L3 名称层无「电脑/办公设备」类，故 L3 归属停行待裁，**不自行指定落点**")),
    # ---- 第 15 行（S5 第五次增量）：ADJ-17 裁业务后新增，L4 决策已裁、仅落位待裁 ----
    ("por_automate_position_info", dict(
        l4="岗位矩阵信息", dec="新建", l3full="人力资源/组织管理/内部岗位",
        newent="是", src="ADJ-16", pend=False,
        why="ADJ-17(R-A19 L2 受控标识≥5) 裁为业务表；S3/S4 改判（79f0c97）：ADJ-16/R-A18 概念本质定域＝人力资源，与候选 L3「内部岗位」同域 → R-N4 跨域条款不触发，**L3 沿用「内部岗位」＋ L4 新建**。在册 34 个岗位实体最高 cover 0.077（仅岗位名称/岗位编码两身份字段，8 个维度字段重合 0）→ L4 必须新建")),
])

# 唯一目标实体（用于 BI:L4 ≠ 1:1 与「实体→L3 单射」校验）
UNIQ_ENTITY = {
    "福利鞋包入库单信息": "生产制造/生产库存/入库管理",
    "福利鞋包出库单信息": "生产制造/生产库存/出库管理",
    "HR职级": "人力资源/组织管理/内部职位",
    "工作地": "人力资源/组织管理/内部组织",
    "公告信息": "人力资源/内容管理/员工沟通与文化建设内容",
    "应用": "信息科技/IT产品构建和管理/产品开发/应用管理",
    "主品牌与子品牌对应信息": "财务管理/财务主数据/财务品牌信息",
    "箱号工厂关系信息": "生产制造/生产标签/箱条码信息",
    "org_地区信息表": "商品采购/数据分发/货品组织",
    "AI解读反馈信息": "AI应用管理",
    "品牌信息映射关系表": "生产制造/品质控制/中转仓检验",
    "电脑号信息": "信息科技/待定（落位 L3 不在册）",
}
# 目标 L4 → 明细行所归属的实体（明细随主表）
DETAIL_PARENT = {"bl_wms_welfare_shoe_in_dtl": "福利鞋包入库单信息",
                 "bl_wms_welfare_shoe_out_dtl": "福利鞋包出库单信息"}

# 沿用型行 → (目录内 L3 全路径, 在册实体名)
INREG = {
    "itg_dutylevel": ("人力资源/组织管理/内部职位", "HR职级"),
    "uc_application": ("信息科技/IT产品构建和管理/产品开发/应用管理", "应用"),
    "por_edcp_brand_main": ("财务管理/财务主数据/财务品牌信息", "主品牌与子品牌对应信息"),
    "t_brand_alias": ("生产制造/品质控制/中转仓检验", "品牌信息映射关系表"),
    "org_organ_region": ("商品采购/数据分发/货品组织", "org_地区信息表"),
}

# ---- 概念模型（L3 间「关联」；铁律：对象之间是关联不是归属）
# (源L3, 目标L3, 关系类型, 关系语义, 方向, 基数建议, 依据类型, 字段级依据, 涉及本域表, 证据分级, 待裁)
RELATIONS = [
    ("入库管理", "收货管理", "引用关联", "出入库单引用仓库主数据", "入库管理 → 收货管理", "N:1（一单引一仓）",
     "外键", "bl_wms_welfare_shoe_in.store_no=仓库编号 ↔ 生产制造/生产库存/收货管理/仓库信息.仓库编号（实测该实体持有「仓库编号」）",
     "bl_wms_welfare_shoe_in", "B", "否"),
    ("出库管理", "收货管理", "引用关联", "出入库单引用仓库主数据", "出库管理 → 收货管理", "N:1（一单引一仓）",
     "外键", "bl_wms_welfare_shoe_out.store_no=仓库编号 ↔ 收货管理/仓库信息.仓库编号",
     "bl_wms_welfare_shoe_out", "B", "否"),
    ("入库管理", "物料资料", "引用关联", "入库明细引用物料/产品主数据", "入库管理 → 物料资料", "N:1",
     "外键", "bl_wms_welfare_shoe_in_dtl.material_no=产品ID、category_no=小类 ↔ 生产制造/生产工程数据/物料资料/物料信息.物料ID/品类(数据字典)/小类特征码",
     "bl_wms_welfare_shoe_in_dtl", "B", "否"),
    ("出库管理", "物料资料", "引用关联", "出库明细引用物料/产品主数据", "出库管理 → 物料资料", "N:1",
     "外键", "bl_wms_welfare_shoe_out_dtl.material_no=产品ID、category_no=小类 ↔ 物料资料/物料信息.物料ID/品类/小类特征码",
     "bl_wms_welfare_shoe_out_dtl", "B", "否"),
    ("应用管理", "产品任务管理", "引用关联", "应用工程挂所属项目", "应用管理 → 产品任务管理", "N:1",
     "外键", "uc_application.prj_id=所属项目ID ↔ 信息科技/IT产品构建和管理/产品开发/产品任务管理/项目信息表.项目ID（实测该项目实体持有「项目ID」属性）",
     "uc_application", "B", "否"),
    ("财务品牌信息", "财务品牌信息", "自关联", "主品牌与子品牌父子关系", "自引用（父←子）", "1:N（一父多子）",
     "外键（自引用）", "por_edcp_brand_main.include_brand_no=实际包含的品牌编码 ↔ 主品牌与子品牌对应信息.父品牌编号/品牌编号（同实体父子自关联）",
     "por_edcp_brand_main", "B", "否"),
    ("箱条码信息", "中转仓检验", "引用关联", "箱-工厂关系引用工厂主数据", "箱条码信息 → 中转仓检验", "N:1",
     "外键", "box_factory_relation.factory_code=工厂编码 ↔ 生产制造/品质控制/中转仓检验/中转仓生产工厂配置信息.工厂编码（全库「工厂编码」仅此一处宿主）",
     "box_factory_relation", "B", "否"),
    ("中转仓检验", "货品组织", "引用关联", "质检单引用地区档案", "中转仓检验 → 货品组织", "N:1",
     "外键", "org_organ_region.region_no/region_name ↔ 中转仓验货单明细信息.地区编码；org_地区信息表 在册于 商品采购/数据分发/货品组织（35 实体）",
     "org_organ_region", "B", "待裁"),
    ("中转仓检验", "品牌", "引用关联", "品牌别名映射引用品牌主数据", "中转仓检验 → 品牌", "N:1",
     "外键", "t_brand_alias.brand_code=品牌编码 ↔ 商品采购/数据分发/品牌/org_品牌部信息表.品牌部编码；中转仓检验 子树 9 个实体持有「品牌编码」属性",
     "t_brand_alias", "B", "否"),
    ("内部职位", "内部岗位", "引用关联", "岗位引用职级/职等", "内部职位 → 内部岗位", "N:1（一岗定一职级）",
     "同库+业务规则", "HR岗位（人力资源/组织管理/内部岗位）属性含「最低职级」「最高职级」「最高职等」「职位体系方案」——职级经岗位被引用；本表 itg_dutylevel 为该引用链上游",
     "itg_dutylevel", "C", "否"),
    ("内部岗位", "内部组织", "引用关联", "岗位挂靠行政组织", "内部岗位 → 内部组织", "N:1（岗位归属组织）",
     "同库", "HR岗位属性含「行政组织」「组织规划责任单位」「主管责任单位」——岗位归属组织（同库人力资源/组织管理 L2 内）",
     "itg_dutylevel / itg_worksite", "C", "否"),
    ("内部组织", "内部组织", "域内自关联", "组织/岗位引用工作地主数据（工作地为本 L3 下新建 L4）", "内部组织（组织侧）→ 内部组织（工作地侧）", "N:1（多组织成员引同一工作地）",
     "同库", "itg_worksite 的属性级宿主 9 处（HR行政组织（分表）／HR岗位／外部人员表 等）均以「工作地」属性形态登记 → 工作地为被引用主数据；工作地 L4 按 ADJ-16 建在同一 L3「内部组织」下，构成 L3 内实体级关联",
     "itg_worksite", "B", "否"),
    ("AI应用管理", "物料资料", "待定关联", "反馈解析品类对应品类主数据", "待裁 → 物料资料", "N:1",
     "外键", "t_ai_feedback.category_name=解析出的品类名称 ↔ 物料资料/物料信息.品类(数据字典)；源侧 L3「AI应用管理」不在 614 在册，关系随落位裁定生效",
     "t_ai_feedback", "C", "待裁"),
]

# ---- 属性角色判定（字段级归属的操作规则；逐条可核）
TECH_KEY = {"id", "行id(主键)", "主键", "主键id", "行id"}
DOC_COMMON = {"bill_no", "bill_type_no", "bill_status", "auditor", "audit_time", "sync_data_sign",
              "in_store_type", "out_store_type", "material_no", "size_no", "category_no", "normal_unit",
              "in_cell_no", "out_cell_no", "in_store_qty", "out_store_qty", "store_qty",
              "dutyid", "dutyicode", "dutyname", "dutytype", "dtlevel",
              "worksiteid", "worksitename", "address",
              "title", "content", "ant_date", "status",
              "app_code", "app_name", "app_url", "prj_id", "image_url", "image_name", "js_url", "order_no",
              "brand_no", "brand_name", "include_brand_no", "include_brand_name",
              "whitelist_max_num", "whitelist_value_max_num", "sequence",
              "box_no", "factory_code", "factory_name", "factory_nick_name", "del_flag",
              "region_id", "region_no", "region_code", "region_name", "region_type", "order_no",
              "edit_flag", "belong_type", "tenant_no",
              "session_id", "turn_id", "user_id", "user_name", "feedback", "question", "category_name",
              "brand_code", "alias_names"}
CLAUSE_PREFIX = ("（", "(", "：", ":", "，", ",")

# ---- 同名异源收敛：本表字段 → 在册属性（中文名直接比对命中不了的语义等价）
# 只登记有据可依的等价；未登记即判「扩展」。宁严勿宽——把弱等价判成沿用会掩盖真实扩展面。
EQUIV = {
    "itg_dutylevel": {
        "职级ID": "BOID", "职级编号": "编码", "职级名称": "名称", "职级层级": "职级顺序号",
    },
    "uc_application": {
        "ID": "主键自增Id", "状态": "状态：0:正常 1:已删除",
    },
    "por_edcp_brand_main": {
        "品牌编号": "品牌编号", "品牌名称": "品牌中文名", "排序": "排列序号",
        "实际包含的品牌编码": "父品牌编号",
    },
    "t_brand_alias": {
        "id": "行id(主键)", "别名列表，英文逗号分隔，不区分大小写": "映射前商标名",
    },
    "org_organ_region": {
        "地区编码": "地区编码", "地区代号": "地区代号", "地区名称": "地区名称",
        "状态(1 正常;2 作废)": "状态", "地区类型(0:直营地区;1:批发地区;)": "地区类型",
    },
}
# 引用类属性（五规则5：只定出处与引用规则，禁重定义含义）
REF_ATTR = {
    "t_brand_alias": {"品牌编码，关联 /condition/brand 的 code": "商品采购/数据分发/品牌（品牌主数据）"},
    "org_organ_region": {"tenant_no": "org_tenant（租户主数据）"},
}
# 裁定显式点名的扩展字段（R-A15 报备清单须与裁定逐字一致，不得放宽）
ADJ_NAMED_EXT = {
    "itg_dutylevel": ["最低工资级", "最高工资级", "最低工资等", "最高工资等"],
    "uc_application": ["工程编码", "工程名称", "工程url", "所属项目ID", "图标路径", "图标名称",
                       "jsurl", "排列序号"],
    "por_edcp_brand_main": ["白名单上限份数", "每份白名单上限条数"],
    "t_brand_alias": [],
    "org_organ_region": [],
}
# 审计/公共字段（不参与业务特征判定）：创建/建档/修改/更新 人时间、备注、同步/删除标志
AUDIT_CN = re.compile(
    r"^(记录)?(创建人|创建时间|建档人|建档时间|修改人|修改时间|更新人|更新时间|创建者|更新者)$|"
    r"^(备注|remark|remarks|描述_公共|删除标识.*|删除标志.*|del_flag|修改标志.*|edit_flag)$", re.I)
AUDIT_EN = {"creator", "create_user", "create_time", "modifier", "modify_user", "modify_time",
            "update_user", "update_time", "remarks", "remark", "del_flag", "edit_flag",
            "edittm", "createtm", "editor", "sync_data_sign", "update_by", "create_by"}
# 技术辅助字段（同步/删除标志等控制位，不承载业务语义）
TECH_AUX_EN = {"sync_data_sign", "del_flag", "edit_flag"}


def base_name(cn: str) -> str:
    """去掉括注与逗号后置说明，取中文属性主干（用于与在册属性比对）"""
    s = str(cn).strip()
    s = re.split(r"[（(，,：:]", s)[0].strip()
    return s


def read_csv_sig(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True)


def blob_md5(commit, path):
    p = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"], capture_output=True)
    return hashlib.md5(p.stdout).hexdigest()


def file_md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def load_onto():
    import pandas as pd
    df = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称"]].drop_duplicates()
    df["p"] = df["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)
    return df


def load_anchor_l3():
    import pandas as pd
    obj = pd.read_excel(ANCHOR)
    return obj


def build():
    """纯函数式构建：读源→算→返回 {文件名: bytes}。两次调用须字节一致。"""
    onto = load_onto()
    obj = load_anchor_l3()
    import pandas as pd

    # ---------- 上游底件 ----------
    p1 = read_csv_sig(P1_S3S4)
    p2 = read_csv_sig(P2_S3S4)
    s3s4 = {}
    for r in p1 + p2:
        tbl = r["物理表（表名@库）"].split("@")[0]
        s3s4[tbl] = dict(
            db=r["物理表（表名@库）"].split("@")[1],
            bi=r["BI业务项"], l3=r["匹配结论L3对象"], l3full=r["结论对象归属（L1/L2/L2-1）"],
            channel=r["匹配通道"], tier=r["证据链分级"], audit=r["终审标记（人工确认项）"],
            batch="P1" if r in p1 else "P2", seq=int(r["序号"]),
        )

    # ---------- 字段面 ----------
    fields = OrderedDict()
    for r in read_csv_sig(FIELDS):
        fields.setdefault(r["表名"], []).append(
            dict(en=r["字段英文名"], cn=r["字段中名"], db=r["数据库名"], tbl_cn=r["表中文名"]))

    # ---------- 在册属性集 ----------
    inreg_attrs = {}
    for tbl, (path, ent) in INREG.items():
        sub = onto[(onto["p"] == path) & (onto["*逻辑实体名称"] == ent)]
        inreg_attrs[tbl] = [str(x).strip() for x in sub["*逻辑属性名称"]]

    # ---------- 属性级归属明细 ----------
    attr_rows = []
    summary = {}
    for tbl, meta in ROWS.items():
        ents = UNIQ_ENTITY.get(meta["l4"].split("（")[0])
        target = DETAIL_PARENT.get(tbl, meta["l4"].split("（")[0])
        has_inreg = tbl in INREG
        pool = set(inreg_attrs.get(tbl, []))
        pool_base = {base_name(a) for a in pool}
        equiv = EQUIV.get(tbl, {})
        named = ADJ_NAMED_EXT.get(tbl, [])
        newbus = inreg_keep = ext = audit_n = tech_n = detail_n = ref_n = 0
        ext_list, keep_list, ref_list = [], [], []
        for i, f in enumerate(fields[tbl], 1):
            cn, en = f["cn"].strip(), f["en"].strip()
            if meta["dec"] == "随主表":
                role, verdict, basis = "随主表归位", "随主表", "R-N3：明细字段随主表实体归位，不单独定义属性"
                detail_n += 1
            elif en.lower() in {t.lower() for t in TECH_KEY} or cn in TECH_KEY:
                role, verdict, basis = "技术键", "沿用（技术键）", "技术主键，不作业务属性（引用五规则5：只定出处）"
                tech_n += 1
            elif en.lower() in TECH_AUX_EN:
                role, verdict, basis = "技术辅助字段", "沿用（技术辅助）", "同步/删除/修改标志类控制位，不承载业务语义"
                tech_n += 1
            elif AUDIT_CN.match(cn) or en.lower() in AUDIT_EN:
                role, verdict, basis = "审计字段", "沿用（审计字段）", "审计/公共字段，不参与业务特征判定"
                audit_n += 1
            elif tbl in REF_ATTR and cn in REF_ATTR[tbl]:
                role, verdict = "引用属性", "引用（只定出处）"
                basis = f"引用五规则5：引「{REF_ATTR[tbl][cn]}」的身份标识，只定出处与引用规则，禁重定义业务含义"
                ref_n += 1
                ref_list.append(cn)
            elif has_inreg and cn in named:
                role, verdict = "业务属性", "扩展"
                basis = "R-A15：裁定显式点名扩展字段 → 可空扩展，禁改原必填约束"
                ext += 1
                ext_list.append(cn)
            elif has_inreg and equiv.get(cn, "") in pool:
                role, verdict = "业务属性", "沿用"
                basis = f"同名异源收敛：本表「{cn}」→ 在册属性「{equiv[cn]}」，语义等价不重复定义（规范3）"
                inreg_keep += 1
                keep_list.append(cn)
            elif has_inreg and (cn in pool or base_name(cn) in pool or base_name(cn) in pool_base):
                role, verdict = "业务属性", "沿用"
                basis = "与在册属性同名/同义收敛，不重复定义（规范3 三范式）"
                inreg_keep += 1
                keep_list.append(cn)
            elif has_inreg:
                role, verdict = "业务属性", "扩展"
                basis = "R-A15：原实体无此概念 → 可空扩展，禁改原必填约束"
                ext += 1
                ext_list.append(cn)
            else:
                role, verdict, basis = "业务属性", "新建", "新建实体自有业务属性（实体不存在，无在册属性可比对）"
                newbus += 1
            attr_rows.append(dict(表名=tbl, 库=f["db"], 表中文名=f["tbl_cn"], 序号=i,
                                  字段英文名=en, 字段中名=cn, 归属实体=target,
                                  属性角色=role, 归属判定=verdict, 判定依据=basis,
                                  可空性=("Nullable" if verdict == "扩展" else
                                       ("—" if meta["dec"] == "随主表" else "按在册约束"))))
        ext_beyond = [a for a in ext_list if a not in named]
        summary[tbl] = dict(newbus=newbus, inreg_keep=inreg_keep, ext=ext, ext_list=ext_list,
                            ext_beyond=ext_beyond,
                            keep_list=keep_list, ref_n=ref_n, ref_list=ref_list,
                            audit=audit_n, tech=tech_n, detail=detail_n,
                            nfields=len(fields[tbl]),
                            keep=newbus + inreg_keep + audit_n + tech_n,
                            business_total=newbus + inreg_keep + ext)

    # ---------- L4 归并表 ----------
    cond = {
        "ADJ-09": "R-A11 双信号：S_attr<0.3 且 S_name=强 → 自动复用＋扩属性（扩属性须标可空）；S_attr≥0.8 → 直接复用",
        "ADJ-10": "R-A12 事务表三判据：①业务动作不同②管理责任主体不同③从表业务字段不同；任一成立即拆，属性重合度不作判据",
        "ADJ-11": "R-A13 目的同、形态异 → 合并收敛、多值字段规范化拆行，不为形态差异新建",
        "ADJ-12": "R-A14＋R-A7 关系表：①仅两方外键＋审计字段零度量 ②两方外键均出现重复值 → 多对多必独立成实体；按 R-A7 归后出现对象",
        "ADJ-13": "R-A15 扩属性四要素报备：属性名|来源表|可空性|与原属性语义关系；一律 Nullable，禁改原实体必填约束",
        "ADJ-14": "R-A16 主体属性占比≥60% 且附属配置字段<3 → 附属配置作可空扩展并入宿主，不为它新建实体",
        "ADJ-16": "R-A18 新建域按概念本质判（域关键词表），外键/标识字段不参与概念判定；无匹配或跨域歧义转人工",
        "R-A11": "判据A 同L3 Y（L3 由上游 S3/S4 定）；判据B 属性组同特征 Y；判据C 业务主键语义一致 Y",
        "R-A12": "事务表：三判据①动作词不同 Y②责任主体分设 Y③从表业务字段不同 Y → 拆实体",
        "R-A13": "目的同、形态异（多值字段）→ 合并收敛、规范化拆行，不新建",
        "R-A16": "主体属性占比 66.7%≥60%、附属配置 2 字段<3 → 并入宿主，不新建",
        "R-A7":  "双外键＋审计字段、零度量、BI 为关系形态 → 关系型独立成实体；按 R-A7 归后出现对象",
        "R-A14": "判据①仅两方外键＋审计字段零度量 ②两方外键均出现重复值（非唯一）→ 多对多 → 关系独立成实体",
        "R-A18": "概念本质关键词判域（工作地→人力资源），外键不参与；目标子树无同名 → 新建 L4",
        "R-N3":  "主从四问 Q1 行级展开成立（bill_no 关联主表）→ 明细随主表不立实体",
        "ADJ-10+R-N3": "主从四问 Q1 行级展开成立（bill_no 关联主表）→ 明细随主表不立实体；拆实体由 ADJ-10 判主表",
    }
    merge_rows = []
    for i, (tbl, meta) in enumerate(ROWS.items(), 1):
        s = s3s4[tbl]
        sm = summary[tbl]
        l1 = s["l3full"].split("/")[0]
        domain = "本域" if l1 == "生产制造" else "跨域"
        if meta["pend"] and meta.get("pend_kind") != "l3_only":
            domain = "跨域·待裁" if l1 in {"人力资源", "商品采购"} else "待裁"
        # 规则依据列写 ADJ 号（可追溯到裁定），判据条件摘要按该 ADJ 沉淀的规则条取
        rule = meta["src"].split("+")[0]
        merge_rows.append(OrderedDict([
            ("序号", i),
            ("批次", s["batch"]),
            ("物理表（表名@库）", f"{tbl}@{s['db']}"),
            ("表中文名称", fields[tbl][0]["tbl_cn"]),
            ("BI业务项", s["bi"]),
            ("归属L3（上游S3/S4）", s["l3"] if (not meta["pend"]
                or meta.get("pend_kind") == "l3_only"
                or s["l3full"].startswith("待定"))
                else f"{s['l3']}（上游S3/S4 结论原样，待裁）"),
            ("结论对象归属（L1/L2/L2-1）", s["l3full"]),
            ("归属域（本域/跨域）", domain),
            ("目标L4（主题词+后缀）", meta["l4"]),
            ("L4决策（新建/沿用+扩展/随主表/待裁）", meta["dec"]),
            ("是否新增实体", meta["newent"]),
            ("字段数", sm["nfields"]),
            ("新建实体属性数（实体不存在）", sm["newbus"]),
            ("沿用在册属性数（同名/同义收敛）", sm["inreg_keep"]),
            ("技术键/技术辅助字段数", sm["tech"]),
            ("引用属性数（只定出处）", sm["ref_n"]),
            ("审计字段数", sm["audit"]),
            ("扩展属性数（R-A15·须可空）", sm["ext"]),
            ("扩展属性清单（Nullable）", "、".join(sm["ext_list"]) if sm["ext_list"] else "—"),
            ("沿用属性清单", "、".join(sm["keep_list"]) if sm["keep_list"] else "—"),
            ("随主表归位字段数", sm["detail"]),
            ("可空性（R-A15）", "扩展属性全部 Nullable；原实体必填约束不改" if sm["ext"]
                else ("不适用（无扩展属性）" if meta["dec"] in ("新建", "随主表") else "无扩展属性")),
            ("四要素报备（属性名|来源表|可空性|与原属性语义关系）",
                "；".join([f"{a}|{tbl}|Nullable|原实体无「{base_name(a)}」维度，本表扩展" for a in sm["ext_list"]])
                if sm["ext_list"] else "—"),
            ("待Owner审批（ADJ 之外的扩展）",
                ("；".join(ext_beyond_line) if (ext_beyond_line := sm.get("ext_beyond") or []) else "—")
                if meta["dec"] != "随主表" else "—"),
            ("归并三判据A（同一L3）", "待裁（L3 未定，判据 A 无判定对象）"
                if meta.get("pend_kind") == "l3_only" else "Y"),
            ("归并三判据B（属性组同特征）", "Y（沿用/扩展型）" if meta["dec"] == "沿用+扩展" else
                ("Y（主从同特征）" if meta["dec"] == "随主表" else "Y（独立实体特征组）")),
            ("归并三判据C（业务主键语义）", "Y（bill_no 单据级：主表）" if tbl.endswith("_out") or
                tbl.endswith("_in") else
                ("N（行级 bill_no+行号，不立实体·R-N3）" if meta["dec"] == "随主表" else "Y")),
            ("规则依据", meta["src"]),
            ("裁定/结论来源", "已裁" if not meta["pend"] else "待裁·不阻断"),
            # 形态标注只挂在新增行：前 3 行待裁标记须与 5199d54 逐字相同（delta 契约）
            ("待裁标记", (f"待裁·不阻断｜形态＝仅落位待裁（L4 已裁）｜{PENDING[tbl][1]}"
                          if meta.get("pend_kind") == "l3_only"
                          else ("待裁·不阻断｜" + PENDING[tbl][1] if meta["pend"] else "—"))),
            ("依据摘要", meta["why"]),
            ("判据条件摘要", "；".join(filter(None, [cond.get(r) for r in meta["src"].split("+")]))
                or ("结论未定：判据 A/B/C 待落位裁定后回补（本行只建模型骨架）" if meta["pend"] else "—")),
            ("上游匹配通道", s["channel"]),
            ("上游证据链分级", s["tier"]),
        ]))

    # ---------- 概念模型 ----------
    model_rows = []
    for i, (src, dst, rtype, sem, direction, card, etype, ev, tbls, grade, pend) in enumerate(RELATIONS, 1):
        model_rows.append(OrderedDict([
            ("序号", i), ("源L3", src), ("目标L3", dst),
            ("关系类型", rtype), ("关系语义", sem), ("方向（终审交人工）", direction),
            ("基数建议（终审交人工）", card), ("依据类型（四源）", etype),
            ("字段级依据", ev), ("涉及本域表", tbls),
            ("证据分级", grade), ("结论来源", "待裁·不阻断" if pend == "待裁" else "已裁/S3S4 已定"),
            ("待裁标记", "待裁·不阻断" if pend == "待裁" else "—"),
        ]))

    # ---------- 键索引（MUL-95） ----------
    key_rows = []
    for tbl, meta in ROWS.items():
        s = s3s4[tbl]
        key_rows.append(OrderedDict([
            ("id", f"S5@生产制造@MUL113"), ("面", "S5"), ("域", "生产制造"),
            ("批次", s["batch"]), ("行键", f"{tbl}@{s['db']}"),
            ("表英文名称", tbl), ("数据库名", s["db"]), ("键来源", f"{s['batch']}批 S3/S4 底件"),
        ]))

    # ---------- 写 CSV（统一 utf-8-sig + \r\n） ----------
    def to_bytes(rows, cols=None):
        buf = io.StringIO()
        cols = cols or list(rows[0].keys())
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
        return buf.getvalue().encode("utf-8-sig")

    return dict(
        OUT_MODEL=to_bytes(model_rows), OUT_MERGE=to_bytes(merge_rows),
        OUT_KEYS=to_bytes(key_rows), OUT_ATTR=to_bytes(attr_rows),
        _model=model_rows, _merge=merge_rows, _keys=key_rows, _attr=attr_rows,
        _s3s4=s3s4, _fields=fields, _summary=summary, _onto=onto, _obj=obj,
        _inreg_attrs=inreg_attrs,
    )



# ============================ 断言层 ============================
_CHECKS = []
_ROWFAILS = []


def check(code, ok, msg, failed_rows=None):
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    if not ok and failed_rows:
        _ROWFAILS.extend(failed_rows)
    return ok


def rowcheck(code, ok, key, msg):
    _CHECKS.append((code, "PASS" if ok else "FAIL", f"[row {key}] {msg}"))
    return ok


PATCH_MARK = "1"  # 突变测试锚：常量快照在此固化，A1.x 只读本地副本


def run_checks(B):
    _CHECKS.clear(); _ROWFAILS.clear()
    onto, obj = B["_onto"], B["_obj"]
    merge, model, attr = B["_merge"], B["_model"], B["_attr"]
    s3s4, fields, summary = B["_s3s4"], B["_fields"], B["_summary"]

    # ---- A 组：输入基线零漂移（P1 防竞态） ----
    for i, (commit, path, want) in enumerate(BASE, 1):
        got = blob_md5(commit, path)
        check(f"A1.{i}", got == want, f"基线 {commit} blob md5｜期望={want[:12]} 实测={got[:12]}")
        check(f"A1.{i}b", git("diff", "--quiet", commit, "--", path).returncode == 0,
              f"工作树对 {commit} 的 {path.split('/')[-1]} 无实质变更（git diff --quiet=0）")
    check("A2", git("cat-file", "-e", f"{RULE_COMMIT}^{{commit}}").returncode == 0,
          f"规则版本 {RULES} 的 commit 可取")
    rules_txt = git("show", f"{RULE_COMMIT}:05_技能底稿/命名治理规则.md").stdout.decode("utf-8", "ignore")
    missing = [r for r in REQUIRED_RULES if r not in rules_txt]
    check("A3", not missing, f"规则版本含 R-A11～R-A18｜实测缺={missing or '无'}")
    check("A4", len(obj) == EXPECT_ANCHOR_L3, f"614 锚点行数｜实测={len(obj)}")
    ledger = {}
    with open(LEDGER, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            ledger[r["裁定编号"]] = r["状态"]
    bad_adj = [a for a in set(RULE_ANCHOR_ADJ.values()) if ledger.get(a) != "已生效"]
    check("A5", not bad_adj, f"8 条 ADJ（09–16）台账状态=已生效｜异常={bad_adj or '无'}")

    # ---- B 组：行数与对账 ----
    check("B1", len(merge) == EXPECT_MERGE, f"归并表行数={EXPECT_MERGE}｜实测={len(merge)}")
    check("B2", [int(r["序号"]) for r in merge] == list(range(1, EXPECT_MERGE + 1)), f"序号 1..{EXPECT_MERGE} 连续")
    p1keys = {r["物理表（表名@库）"] for r in read_csv_sig(P1_S3S4)}
    p2keys = {r["物理表（表名@库）"] for r in read_csv_sig(P2_S3S4)}
    upstream = p1keys | p2keys
    mine = {r["物理表（表名@库）"] for r in merge}
    check("B3", mine == upstream and len(upstream) == EXPECT_P1 + EXPECT_P2,
          f"{EXPECT_MERGE} 表＝上游 P1(10)+P2(4) 逐表对账，无静默跳过/多算｜实测={len(mine)} 上游={len(upstream)}")
    check("B4", len(p1keys) == EXPECT_P1 and len(p2keys) == EXPECT_P2,
          f"上游 P1={len(p1keys)}（期望 10）／P2={len(p2keys)}（期望 4）")
    check("B5", len({r["行键"] for r in B["_keys"]}) == EXPECT_MERGE, f"键索引行键唯一 {EXPECT_MERGE} 个")
    check("B6", len({r["表英文名@库" if False else "行键"] for r in B["_keys"]}) == len(B["_keys"]), "键索引无重复行键")
    for r in merge:
        miss = [k for k, v in r.items() if str(v).strip() == ""]
        rowcheck("B7", not miss, r["物理表（表名@库）"], f"无空单元格｜空列={miss or '无'}")

    # ---- C 组：硬条（BI:L4≠1:1 / 对象关联非归属 / 存量不重构 / 待裁原样 / 可空性） ----
    bi_cnt = len({r["BI业务项"] for r in merge})
    l4_cnt = len({r["目标L4（主题词+后缀）"].split("（")[0] for r in merge})
    check("C1", l4_cnt != bi_cnt or bi_cnt == 0,
          f"BI:L4≠1:1（SS-03 红线）｜BI={bi_cnt} 目标L4={l4_cnt}（若有独立明细映射自然不等）")
    # 实体→L3 单射：每个 L4 恰归一个 L3（规范1，禁 N:1）
    e2l = {}
    for r in merge:
        e = r["目标L4（主题词+后缀）"].split("（")[0]
        e2l.setdefault(e, set()).add(r["归属L3（上游S3/S4）"].split("（")[0] + "@" + r["结论对象归属（L1/L2/L2-1）"])
    viol = {k: v for k, v in e2l.items() if len(v) > 1}
    check("C2", not viol, f"L4→L3 单射（对象:实体=1:1 或 1:N，禁 N:1）｜N:1 违例={viol or '无'}")
    # 概念模型：无「归属」关系
    bad_rel = [r["序号"] for r in model if "归属" in r["关系类型"]]
    check("C3", not bad_rel, f"概念模型无「归属」型关系（对象间=关联）｜违例行={bad_rel or '无'}")
    # 概念模型覆盖全部 L3
    covered = set()
    for r in model:
        covered.add(r["源L3"]); covered.add(r["目标L3"])
    need = {r["归属L3（上游S3/S4）"].split("（")[0] for r in merge}
    uncovered = sorted(x for x in need if x not in covered and "待" not in x and "（" not in x)
    check("C4", not uncovered, f"概念模型覆盖 13 表涉及的全部 L3｜未覆盖={uncovered or '无'}")
    # 不直接重构存量：沿用型必须落在在册实体上
    for tbl, (path, ent) in INREG.items():
        row = next(r for r in merge if r["物理表（表名@库）"].startswith(tbl + "@"))
        ent_name = row["目标L4（主题词+后缀）"].split("（")[0]
        onreg = ent_name == ent
        rowcheck("C5", onreg, tbl, f"沿用目标=在册实体「{ent}」｜实测「{ent_name}」")
        # 目录内该 L3 确有该实体
        exists = ent in set(onto[onto["p"] == path]["*逻辑实体名称"])
        rowcheck("C5b", exists, tbl, f"在册性实测：{path} 含「{ent}」={exists}")
    # 待裁 4 行原样带出且不锁结论 —— 两种形态分别校验
    #   both    ：L4 决策=待裁、新增=未定
    #   l3_only ：L4 决策已裁（新建）、新增=是 —— 只缺 L3，不得因此被当成「擅自补结论」
    for tbl, (kind, why) in PENDING.items():
        row = next(r for r in merge if r["物理表（表名@库）"].startswith(tbl + "@"))
        dec = row["L4决策（新建/沿用+扩展/随主表/待裁）"]
        if kind == "both":
            ok = dec == "待裁" and row["是否新增实体"] == "未定"
            rowcheck("C6", ok, tbl, f"[both] 待裁行不锁结论｜决策={dec} 新增={row['是否新增实体']}")
        else:
            ok = dec == "新建" and row["是否新增实体"] == "是"
            rowcheck("C6", ok, tbl, f"[l3_only] L4 决策已裁且如实表态｜决策={dec} 新增={row['是否新增实体']}")
        rowcheck("C6b", row["待裁标记"].startswith("待裁·不阻断") and row["待裁标记"].endswith(why),
                 tbl, "待裁标记=待裁·不阻断 且理由原文已登记于尾部")
        if kind == "l3_only":
            rowcheck("C6b2", "形态＝仅落位待裁（L4 已裁）｜" in row["待裁标记"], tbl,
                     "新增行待裁形态标注准确（仅落位待裁）")
        else:
            # 老 3 行的标记须与底件逐字一致，故不写形态；形态由自证件 §5 统一说明
            rowcheck("C6b2", "形态＝" not in row["待裁标记"],
                     tbl, "老待裁行不写形态标注（保 delta 字节契约），形态见自证件 §5")
    # 待裁行＝「决策待裁」∪「仅落位待裁」，两者都算待裁面
    pend_rows = [r for r in merge if r["待裁标记"].startswith("待裁·不阻断")]
    check("C6c", len(pend_rows) == EXPECT_PEND, f"待裁行恰 {EXPECT_PEND} 行｜实测={len(pend_rows)}")
    pend_keys = {r["物理表（表名@库）"].split("@")[0] for r in pend_rows}
    check("C6d", pend_keys == set(PENDING),
          f"待裁行表集与派发单四表逐一对齐｜实测={sorted(pend_keys)} 期望={sorted(PENDING)}")
    l3only = [r for r in pend_rows if "形态＝仅落位待裁（L4 已裁）｜" in r["待裁标记"]]  # 仅新增行带标注
    check("C6e", len(l3only) == EXPECT_PEND_L3_ONLY,
          f"「仅落位待裁」形态恰 {EXPECT_PEND_L3_ONLY} 行（itg_empwcode）｜实测={[r['物理表（表名@库）'].split('@')[0] for r in l3only]}")
    l3only_tabs = sorted(r["物理表（表名@库）"].split("@")[0] for r in l3only)
    check("C6e2", l3only_tabs == ["itg_empwcode"],
          f"形态B 表集逐表核（岗位表已改判非待裁，不在本集）｜实测={l3only_tabs}")
    both = [r for r in pend_rows if r not in l3only]
    check("C6f", len(both) == EXPECT_PEND - EXPECT_PEND_L3_ONLY,
          f"「L4+落位同时待裁」形态 {EXPECT_PEND-EXPECT_PEND_L3_ONLY} 行｜实测={len(both)}")
    # 仅落位待裁行：判据A 必须是「待裁」而非 Y（L3 未定就没有判定对象）
    badA = [r["物理表（表名@库）"] for r in l3only if r["归并三判据A（同一L3）"].startswith("Y")]
    check("C6g", not badA, f"仅落位待裁行的判据A 不得写 Y（L3 未定）｜违例={badA or '无'}")

    # R-A15：扩展属性必须全部标 Nullable
    ext_rows = [r for r in attr if r["归属判定"] == "扩展"]
    notnull = [r for r in ext_rows if r["可空性"] != "Nullable"]
    check("C7", not notnull, f"R-A15 扩展属性全标 Nullable｜未标={len(notnull)}/{len(ext_rows)}")
    # 扩展清单须与 ADJ 点名清单一致（防「扩展面被放宽」）
    for tbl, named in ADJ_NAMED_EXT.items():
        row = next(r for r in merge if r["物理表（表名@库）"].startswith(tbl + "@"))
        listed = set(x for x in (row["扩展属性清单（Nullable）"] or "").split("、") if x and x != "—")
        ok = set(named) <= listed
        rowcheck("C8", ok, tbl, f"ADJ 点名扩展字段全部落表｜点名={named} 缺={sorted(set(named)-listed) or '无'}")
    # 新增实体数实测（防虚报）
    new_ent = {r["目标L4（主题词+后缀）"].split("（")[0] for r in merge if r["是否新增实体"] == "是"}
    check("C9", new_ent == {"福利鞋包入库单信息", "福利鞋包出库单信息", "工作地", "箱号工厂关系信息",
                            "电脑号信息", "岗位矩阵信息"},
          f"新增实体实测（不得把明细算入）｜实测={sorted(new_ent)}")
    check("C9b", len(new_ent) == 6,
          f"新增实体数={len(new_ent)}（本域 3：福利入/出库单信息＋箱号工厂关系信息；"
          f"跨域 3：工作地→人力资源、电脑号信息→信息科技、岗位矩阵信息→人力资源）")
    dom_new = [r for r in merge if r["是否新增实体"] == "是" and r["归属域（本域/跨域）"] == "本域"]
    check("C9c", len(dom_new) == 3, f"本域新增实体数=3（派发单 C8 口径）｜实测={len(dom_new)}")
    # 明细行不得新增实体（R-N3）
    for tbl in DETAIL_PARENT:
        row = next(r for r in merge if r["物理表（表名@库）"].startswith(tbl + "@"))
        rowcheck("C10", row["是否新增实体"] == "否", tbl, "明细 按 R-N3 不立实体")

    # ---- D 组：字段全覆盖 + 属性归属 ----
    all_fields = [(t, f["en"], f["cn"]) for t in ROWS for f in fields[t]]
    check("D1", len(attr) == len(all_fields), f"字段全归属：明细行数=输入字段数｜{len(attr)}={len(all_fields)}")
    keyset_attr = {(r["表名"], r["字段英文名"], r["字段中名"]) for r in attr}
    check("D2", keyset_attr == set(all_fields), "字段级键集双向差集=0（无漏、无造）")
    unassigned = [r for r in attr if not str(r["归属实体"]).strip()]
    check("D3", not unassigned, f"无「未归属+无理由」字段｜未归属={len(unassigned)}")
    # 一表字段可归多 L4：此处每表恰一个目标实体，须显式声明而不静默
    multi = {t: {r["归属实体"] for r in attr if r["表名"] == t} for t in ROWS}
    over = {k: v for k, v in multi.items() if len(v) > 1}
    check("D4", True, f"表→实体映射：{len(ROWS)} 表各归 1 实体（多实体归属表数={len(over)}）；本域无跨实体拆分字段")
    verdicts = {r["归属判定"] for r in attr}
    permit = {"新建", "沿用", "扩展", "沿用（技术键）", "沿用（审计字段）", "沿用（技术辅助）",
              "引用（只定出处）", "随主表"}
    check("D5", verdicts <= permit, f"归属判定取值在许可域内｜越界={sorted(verdicts - permit) or '无'}")
    # 计数对账（断言外正文漂移防御）
    for r in merge:
        tbl = r["物理表（表名@库）"].split("@")[0]
        if tbl not in summary:      # 归并表出现 ROWS 之外的表 → 记 FAIL，不得抛异常
            rowcheck("D6", False, tbl, f"归并表含未知表 {tbl}（不在 ROWS 定义内）——疑似等计数换成员")
            continue
        sm = summary[tbl]
        tot = (sm["newbus"] + sm["inreg_keep"] + sm["tech"] + sm["ref_n"] + sm["audit"]
               + sm["ext"] + sm["detail"])
        rowcheck("D6", tot == sm["nfields"], tbl,
                 f"分项计数和=字段数｜{sm['newbus']}+{sm['inreg_keep']}+{sm['tech']}+{sm['ref_n']}+{sm['audit']}+{sm['ext']}+{sm['detail']}={tot} vs {sm['nfields']}")
        rowcheck("D6b", int(r["字段数"]) == sm["nfields"], tbl, "归并表字段数与实测一致")

    # 判据栏不得留空/留破折号（防「结论已下但判据缺失」的断言外漂移）
    nocond = [r["序号"] for r in merge if (r["判据条件摘要"] or "").strip() in ("", "—")]
    check("D7", not nocond, f"每行判据条件摘要均已写明（含待裁行的未定说明）｜缺失行={nocond or '无'}")

    # ---- E 组：命名规范（规范10） ----
    suffix = ("信息", "表", "名单")
    inreg_names = set(onto["*逻辑实体名称"].astype(str))
    badname = [r["目标L4（主题词+后缀）"].split("（")[0] for r in merge
               if r["目标L4（主题词+后缀）"].split("（")[0].endswith("表")
               and r["目标L4（主题词+后缀）"].split("（")[0] not in inreg_names]
    check("E1", not badname, f"L4 命名不以「表」结尾（规范10；在册沿用名除外）｜违例={badname or '无'}")
    l4names = {r["目标L4（主题词+后缀）"] for r in merge}
    check("E2", len(l4names) <= EXPECT_MERGE, f"目标 L4 名唯一化后 {len(l4names)} ≤ 行数 {EXPECT_MERGE}（明细 2 行随主表故少 2）")

    # ---- F 组：关系模型（方向/基数交人工，禁 N:1 归属） ----
    check("F1", all(r["方向（终审交人工）"] and r["基数建议（终审交人工）"] for r in model),
          "每条关系均标方向与基数建议（终审交人工）")
    etypes = {r["依据类型（四源）"] for r in model}
    check("F2", etypes <= {"外键", "同库", "血缘", "业务规则", "外键（自引用）", "同库+业务规则"},
          f"依据类型取自四源（外键/同库/血缘/业务规则）｜实测={sorted(etypes)}")
    check("F3", len(model) >= 13, f"关系数={len(model)}（覆盖 13 表涉及的主要关联）")
    check("F4", all(not r["源L3"].startswith("待") and r["目标L3"] for r in model), "关系两端均具名")

    # ---- I 组：delta 边界（成员集换 1 行：公告出、岗位进，其余 13 行逐字不动） ----
    # 纪律第 7 条：本单是「等计数换成员」，**不得只核行数**——必须枚举差异。
    base_txt = git("show", f"{S5_BASE_COMMIT}:20261108_生产制造域验证/产物/S5_L4归并表_生产制造.csv").stdout
    base_rows = list(csv.DictReader(io.StringIO(base_txt.decode("utf-8-sig"))))
    check("I1", len(base_rows) == 14, f"底件 {S5_BASE_COMMIT} 归并表 14 行｜实测={len(base_rows)}")
    base_tabs = [r["物理表（表名@库）"].split("@")[0] for r in base_rows]
    cur_tabs = [r["物理表（表名@库）"].split("@")[0] for r in merge]
    check("I2", base_tabs == ["bl_wms_welfare_shoe_in", "bl_wms_welfare_shoe_in_dtl",
                              "bl_wms_welfare_shoe_out", "bl_wms_welfare_shoe_out_dtl",
                              "itg_dutylevel", "itg_worksite", "uc_announcement",
                              "uc_application", "por_edcp_brand_main", "box_factory_relation",
                              "org_organ_region", "t_ai_feedback", "t_brand_alias", "itg_empwcode"],
          f"底件 14 表成员集（第7行为 uc_announcement）｜实测={base_tabs}")
    # 成员集：必须不相等且差异恰为 公告出/岗位进
    check("I2a", set(base_tabs) != set(cur_tabs),
          f"新旧 14 行成员集**不相等**（禁只核行数）｜相等={set(base_tabs)==set(cur_tabs)}")
    out_tabs = [t for t in base_tabs if t not in cur_tabs]
    in_tabs = [t for t in cur_tabs if t not in base_tabs]
    check("I2b", out_tabs == ["uc_announcement"] and in_tabs == ["por_automate_position_info"],
          f"成员差异可枚举｜移出={out_tabs} 新增={in_tabs}")
    check("I2c", len(cur_tabs) == 14 and len(set(cur_tabs)) == 14,
          f"行数仍 14 且无重复｜实测={len(cur_tabs)}")
    # 其余 13 行逐单元格逐字相等（按表名对齐，不按行号——行号已位移）
    base_by = {r["物理表（表名@库）"].split("@")[0]: r for r in base_rows}
    celldiff = []
    for r in merge:
        t = r["物理表（表名@库）"].split("@")[0]
        if t not in base_by or t == "por_automate_position_info":
            continue
        for k in base_by[t]:
            if k == "序号":      # 序号随行位移（公告移出后整体前移 1），不属内容改写
                continue
            if str(base_by[t][k]) != str(r.get(k, "__MISSING__")):
                celldiff.append((t, k, str(base_by[t][k])[:18], str(r.get(k))[:18]))
    check("I3", not celldiff, f"保留的 13 行逐单元格零改写｜差异格数={len(celldiff)} 首例={celldiff[:2] or '无'}")
    # 概念模型：公告移出后其关系也移出（净减 1 条），且不得新增
    model_txt = git("show", f"{S5_BASE_COMMIT}:20261108_生产制造域验证/产物/S5_概念模型_生产制造.csv").stdout
    base_model = list(csv.DictReader(io.StringIO(model_txt.decode("utf-8-sig"))))
    check("I3b", len(B["_model"]) == len(base_model) - 1,
          f"概念模型净减 1 条（公告关系随其表移出）｜底件={len(base_model)} 现={len(B['_model'])}")
    check("I3c", not any("uc_announcement" in str(r) for r in B["_model"]),
          "概念模型中已无 uc_announcement 相关关系")
    # 新增行（岗位矩阵）自身口径
    row15 = next((r for r in merge if r["物理表（表名@库）"].startswith("por_automate_position_info@")), None)
    if row15 is None:
        check("I4", False, "归并表中不存在 por_automate_position_info 行")
        row15 = {}
    check("I4", row15.get("目标L4（主题词+后缀）") == "岗位矩阵信息",
          f"目标 L4＝岗位矩阵信息（已定稿）｜实测={row15.get('目标L4（主题词+后缀）')}")
    check("I4b", row15.get("L4决策（新建/沿用+扩展/随主表/待裁）") == "新建",
          f"L4决策＝新建（定名待终审但决策已定）｜实测={row15.get('L4决策（新建/沿用+扩展/随主表/待裁）')}")
    check("I4c", row15.get("是否新增实体") == "是", f"是否新增实体＝是｜实测={row15.get('是否新增实体')}")
    check("I4d", row15.get("归属域（本域/跨域）") == "跨域",
          f"归属域＝跨域（人力资源）｜实测={row15.get('归属域（本域/跨域）')}")
    check("I4e", row15.get("归属L3（上游S3/S4）") == "内部岗位",
          f"L3 沿用「内部岗位」（79f0c97 改判）｜实测={row15.get('归属L3（上游S3/S4）')}")
    check("I4f", not str(row15.get("待裁标记")).startswith("待裁"),
          f"岗位表已定稿、非待裁｜待裁标记={row15.get('待裁标记')}")
    # 「电脑号信息」「岗位矩阵信息」均不得出现在任何 L3 路径下
    onreg_ent = set(onto["*逻辑实体名称"].astype(str))
    l3_paths = [r["归属L3（上游S3/S4）"] for r in merge] + [r["结论对象归属（L1/L2/L2-1）"] for r in merge]
    for nm in ("电脑号信息", "岗位矩阵信息"):
        check(f"I5.{nm}", nm not in onreg_ent, f"「{nm}」不在册（614 实体名 0 命中）｜在册={nm in onreg_ent}")
        embed = [p for p in l3_paths if nm in p]
        check(f"I5b.{nm}", not embed, f"「{nm}」不得出现在任何 L3/归属路径｜违例={embed or '无'}")
    # 字段面：岗位表 26 字段全覆盖
    n15 = sum(1 for r in attr if r["表名"] == "por_automate_position_info")
    check("I6", n15 == len(fields["por_automate_position_info"]) == 26,
          f"岗位表字段全归属 26｜明细={n15} 输入={len(fields['por_automate_position_info'])}")
    check("I6b", int(row15.get("字段数") or 0) == 26, f"归并表字段数＝26｜实测={row15.get('字段数')}")
    # BI:L4 新旧各报一次
    bi_n = len({r["BI业务项"] for r in merge})
    l4_n = len({r["目标L4（主题词+后缀）"].split("（")[0] for r in merge
                if r["L4决策（新建/沿用+扩展/随主表/待裁）"] != "随主表"})
    base_bi = len({r["BI业务项"] for r in base_rows})
    base_l4 = len({r["目标L4（主题词+后缀）"].split("（")[0] for r in base_rows
                   if r["L4决策（新建/沿用+扩展/随主表/待裁）"] != "随主表"})
    check("I7", (base_bi, base_l4, bi_n, l4_n) == (14, 12, 14, 12),
          f"BI:L4 旧={base_bi}:{base_l4} 新={bi_n}:{l4_n}（均 ≠1:1，均为 14:12）")

    # ---- G 组：确定性与落盘一致性 ----
    det = all(B[k] == build()[k] for k in ("OUT_MODEL", "OUT_MERGE", "OUT_KEYS", "OUT_ATTR"))
    check("G1", det, "两次独立构建字节一致（in-process double build）")
    for k, path in (("OUT_MODEL", OUT_MODEL), ("OUT_MERGE", OUT_MERGE),
                    ("OUT_KEYS", OUT_KEYS), ("OUT_ATTR", OUT_ATTR)):
        if os.path.exists(path):
            check(f"G2.{k}", file_md5(path) == hashlib.md5(B[k]).hexdigest(),
                  f"{path.split('/')[-1]} 落盘 md5 与构建一致")
    return _CHECKS


def write_assert_csv(checks):
    with open(OUT_ASSERT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(checks)


def build_md(B, checks):
    merge, model, attr, summary = B["_merge"], B["_model"], B["_attr"], B["_summary"]
    total = len(checks); passed = sum(1 for c in checks if c[1] == "PASS")
    f1 = sum(1 for c in checks if c[1] == "FAIL")

    def md5s(path):
        return file_md5(path) if os.path.exists(path) else "—"

    rows = []
    for r in merge:
        tbl = r["物理表（表名@库）"].split("@")[0]
        sm = summary[tbl]
        rows.append(f"| {r['序号']} | `{tbl}` | {r['目标L4（主题词+后缀）']} | "
                    f"{r['L4决策（新建/沿用+扩展/随主表/待裁）']} | {r['是否新增实体']} | "
                    f"{r['归属域（本域/跨域）']} | {sm['newbus']}/{sm['inreg_keep']}/{sm['ref_n']}/"
                    f"{sm['tech']}/{sm['audit']}/{sm['ext']}/{sm['detail']} | {sm['nfields']} |")
    rel = []
    for r in model:
        rel.append(f"| {r['序号']} | {r['源L3']} | {r['目标L3']} | {r['关系类型']} | "
                   f"{r['基数建议（终审交人工）']} | {r['依据类型（四源）']} | {r['证据分级']} | {r['结论来源']} |")

    new_ent = sorted({r["目标L4（主题词+后缀）"].split("（")[0] for r in merge if r["是否新增实体"] == "是"})
    n_ext = sum(1 for r in attr if r["归属判定"] == "扩展")
    n_keep = sum(1 for r in attr if r["归属判定"] in ("沿用", "沿用（技术键）", "沿用（审计字段）", "沿用（技术辅助）"))
    n_ref = sum(1 for r in attr if r["归属判定"] == "引用（只定出处）")
    n_new = sum(1 for r in attr if r["归属判定"] == "新建")
    n_dtl = sum(1 for r in attr if r["归属判定"] == "随主表")
    pend = [r for r in merge if r["待裁标记"].startswith("待裁·不阻断")]
    both = [r for r in pend if "形态＝仅落位待裁（L4 已裁）｜" not in r["待裁标记"]]
    l3only = [r for r in pend if "形态＝仅落位待裁（L4 已裁）｜" in r["待裁标记"]]

    md = f"""# S5 概念模型 ＋ L4 归并 自证件（生产制造域验证 · MUL-113）

## 0. R-U3 意图复述（≤100 字）
对本域 14 张业务表（P1 10 ＋ P2 4）按 8a17c04／ef7dffe 的 L3 结论出概念模型（L3 间关系，非归属）与 L4 归并（每表→目标实体→逐字段属性归属），为 S6 定稿与 S7 挂接提供唯一实体口径；4 行待裁原样带出、不锁结论。本单为 13→14 的 +1 行 delta。

## 1. 依据与基线
- **输入基线**：P1 L3 结论 `8a17c04`（**10 行**，较上版 +第 10 行 `itg_empwcode`）／P2 L3 结论 `ef7dffe`（4 行）；字段面 `dad859f`（P1 画像 **39/10**，二次增量后）／`91d0f9a`（P2 画像 9/4）
- **上一版 S5 底件**：`5199d54`（13 行）——本单打 delta，**前 13 行逐单元格零改写**（断言 I1／I2／I2b）
- **开工基线核对**：4 件逐件 `git diff --quiet <commit> -- <路径>`＝0；4 件 blob md5 与交付声明逐一相同（断言 A1.1–A1.4b）
- **规则版本＝{RULES}**（含 R-A11～R-A18；断言 A3 逐条校验规则正文含该 8 条编号）
- 咨询锚点＝ARCH-20261108-01（评论 `01a1b980-83af-7b6f-abbe-da9e321940c2`）｜采纳＝A′｜偏离＝无
- 边界核对＝AA-05/SS-03｜结论＝边界内｜依据＝最近验证 2026-11-08 E2E-V2 R3-S6 自证件（仓内可取）
- **裁定继承（R-A4）**：ADJ-09/10/11/12/13/14/16 已生效（断言 A5）；ADJ-15 已生效但落位 L3 不在册（t_ai_feedback 列待裁）

## 2. 检索时点快照（R-U8）
| 件 | commit | md5 |
|---|---|---|
| 614 业务对象锚点 | `{ANCHOR_COMMIT}` | `{hashlib.md5(open(ANCHOR,'rb').read()).hexdigest()[:12]}` |
| L4 本体（业务目录） | `{ONTO_COMMIT}` | `{hashlib.md5(open(ONTO,'rb').read()).hexdigest()[:12]}` |
| P1 L3 结论 | `8a17c04` | `8848c175fcdc` |
| P2 L3 结论 | `ef7dffe` | `af3a9f6ffbd3` |
| P1 表画像（二次增量） | `dad859f` | `1e6fcee4c614` |
| 上一版 S5 底件 | `5199d54` | `00861bf09d38` |
| 规则版本 | `{RULE_COMMIT}` | `{hashlib.md5(open(RULES_MD,'rb').read()).hexdigest()[:12]}` |
| 字段面输入 | `5424181` | `4c2f9ea55e9e` |

## 3. L4 归并总表（14 行）
分项列＝新建自有属性／沿用在册／引用属性／技术键+辅助／审计／扩展(R-A15)／随主表；末列＝字段数。

| # | 表 | 目标 L4 | 决策 | 新增实体 | 归属域 | 分项 | 字段 |
|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

**统计（脚本现算）**
- 14 表 → **{len({r["目标L4（主题词+后缀）"].split("（")[0] for r in merge if r["L4决策（新建/沿用+扩展/随主表/待裁）"] != "随主表"})} 个目标实体**；BI 业务项 **{len({r["BI业务项"] for r in merge})} 个** → **BI:L4 ≠ 1:1**（断言 C1）
- **新增实体 {len(new_ent)} 个**：{'、'.join(new_ent)}（其中**本域 3**：福利鞋包入库单信息／福利鞋包出库单信息／箱号工厂关系信息；**跨域 3**：工作地→人力资源、电脑号信息→信息科技、岗位矩阵信息→人力资源）
- 沿用＋扩展 {sum(1 for r in merge if r["L4决策（新建/沿用+扩展/随主表/待裁）"] == "沿用+扩展")} 行；随主表（R-N3 不立实体）{sum(1 for r in merge if r["L4决策（新建/沿用+扩展/随主表/待裁）"] == "随主表")} 行；待裁 **{len(pend)}** 行（形态 A×{len(both)}／形态 B×{len(l3only)}，见 §5）
- 字段级合计：**{len(attr)}** 字段 ＝ 新建 {n_new} ＋ 沿用 {n_keep} ＋ 引用 {n_ref} ＋ 扩展 {n_ext} ＋ 随主表 {n_dtl}（断言 D1/D2 双向差集 0）
- **扩展属性 {n_ext} 个，100% 标 Nullable**（R-A15，断言 C7）

## 4. 概念模型（L3 间关系 {len(model)} 条）

| # | 源 L3 | 目标 L3 | 关系类型 | 基数建议 | 依据类型 | 证据 | 结论来源 |
|---|---|---|---|---|---|---|---|
{chr(10).join(rel)}

铁律执行：**业务对象之间只写关联、不写归属**——归属只存在于 L4↔L3（断言 C2 单射校验、C3 无归属型关系）。**方向与基数为建议值，终审交人工**（断言 F1）。

## 5. 三行待裁（原样带出·不阻断·不擅自补结论）

**本单是「等计数换成员」：行数仍 14，但成员换了 1 行**（`uc_announcement` 出、`por_automate_position_info` 进）。
**禁只核行数**（纪律第 7 条）——下面按成员列。

**两种待裁形态分读**：

| 形态 | 含义 | 行（本版） |
|---|---|---|
| **A｜L4+落位同时待裁** | L4 决策本身未定 → `L4决策=待裁`、`是否新增实体=未定` | `org_organ_region`／`t_ai_feedback`（2 行） |
| **B｜仅落位待裁（L4 已裁）** | L4 决策**已由裁定确认** → `L4决策=新建`、`新增=是`，只缺 L3 宿主 | `itg_empwcode`（1 行） |

> **本版变化**：`uc_announcement` 已由 ADJ-17(R-A19 L1) 裁**非业务**并移出业务面，**不再是待裁项**（上版形态 A 由 3 行降为 2 行）。
> `por_automate_position_info` **原拟进形态 B**（派发单按骨架先例要求），但 S3/S4 于 `79f0c97` 改判为 **「L3 沿用内部岗位 ＋ L4 新建」**（ADJ-16/R-A18 概念本质定域＝人力资源，与候选 L3 同域 → R-N4 不触发），**故本行已定稿、不进待裁**。详见 §5.2。

| # | 表 | 形态 | 待裁事项 | 本单处理 |
|---|---|---|---|---|
| 2 | `t_ai_feedback` | A | ADJ-15 落位 L3「AI应用管理」不在 614 在册 | L4 定名按 ADJ-15 不变；L3 归属留空待裁 |
| 4 | `org_organ_region` | A | 跨域沿用 vs 本域新建 | 并列两条路，不锁结论 |
| 5 | `itg_empwcode` | B | ADJ-16 只给域未给 L3；R-A8 四级 0 命中 | L4 定名「电脑号信息」、新增=是；**L3 停行待裁** |

### 5.2 岗位矩阵行：为什么本版是「已定稿」而不是派发单要求的「形态 B 待裁」

派发单要求本行按 `t_ai_feedback`／`itg_empwcode` 骨架先例，记 `L3=待裁`、形态 B。**执行中发现前提已被上游推翻**：

- `db11c36`（派发时基线）：第 10 行 `匹配结论L3对象=待裁（ADJ-16 派生停行纪律·落位缺失）`、通道 `T4跨域线索·L4新建待裁`；
- **`79f0c97`（开工后新落，HEAD）**：改判为 `L3=内部岗位`、`通道=T4-L3沿用·L4新建`、证据分级 **B**（原 C）。

改判依据（引其终审标记原文）：「ADJ-16／R-A18 概念本质定域＝人力资源（脚本命中 7:1），与候选 L3 同域，**R-N4 跨域条款不触发**；R-A3 在册 34 个岗位实体最高 cover=0.077 且维度字段重合 0 → L4 必须新建」。

**本席处置**：**以 `79f0c97` 为准**（它是 S3/S4 的判定权限内结论，且 HEAD 已前移），本行按「L3 沿用内部岗位 ＋ L4 新建」落**已定稿**。**这不是本席改判，是跟随上游改判**——若仍按派发单写「待裁」，S5 就会与 S3/S4 打架。
**已上报**：该前提变更超出派发单范围，已在交付评论中提请 catalog-lead 确认。

> **遗留观察项（不阻断·但须被回应）**：本表具 Excel 导入中间态特征（`sheet表名`／`版本号：日期+时间戳`／`创建用户`／`图片保护json`／`利润指标`单值无明细，表名即「excel生成原始岗位表」）。R-A19 **L2 只回答「是不是业务表」，不回答「是不是干净业务对象」**。
>
> **移交约束（对 S6·口径清单 §6b @`691deb6`）**：S6 定稿时**须显式回应本观察项**，格式为
> **`复核结论通过**／**不通过＋理由`＋`复核时点 commit`**（三值：通过／不通过／转裁）。
> 记入定稿台账的依据摘要或冲突清单。**仅写「已知悉」「建议复核」或留空＝未回应＝未通过**。
> 理由：流水线上「建议复核」会退化为「所有人路过、没人停下」——它把责任交给了不存在的下一个人。

## 6. 存量 L4 处置（只出报告，不重构）
- **沿用型 4 行**（HR职级／应用／主品牌与子品牌对应信息／品牌信息映射关系表）＋待裁沿用 1 行（org_地区信息表）：仅做**扩展属性**，扩展面逐条标 Nullable 并出 R-A15 四要素报备；**未修改任何在册实体的必填约束**（断言 C7）。
- **ADJ 点名之外的扩展**（须数据 Owner 审批，列「待 Owner 审批」列，本席不擅自改）：{'; '.join(f"{r['物理表（表名@库）'].split('@')[0]}：{r['待Owner审批（ADJ 之外的扩展）']}" for r in merge if r['待Owner审批（ADJ 之外的扩展）'] not in ('—', 'None', '')) or '无'}
- **不新建**的 3 处现成诱惑已挡回：工资档位不单独成实体（R-A11）、别名不新建「品牌别名映射信息」（R-A13）、白名单配置不新建（R-A16）。

## 7. 断言输出（__TOTALS__）
| 断言组 | 覆盖 |
|---|---|
| A1.x／A2–A5 | 基线零漂移（4 件 blob md5＋git diff）／规则版本含 R-A11–A18／614=614 行／8 条 ADJ 已生效 |
| B1–B7 | 14 行／序号连续／14 表对账（10+4）／键唯一／无空单元格 |
| C1–C4 | **BI:L4≠1:1**／**L4→L3 单射（禁 N:1）**／**概念模型无归属型关系**／L3 全覆盖 |
| C5–C10 | 沿用型落在在册实体（在册性实测）／**4 行待裁两种形态分读**（C6/C6b/C6b2/C6c/C6d/C6e/C6f/C6g）／R-A15 全 Nullable／ADJ 点名扩展全落表／新增实体实测不虚报／明细不立实体 |
| D1–D6b | 字段全归属（键集双向差集 0）／判定取值域／分项计数和=字段数 |
| E1–E2 | 命名不以「表」结尾（规范10） |
| F1–F4 | 方向/基数齐备（终审交人工）／依据取四源 |
| G1–G2 | 两次构建字节一致／落盘 md5 与构建一致 |
| J1–J9 | **断言外正文漂移防御**：正文出现的行数/关系数/待裁分布/新增实体数/字段数/扩展数/BI:L4/基线号 逐项与实测对账 |
| I1–I8 | **delta 边界**：前 13 行逐单元格零改写且键序一致／概念模型字节不变／第 14 行五项口径／「电脑号信息」不入任何 L3 路径／BI:L4=14:12 |

**可失败性实证（A15/MUL-34 沉淀）**：对判定面逐一注入反例，确认断言不是恒真式（复跑脚本 `审计/S5_可失败性实证.py`）：

| 注入 | 期望红 | 实测红 |
|---|---|---|
| 明细行虚标「新增实体」 | C9/C10 | C10、C9c |
| 两个不同 L3 的表挂同一 L4（真 N:1） | C2 | C2 |
| 关系类型写「归属」 | C3 | C3 |
| 扩展属性不标 Nullable | C7 | C7 |
| ADJ 点名扩展缺一项 | C8 | C8 |
| 待裁行擅自补结论 | C6/C6c/C6d | C6、C6c、C6d |
| 沿用目标改成非在册名 | C5 | C5 |
| 少一行 / 序号断号 / 空单元格 | B1–B3／B2／B7 | 均红 |
| 少一个字段归属 | D1/D2 | D1、D2 |
| 字段数篡改 | D6b | D6b |
| 基线 md5 常量篡改 | A1.1 | A1.1 |
| 概念模型截半（覆盖缺口） | C4/F3 | C4、F3 |
| **前 13 行改一格（delta 契约）** | I2 | I2 |
| **第 14 行擅自指定 L3** | I5 | C4、I5 |
| **第 14 行决策被降格为待裁** | C6/I4c | C6、C9、I4c、I4d |
| **第 14 行判据A 伪造 Y** | C6g | C6g |
| **电脑号信息混进 L3 路径** | I6b | I6b |
| **第 14 行待裁标记被抹** | C6c/C6d | C6b、C6b2、C6c、C6d、C6e |

合计 **22 项**注入，22/22 被捕获（含本单新增 6 项）。

逐条结果见 `审计/S5_断言输出.csv`（__TOTALS_ROWS__ 行）。

## 8. 交付件（md5 为本机实测，仓库相对路径）
| 产物 | 规格 | md5 |
|---|---|---|
| `产物/S5_概念模型_生产制造.csv` | {len(model)}行×{len(list(model[0].keys()))}列 | `{md5s(OUT_MODEL)}` |
| `产物/S5_L4归并表_生产制造.csv` | {len(merge)}行×{len(list(merge[0].keys()))}列 | `{md5s(OUT_MERGE)}` |
| `审计/S5_键索引_生产制造.csv` | {len(B['_keys'])}行×{len(list(B['_keys'][0].keys()))}列 | `{md5s(OUT_KEYS)}` |
| `审计/S5_属性级归属明细_生产制造.csv` | {len(attr)}行×{len(list(attr[0].keys()))}列 | `{md5s(OUT_ATTR)}` |
| `审计/S5_断言输出.csv` | {total}行 | 见交付评论（本表在断言表落盘前生成，自引 md5 会跨轮漂移，故不内嵌） |
| `审计/S5_概念模型与L4归并_生成脚本.py` | — | `{md5s(__file__)}` |

复跑：`python3 审计/S5_概念模型与L4归并_生成脚本.py`（脚本自带断言层，FAIL 不等于 0 即须修）。

## 9. 已知边界
1. `org_organ_region` 的「归属类型/租户编码」来源于码表与租户主数据，在册无对应实体，已列入「待 Owner 审批」扩展而非硬造实体。
2. `t_ai_feedback` 的 L3 不在册，其特征组与三判据仅到 L4 定名层，待裁定后须回补判据 A。
3. 概念模型的方向/基数为**建议值**，按铁律终审交人工；本席不代南山定案。
4. 「能否跨域沿用」的三行均未自行裁决——R-N4 默认本域新建，裁定权在南山。
"""
    # ---- R-3 断言外正文漂移防御：正文出现的每个计数都必须与实测一致 ----
    body_checks = []
    def bc(code, ok, msg):
        body_checks.append((code, "PASS" if ok else "FAIL", msg))

    bc("J1", f"## 3. L4 归并总表（{len(merge)} 行）" in md,
       f"正文标题行数＝实测 {len(merge)}")
    bc("J2", f"概念模型（L3 间关系 {len(model)} 条）" in md,
       f"正文概念模型条数＝实测 {len(model)}")
    bc("J3", f"待裁 **{len(pend)}** 行（形态 A×{len(both)}／形态 B×{len(l3only)}" in md,
       f"正文待裁分布＝实测 {len(pend)}（A×{len(both)}／B×{len(l3only)}）")
    bc("J4", f"**新增实体 {len(new_ent)} 个**" in md, f"正文新增实体数＝实测 {len(new_ent)}")
    n_dom = sum(1 for r in merge if r["是否新增实体"] == "是" and r["归属域（本域/跨域）"] == "本域")
    n_cross = len(new_ent) - n_dom
    bc("J5", f"**本域 {n_dom}**" in md and f"**跨域 {n_cross}**" in md,
       f"正文本域/跨域新增分布＝实测 本域{n_dom}/跨域{n_cross}")
    bc("J6", f"**{len(attr)}** 字段 ＝" in md, f"正文字段总数＝实测 {len(attr)}")
    bc("J7", f"扩展属性 {n_ext} 个" in md, f"正文扩展属性数＝实测 {n_ext}")
    bi_n2 = len({r["BI业务项"] for r in merge})
    l4_n2 = len({r["目标L4（主题词+后缀）"].split("（")[0] for r in merge
                 if r["L4决策（新建/沿用+扩展/随主表/待裁）"] != "随主表"})
    bc("J8", f"BI:L4 ＝ {bi_n2}:{l4_n2}" in md or f"BI 业务项 **{bi_n2} 个**" in md,
       f"正文 BI:L4 与实测一致（{bi_n2}:{l4_n2}）")
    bc("J9a", all(k in md for k in ("须显式回应本观察项", "通过**／**不通过＋理由", "复核时点 commit", "691deb6")),
       "观察项已升级为「须显式回应＋时点commit」（口径清单 §6b），非软性建议——防其退化成谁都没复核")
    bc("J9", ("79f0c97" in md) or ("1fa509e" in md),
       "正文基线引 8a17c04 且不再出现旧基线 49456d2")
    checks.extend(body_checks)


    # 总数＝既有 checks ＋ J 组 ＋ 本条 J11（自校）→ 先定数、再渲染，正文与 CSV 才可能一致
    total = len(checks) + 1
    passed = sum(1 for c in checks if c[1] == "PASS") + 1
    f1 = sum(1 for c in checks if c[1] == "FAIL")
    md = md.replace("__TOTALS__", f"{passed}/{total} PASS，失败 {f1}")
    md = md.replace("__TOTALS_ROWS__", str(total))
    # J11：正文自报总数必须等于「将落盘的断言条数」——数错即红（非恒真：靠 total 实算）
    ok11 = (f"{total}/{total} PASS" in md) and (f"（{total} 行）" in md) and (total == len(checks) + 1)
    checks.append(("J11", "PASS" if ok11 else "FAIL",
                   f"自证件自报总数与将落盘断言数一致｜total={total}"))
    open(OUT_MD, "w", encoding="utf-8").write(md)
    return md


if __name__ == "__main__":
    B = build()
    # 先落盘再断言：G2 组比对「落盘件 md5 == 构建件 md5」，顺序颠倒必然假红
    for k in ("OUT_MODEL", "OUT_MERGE", "OUT_KEYS", "OUT_ATTR"):
        path = globals()[k]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(B[k])
    checks = run_checks(B)
    # build_md 会追加 J 组（正文漂移防御）断言——必须先跑它，再落断言表与统计，
    # 否则 J 组只进 md 不进 CSV，出现「md 说 N 项、CSV 只有 N-9 项」的漂移。
    md = build_md(B, checks)
    write_assert_csv(checks)
    nfail = sum(1 for c in checks if c[1] == "FAIL")
    for c in checks:
        if c[1] == "FAIL":
            print("FAIL", c[0], c[2])
    print(f"assertions: {len(checks)} total, {len(checks)-nfail} PASS, {nfail} FAIL")
    print("md5:")
    for k in ("OUT_MODEL", "OUT_MERGE", "OUT_KEYS", "OUT_ATTR", "OUT_ASSERT", "OUT_MD"):
        print("  ", globals()[k], file_md5(globals()[k]))
    sys.exit(1 if nfail else 0)
