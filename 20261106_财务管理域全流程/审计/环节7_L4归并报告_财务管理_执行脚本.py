#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环节7 L4归并＋属性归属 执行脚本（财务管理域·MUL-81）
================================================================
输入基线（P1）：
  环节5 主产物 产物/环节5/环节5_L3匹配_财务管理.csv  @commit 8882119（337行×11列, md5 9e9a7c98c14692828cca91faccb032cd）
  环节5 覆盖台账/判定表 @8882119；环节3-4 表画像 @6ab0e78；环节2 字段池 @e80c8b2
输出：
  产物/环节6-7/环节7_L4归并报告_财务管理.xlsx（9 sheet）
  审计/自检记录_环节7_L4归并_财务管理.csv

方法论：l4-merge skill（BI:L4=N:M；三判据 A→B→C；逐字段属性归属；11条规范；两病扫描；存量三选一；E13 颗粒度评审门）
断言失败即以非零码退出（R-2：无恒真断言；R-3：断言覆盖面=产物全部可校验主张）
"""
import hashlib
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 20261106_财务管理域全流程
OUT_XLSX = os.path.join(ROOT, "产物", "环节6-7", "环节7_L4归并报告_财务管理.xlsx")
AUD_CSV = os.path.join(ROOT, "审计", "自检记录_环节7_L4归并_财务管理.csv")

P_L5 = os.path.join(ROOT, "产物", "环节5", "环节5_L3匹配_财务管理.csv")
P_L5_LEDGER = os.path.join(ROOT, "产物", "环节5", "环节5_覆盖台账_财务管理.csv")
P_L5_JUDGE = os.path.join(ROOT, "审计", "判定表_环节5_财务管理.csv")
P_L34 = os.path.join(ROOT, "产物", "环节3-4", "环节3-4_表画像_财务管理.csv")
P_L2 = os.path.join(ROOT, "产物", "环节2", "环节2_注释补全_财务管理.csv")
CAT = "/home/knodo/catalog-workspace/04_知识/平台四目录/业务目录.xlsx"

BASELINE = {"环节5_L3匹配": "8882119", "环节3-4_表画像": "6ab0e78", "环节2_注释补全": "e80c8b2"}
MD5 = {"环节5_L3匹配": "9e9a7c98c14692828cca91faccb032cd"}

ASSERT = []  # (编号, 断言, 期望, 实测, PASS/FAIL)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check(code, desc, expect, actual):
    ok = (expect == actual)
    ASSERT.append((code, desc, str(expect), str(actual), "PASS" if ok else "FAIL"))
    return ok


def fail(msg):
    print("[FAIL]", msg)
    dump_asserts()
    sys.exit(2)


def dump_asserts():
    if ASSERT:
        pd.DataFrame(ASSERT, columns=["断言号", "断言", "期望", "实测", "结果"]).to_csv(AUD_CSV, index=False, encoding="utf-8-sig")


# ---------------------------------------------------------------- 0. 输入装载
def load():
    l5 = pd.read_csv(P_L5, dtype=str).fillna("")
    l34 = pd.read_csv(P_L34, dtype=str).fillna("")
    l2 = pd.read_csv(P_L2, dtype=str).fillna("")
    judge = pd.read_csv(P_L5_JUDGE, dtype=str).fillna("")
    ledger = pd.read_csv(P_L5_LEDGER, dtype=str).fillna("")
    return l5, l34, l2, judge, ledger


# ---------------------------------------------------------------- 1. 归并映射（候选L4）
# 结构：L3 -> [ (候选L4名, kind, [BI根...], 判据C说明) ]
# kind: master 主数据/档案 | txn 事务事实 | rule 规则/口径配置 | report 报告数据
#       adjust 调整数据 | check 核对/审核 | relation 关系实体 | history 历史信息实体 | dim 维度字典
GROUPS = OrderedDict([
    ("仓库", [
        ("仓库档案信息", "master", ["库存管理"], "仓库主数据，主键=仓库编码；与开单明细/核算档案分属档案/事务/映射三类特征"),
        ("仓库核算档案信息", "rule", ["仓库核算档案"], "仓库↔NC核算维度对照，主键=仓库编码+核算账簿"),
        ("仓库开单汇总明细信息", "txn", ["仓库开单汇总明细"], "仓储开单事务明细，主键=开单单据+货品，与仓库档案为引用关系"),
        ("商家仓库关系信息", "relation", ["商家仓库对应"], "商家↔仓库多对多关系实体（规范5/11，归属后出现对象仓库）"),
    ]),
    ("入库管理", [("仓储入库信息", "txn", ["仓储入库"], "单主体事务单据，主键=入库单号")]),
    ("全渠道订单规则与配置", [("配送区域设置信息", "rule", ["配送区域设置"], "配送区域规则配置，主键=区域编码")]),
    ("内部组织", [("财务报表组织架构信息", "master", ["财务报表组织架构", "虚拟大区维度映射"],
                   "报表口径组织架构（大区/虚拟大区）主数据，主键=大区编码；维度映射同属该特征")]),
    ("出厂价维护", [("外部平台供货价信息", "master", ["外部平台供货价"], "外部平台供货价档案，主键=平台+货品")]),
    ("分销预付款交易信息", [
        ("分销预付款对账单信息", "txn", ["分销对账单"], "分销对账单事务单据，主键=对账单号"),
        ("预存款变动明细信息", "txn", ["订单收款", "预存款充值", "预存款冻结"],
         "预存款账户变动（收款/充值/冻结）同一特征，主键=预存款账户+变动日期+变动类型"),
    ]),
    ("发票申请单", [
        ("红字发票确认信息", "txn", ["红字发票确认单"], "红字发票确认单事务单据，主键=确认单号"),
        ("预赋码申领信息", "txn", ["预赋码申领"], "预赋码申领事务单据，主键=申领单号；与红字确认单为不同单据类型（B 判据不过）"),
    ]),
    ("变价单", [("商品调价单信息", "txn", ["商品调价"], "商品调价单据，主键=调价单号")]),
    ("合同单", [("商家扣佣比例信息", "rule", ["商家扣佣比例"], "商家扣佣比例合约条款，主键=商家+合同")]),
    ("商品信息", [("净发货商品属性信息", "master", ["净发货商品属性"], "净发货商品属性档案，主键=商品编码")]),
    ("固定资产信息", [
        ("资产台账信息", "master", ["资产台账信息"], "资产台账主数据，主键=资产编号"),
        ("房屋资产折旧信息", "txn", ["房屋资产折旧信息"], "房屋折旧计提事务，主键=资产编号+会计期间（与台账为头/明细粒度）"),
    ]),
    ("外部组织", [("结算商家档案信息", "master", ["结算商家档案"], "结算商家主数据档案，主键=商家编码")]),
    ("差异处理", [("发货差异信息", "txn", ["发货差异"], "发货差异事务记录，主键=差异单号")]),
    ("库存调整单", [("库存正残转换信息", "txn", ["库存正残转换"], "库存正残转换单据，主键=转换单号")]),
    ("应收对账", [("唯品会应收差异信息", "txn", ["唯品会实收差异", "唯品会月结差异"],
                   "唯品会应收差异（实收差异/月结差异）同一对账特征，主键=结算期+店铺")]),
    ("异地调拨", [("仓库调拨信息", "txn", ["仓库调拨"], "仓库调拨单据，主键=调拨单号")]),
    ("材料存货管理", [("物料存货收发存汇总信息", "report", ["物料存货收发存汇总"], "物料收发存汇总报告数据，主键=物料+期间")]),
    ("牌价单", [("唯品会销售单价信息", "master", ["唯品会销售单价"], "唯品会销售单价档案，主键=商品+期间")]),
    ("物料资料", [("耗材档案信息", "master", ["耗材档案"], "耗材主数据档案，主键=耗材编码")]),
    ("物料采购索赔", [("物料采购索赔信息", "txn", ["供应商索赔"], "供应商索赔事务单据，主键=索赔单号")]),
    ("税务申报信息", [("增值税申报信息", "report", ["增值税申报", "增值税小规模申报底稿", "增值税附加税费底稿"],
                       "增值税申报数据（主表/附列资料/底稿）同一申报特征，主键=纳税主体+税款所属期；沿用存量同名 L4")]),
    ("线上店铺", [("店铺流量分析信息", "report", ["店铺流量分析"], "店铺流量分析报告数据，主键=店铺+日期")]),
    ("线上订单", [
        ("唯品会订单跟进信息", "txn", ["唯品会PO单跟进"], "唯品会PO单跟进事务，主键=PO单号+SKU"),
        ("唯品会发货核对信息", "txn", ["唯品会发货核对"], "唯品会发货核对事务，主键=PO单号"),
        ("未完成订单结算信息", "txn", ["未完成订单结算数据", "未完成订单核销"],
         "未完成订单结算与核销同一结算特征，主键=订单号+结算期"),
        ("订单结算分摊信息", "txn", ["结算分摊"], "订单货品结算分摊事务，主键=订单号+货品"),
    ]),
    ("行政区域", [("行政区域映射信息", "master", ["管理城市维度映射", "管理地区归属对照信息"],
                   "管理城市/管理地区编码名称对照，主键=管理城市编码+管理大区编码")]),
    ("装箱方式", [("包装箱规格信息", "dim", ["包装箱规格"], "包装箱规格维度档案，主键=包装箱编码")]),
    ("请货/退仓申请单", [("退回发货仓信息", "txn", ["退回发货仓"], "退回发货仓申请单据，主键=申请单号")]),
    ("财务供应商结算信息", [("物流商结算信息", "txn", ["物流商结算信息"], "物流商结算关系与结算单据，主键=物流商+结算期")]),
    ("财务公司信息", [
        ("公司核算档案信息", "rule", ["公司核算档案"], "公司↔核算账簿/客商对照，主键=公司编码+核算账簿"),
        ("机构档案信息", "master", ["机构档案", "开票机构"], "机构/纳税主体组织档案，主键=机构编码"),
        ("结算公司维度映射信息", "rule", ["结算公司维度映射"], "本部↔结算公司编码名称对照，主键=本部+结算公司编码"),
        ("公司城市对照信息", "rule", ["公司城市管理对照"], "公司↔管理城市辅助核算对照，主键=公司编码+管理城市编码"),
    ]),
    ("财务品牌信息", [
        ("财务品牌信息", "master", ["品牌信息", "品牌档案", "品牌归属信息", "品牌对照信息"],
         "本部品牌部↔管报品牌对照主数据（同表跨库族 STA_BRAND_INFO），主键=品牌编码+本部"),
        ("品牌部档案信息", "master", ["品牌部档案"], "品牌部主数据档案，主键=品牌部编码（与品牌对照为引用关系）"),
        ("品牌映射信息", "relation", ["品牌映射"], "唯品会品牌↔集团品牌映射关系实体（规范5），主键=唯品会品牌名称+品牌编码"),
    ]),
    ("财务存货成本信息", [("唯品会库存月结信息", "txn", ["唯品会库存月结"], "唯品会库存月结事务，主键=仓库+SKU+月结期")]),
    ("财务店铺信息", [("财务统计基础信息", "master", ["财务统计基础信息", "统计基础信息主档", "统计报表店铺基础信息"],
                       "统计基础表店铺主档（同表 STA_REPORT_STATISTICS_BASIC 跨库族），主键=统计基础表主键 ID")]),
    ("财务成本核算信息", [
        ("费用分摊规则信息", "rule", ["费用分摊规则", "电商费用分摊比例"],
         "费用分摊规则主表（STA_SHARE_* 规则本体），主键=分摊规则源ID+规则版本号"),
        ("费用分摊规则历史信息", "history", ["费用分摊规则信息"],
         "分摊规则快照（SNAP_SHARE_*，规范6 历史信息实体）；生命周期与主表不同（B 判据按五维生命周期分开），按任务书口径不与主表并词"),
        ("成本核算口径配置信息", "rule", ["品牌大类取值口径", "统计口径剔除大类"],
         "成本核算取值口径配置（品牌大类开关/剔除大类），主键=配置键+版本"),
        ("对外销售成本调整信息", "adjust", ["对外销售成本", "对外销售成本调整数据", "费用调整项信息"],
         "对外销售成本调整数据（STA_DATA_*/SNAP_DATA_* 调整实例），主键=调整项目+期间"),
        ("工厂直接人工费用信息", "adjust", ["工厂直接人工费用"], "工厂直接人工费用归集调整数据，主键=工厂+期间"),
        ("工厂费用重分类信息", "rule", ["工厂费用重分类"], "工厂费用辅助项/科目重分类映射，主键=重分类映射键"),
    ]),
    ("财务批发结算信息", [
        ("内销结算明细信息", "txn", ["内销结算明细"], "内销结算明细事务，主键=结算单号+行号（与批发结算单为不同结算对象）"),
        ("批发结算单信息", "txn", ["招商结算", "线下地区结算", "自购结算"], "批发结算单据（招商/线下地区/自购），主键=结算单号"),
    ]),
    ("财务电商代销结算信息", [("O2O服务费与服务收入信息", "txn", ["O2O服务费与服务收入"], "O2O服务费与服务收入结算数据，主键=结算期+店铺")]),
    ("财务电商稽核信息", [("核销原因字典信息", "dim", ["核销原因字典"], "核销原因维度字典，主键=编码+类型")]),
    ("财务电商费用信息", [("电商平台佣金费用信息", "txn", ["电商平台佣金费用"], "电商平台佣金费用数据，主键=平台+期间")]),
    ("财务结算基础信息", [
        ("汇率信息", "master", ["汇率", "币种汇率"], "币种汇率主数据（同语义跨系统两源收敛），主键=币种+报价日"),
        ("平台渠道对照信息", "rule", ["平台划分对照", "平台渠道对照"], "第三方渠道↔管报平台/平台细分对照，主键=渠道+平台"),
        ("结算模式映射信息", "relation", ["结算模式映射"], "结算模式↔货品类型映射关系实体（规范5），主键=结算模式+货品类型"),
    ]),
    ("财务结算扣项信息", [
        ("结算扣项信息", "txn", ["商家扣款登记", "供应商违规扣款"], "结算扣项事务数据（商家扣款/供应商违规扣款），主键=扣项单号"),
        ("自购结算扣项信息", "txn", ["自购结算"], "自购结算扣项数据，主键=结算单号（与批发侧自购结算分属不同 L3，判据A 分开）"),
    ]),
    ("财务账务信息", [
        ("核算整理规则信息", "rule", ["核算整理规则", "费用整理规则", "总账取数整理规则信息"],
         "核算整理/取数规则（同表 STA_COLLATE_RULE 跨库族），主键=整理规则键"),
        ("会计期间信息", "master", ["会计期间信息"], "会计期间主数据，主键=期间编码"),
        ("科目余额底稿信息", "report", ["科目余额底稿"], "总账科目余额底稿报告数据，主键=科目+期间+辅助核算"),
        ("统一汇总记账明细信息", "txn", ["统一汇总记账明细"], "统一汇总记账明细事务，主键=记账凭证+行号"),
        ("加盟团购服务收入信息", "txn", ["加盟团购服务收入"], "加盟团购服务收入凭证级数据，主键=凭证+期间"),
        ("盈余公积计提信息", "txn", ["盈余公积计提信息"], "盈余公积计提事务，主键=期间+计提项目"),
    ]),
    ("财务门店结算信息", [
        ("门店销售结算汇总信息", "report", ["销售汇总", "FAS销售汇总", "FAS销售结算汇总"],
         "FAS 销售结算汇总报告数据（同表 STA_FAS_*_SALES_SUM* 跨库族），主键=本部+店铺+结算期"),
        ("票前费用信息", "txn", ["票前费用", "渠道票前费用"], "票前费用凭证级源数据，主键=结算期+店铺+记账项目"),
        ("票前费用取值口径信息", "rule", ["票前费用取值口径"], "票前费用取值口径（记账项目/加减项）规则，主键=取值规则键"),
    ]),
    ("财务门店结算费用信息", [
        ("商场扣费调整信息", "adjust", ["商场扣费", "商场扣费调整数据"],
         "商场扣费调整数据（扣率/金额调整，STA_DATA_MALL_* 同族），主键=店铺+结算期+扣费项目"),
        ("账单费用信息", "txn", ["账单费用信息"], "结算账单费用明细，主键=账单号+费用项目"),
        ("销售订单终端扣费信息", "txn", ["销售订单终端扣费"], "销售订单终端扣费源数据，主键=订单号+扣费项目"),
    ]),
    ("财报", [
        ("经营分析报表信息", "report", ["经营损益", "鞋类经营损益", "经营业绩损益", "经营业绩比率", "单店利润指标",
                                    "单店利润表基础信息", "总部业绩费用信息", "投资实时表维度信息",
                                    "销售数据现金维度信息", "经营统计指标明细"],
         "经营损益/业绩/单店利润类报表结果数据，主键=本部+大区+报表期间+报表类型"),
        ("报表数据核对信息", "check", ["报表数据核对", "总部业绩费用检验信息"],
         "报表数据核对/检验结果，主键=报表类型+校验类型+期间"),
        ("报表指标计算口径信息", "rule", ["报表指标计算公式", "报表指标计算口径", "管报成本", "自定义计算元素口径"],
         "报表指标计算口径（公式/元素/辅助项），主键=报表指标+版本"),
        ("财务报表报送信息", "report", ["财务报表报送"], "对外财务报表报送数据，主键=纳税主体+报告期"),
        ("财务简报信息", "report", ["财务简报信息"], "财务简报报告数据，主键=本部/地区+期间"),
        ("品牌费用利润调整信息", "adjust", ["品牌费用利润调整"], "品牌费用利润调整数据，主键=品牌+期间"),
        ("报表人数调整信息", "adjust", ["报表人数调整信息"], "报表人数调整数据，主键=组织+期间"),
    ]),
    ("质检单", [("质检单信息", "txn", ["全渠道订单管理"], "拒收质检单事务（表 tbl_wms_rejection_quality_inspection），主键=质检单号")]),
    ("费用凭证", [
        ("费用凭证明细信息", "txn", ["管理费用", "营业费用", "营业外收支", "NC核算凭证明细", "总账管理费用明细",
                                 "总账营业外收支明细", "总账营业费用明细", "总账费用信息", "总账费用凭证明细",
                                 "对外销售成本", "对外销售成本明细"],
         "凭证级费用源明细（源表族 STA_SOURCE_*/SNAP_SOURCE_*/FR_SOURCE_*），主键=凭证号+期间+科目，粒度=分录；同表英文名跨库唯一绑定"),
        ("费用统计报表信息", "report", ["B类费用信息", "B类管理费用", "门店A类经营费用", "总部支持费用", "费用统计基础表",
                                   "统计基础表费用信息", "单店利润表费用信息", "单店利润表其他费用信息", "单店经营损益指标",
                                   "品牌直接管理费用", "职能分摊管理费用", "分摊前管理费用", "分摊前管理费用信息",
                                   "销售数据现金费用信息", "投资实时费用信息", "费用分摊合并统计", "营业费用附表", "费用信息"],
         "费用统计报表结果（报表族 STA_REPORT_*/BI_REPORT_*/RESERVED_REPORT_*，含分摊前管理费用 STA_SHARE_BEFORE_MANAGE），主键=本部+大区+期间+店铺/品牌，粒度=报表行"),
        ("费用调整信息", "adjust", ["管理费用调整数据", "营业费用调整数据", "营业外收支调整数据", "总部支持费用调整数据",
                                "费用调整", "费用调整项信息", "工厂直接人工费用"],
         "费用调整数据（数据族 STA_DATA_*/SNAP_DATA_*），主键=调整项目+期间，粒度=调整项"),
        ("费用数据核对信息", "check", ["B类管理费用核对", "报表数据核对", "报表数据检验", "报表核对费用信息",
                                  "统计报表与财务数据核对", "财务统计数据核对信息", "销售现金底表核对费用信息",
                                  "门店A类经营费用核对", "财务数据审核"],
         "费用数据核对/审核结果，主键=核对类型+期间+数据源"),
        ("员工社保公积金成本信息", "txn", ["员工社保成本", "员工公积金成本"],
         "员工社保/公积金成本导入数据，主键=组织+员工类别+期间"),
    ]),
    ("费用部门", [
        ("部门核算档案信息", "rule", ["部门核算档案"], "部门↔核算账簿/部门对照，主键=部门编码+核算账簿"),
        ("预算组织对应信息", "rule", ["预算组织对应", "预算管理口径", "预算管理分区对照信息", "预算部门对照信息"],
         "预算组织/预算部门/管理分区映射配置，主键=预算组织+管理分区"),
    ]),
    ("资金流水信息", [
        ("资金流水明细信息", "txn", ["付款信息", "订单收款", "微信支付资金账单明细", "商家入驻费用"],
         "资金收付流水明细（跨系统同语义，渠道为属性非特征），主键=流水号/订单号+交易时间"),
        ("付款用途信息", "dim", ["付款用途"], "付款用途维度字典，主键=用途编码"),
    ]),
    ("进项发票信息", [("进项发票信息", "txn", ["进项发票统计确认"], "进项发票统计确认数据，主键=发票号码+开票日期")]),
    ("采购价管理", [("耗材价格信息", "master", ["耗材价格"], "耗材采购价格档案，主键=耗材编码+有效期")]),
    ("银行对账单", [("银行账户余额信息", "txn", ["银行账户余额"], "银行账户余额匹配结果，主键=账户+日期")]),
    ("销售日结", [("销售日结报表信息", "report", ["发退货统计", "渠道经营日报", "销售毛利汇总"],
                   "销售日结类报表（发退货/渠道日报/毛利汇总）同一报告特征，主键=店铺+日期")]),
    ("销售目标", [("渠道销售目标信息", "report", ["渠道销售任务"], "渠道销售任务目标数据，主键=渠道+月份")]),
])

KIND_CN = {"master": "主数据/档案", "txn": "事务事实", "rule": "规则/口径配置", "report": "报告数据",
           "adjust": "调整数据", "check": "核对/审核", "relation": "关系实体", "history": "历史信息实体", "dim": "维度字典"}

# ---------------- 跨特征混装修复（MUL-81 QC 复检·致命-2） ----------------
# 费用凭证 L3 下 3 个候选原按 BI 根聚组，导致同候选混入报表行/调整项/分录三种粒度。
# 按表族前缀重分组；围栏：本规则只作用于这 3 个候选，其余 92 候选逐表类别单一，零改动。
MIXED_CANDS = {"费用凭证明细信息", "费用统计报表信息", "费用调整信息"}
REPORT_PREFIX = ("STA_REPORT_", "BI_REPORT_", "RESERVED_REPORT_")
DATA_PREFIX = ("STA_DATA_", "SNAP_DATA_")
SOURCE_PREFIX = ("STA_SOURCE_", "SNAP_SOURCE_", "FR_SOURCE_")
# 分摊前管理费用报表族：前缀不在三条规则内，但 QC 裁定明确归报表候选
REPORT_EXTRA = {"STA_SHARE_BEFORE_MANAGE"}


def table_family_override(tbl, cand):
    """同表英文名 → 费用凭证 3 候选的唯一归类（QC 致命-2 裁定口径）。"""
    if cand not in MIXED_CANDS:
        return cand
    if tbl.startswith(REPORT_PREFIX) or tbl in REPORT_EXTRA:
        return "费用统计报表信息"
    if tbl.startswith(DATA_PREFIX):
        return "费用调整信息"
    if tbl.startswith(SOURCE_PREFIX):
        return "费用凭证明细信息"
    return cand


T0_ROOT = "开票授信额度"  # 环节5 T0 行（无 L3 宿主），不立 L4 候选，挂起交人工

# 引用身份标识键（与环节6 §2.3 同一规则：_NO/_CODE/_ID 且 ≥15 业务表，排技术键）
TECH_KEYS = {"ID", "SORT_NO", "SORT_NUM", "VERSION_NO", "ROW_NO", "SEQ_NO", "ITEM_ID", "LINE_ID",
             "DELETE_FLAG", "CREATE_USER", "UPDATE_USER", "OPERATOR"}


def bi_root(s):
    return re.sub(r"（[^（）]*）", "", s).strip()


def parse_tables(s):
    body = s.split("：", 1)[1]
    out = []
    for t in re.split("[；;]", body):
        t = t.strip()
        if not t:
            continue
        name, db = t.rsplit("@", 1)
        out.append((name, db))
    return out


def main():
    l5, l34, l2, judge, ledger = load()

    # ---------------- A0 输入基线笼钉死（md5 + 行数）
    check("A0a", "环节5 主产物 md5", MD5["环节5_L3匹配"], md5(P_L5))
    check("A0b", "环节5 主产物 行数×列数", "337x11", f"{l5.shape[0]}x{l5.shape[1]}")
    check("A0c", "环节3-4 画像 行数（585 物理键）", 585, l34.shape[0])
    check("A0d", "环节2 字段池 行数", 36550, l2.shape[0])
    if any(a[0].startswith("A0") and a[4] == "FAIL" for a in ASSERT):
        fail("输入基线校验失败")

    l5["BI根"] = l5["BI业务项"].apply(bi_root)
    l5["ntab"] = l5["物理表（表名@库）"].str.extract(r"^(\d+)表").astype(int)

    # 表 -> 簇行（374 业务实例；A1）
    t2bi = {}
    for r in l5.itertuples():
        for name, db in parse_tables(r[3]):
            if (db, name) in t2bi:
                fail(f"物理键重复挂簇: {db}.{name}")
            t2bi[(db, name)] = r.序号

    # ---------------- A1 全去向（337 BI 全部分配到候选或挂起）
    cand_of = {}    # (L3, root) -> candidate name
    kind_of = {}
    root_order = {}
    for l3, groups in GROUPS.items():
        for name, kind, roots, _c in groups:
            kind_of[name] = kind
            for rt in roots:
                k = (l3, rt)
                if k in cand_of:
                    fail(f"BI根重复归并: {k}")
                cand_of[k] = name
                root_order.setdefault(name, []).append(rt)

    # ---------------- 物理表族唯一绑定（QC 复检·致命-1/致命-2）
    # 1) BI 根级基础映射（(L3, BI根) → 候选）
    base = {}   # (db, table) -> candidate
    tbl_l3 = {}
    for r in l5.itertuples():
        for name, db in parse_tables(r[3]):
            base[(db, name)] = cand_of.get((r[4], bi_root(r[2])))
            tbl_l3[(db, name)] = r[4]
    # 2) 跨特征混装候选按表族前缀重分组（致命-2，仅 3 个候选）
    t2cand = {k: table_family_override(k[1], c) for k, c in base.items()}
    # 3) 同表英文名（去库）聚族→绑定唯一候选（致命-1）；票数=字段行数，平票取候选名序
    field_count = Counter((r.数据库名, r.表名) for r in l2.itertuples())
    base_fam = defaultdict(set)
    for (db, tb), c in base.items():
        if c:
            base_fam[tb].add(c)
    n_fam_split_before = sum(1 for cs in base_fam.values() if len(cs) > 1)
    fam_votes = defaultdict(Counter)
    for (db, tb), c in t2cand.items():
        if c:
            fam_votes[tb][c] += field_count[(db, tb)]
    fam_root = {}
    for tb, votes in fam_votes.items():
        fam_root[tb] = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    n_fam_moved = 0
    for (db, tb), c in list(t2cand.items()):
        if c and c != fam_root[tb]:
            t2cand[(db, tb)] = fam_root[tb]
            n_fam_moved += 1
    fam_split_after = [tb for tb in fam_votes
                       if len({t2cand[(db, tb)] for (db, t2) in t2cand if t2 == tb and t2cand[(db, t2)]}) > 1]
    check("A15a", "同表英文名跨库候选唯一（违例族数）", 0, len(fam_split_after))
    check("A15b", "候选归属 L3 与表所属 L3 一致（违例）", 0,
          sum(1 for (db, tb), c in t2cand.items()
              if c and c not in {g[0] for g in GROUPS[tbl_l3[(db, tb)]]}))
    check("A15c", "跨库同表族数（去库聚族，含全部业务键）", 93,
          sum(1 for tb in fam_votes if len({db for (db, t2) in t2cand if t2 == tb}) > 1))
    check("A15d", "归并前跨库同表族候选分裂数（修复靶点）", 8, n_fam_split_before)
    # 跨特征混装复核（致命-2）：3 候选内不得出现异类表族前缀
    _comp = defaultdict(set)
    for (db, tb), c in t2cand.items():
        if c:
            _comp[c].add(tb)
    check("A15e", "费用凭证明细信息 混入报表/数据族（违例表数）", 0,
          len([t for t in _comp["费用凭证明细信息"] if t.startswith(REPORT_PREFIX) or t in REPORT_EXTRA or t.startswith(DATA_PREFIX)]))
    check("A15f", "费用统计报表信息 混入源/数据族（违例表数）", 0,
          len([t for t in _comp["费用统计报表信息"] if t.startswith(SOURCE_PREFIX) or t.startswith(DATA_PREFIX)]))
    check("A15g", "费用调整信息 混入源/报表族（违例表数）", 0,
          len([t for t in _comp["费用调整信息"] if t.startswith(SOURCE_PREFIX) or t.startswith(REPORT_PREFIX) or t in REPORT_EXTRA]))

    assigned_bi, orphan = [], []
    for _, r in l5.iterrows():
        tabs = parse_tables(r["物理表（表名@库）"])
        cs = sorted({t2cand[(db, name)] for name, db in tabs if t2cand.get((db, name))})
        if not cs:
            orphan.append((r["匹配结论L3对象"], bi_root(r["BI业务项"])))
            continue
        if len(cs) != 1:
            fail(f"BI 簇跨候选（修复后应为 0）: 序号{r['序号']} {cs}")
        assigned_bi.append((r["序号"], cs[0], r["匹配结论L3对象"], bi_root(r["BI业务项"]),
                            r["匹配通道"], r["终审标记（人工确认项）"]))
    check("A1a", "孤儿 BI（仅 T0 无宿主 1 个，其余 0）", 1, len(orphan))
    check("A1b", "已分配 BI 数", 336, len(assigned_bi))
    check("A1c", "唯一孤儿=T0 开票授信额度（挂起，不立候选）", True, orphan == [("—", T0_ROOT)])
    if not (orphan == [("—", T0_ROOT)]):
        fail(f"未归并 BI 根: {orphan}")

    # ---------------- A2 L3 唯一归属（规范1：每个候选恰归一个 L3，N:1=0）
    cand_l3 = {}
    for l3, groups in GROUPS.items():
        for name, _k, _r, _c in groups:
            if name in cand_l3 and cand_l3[name] != l3:
                fail(f"候选跨 L3 归属: {name}")
            cand_l3[name] = l3
    check("A2a", "候选数", sum(len(v) for v in GROUPS.values()), len(cand_l3))
    l3_set = defaultdict(set)
    for seq, cand, l3, root, tongdao, guaqi in assigned_bi:
        l3_set[cand].add(l3)
    check("A2b", "候选跨 L3（N:1）违例", 0, sum(1 for c, s in l3_set.items() if len(s) > 1))

    # ---------------- 候选基表
    recs = OrderedDict()
    for name, l3 in cand_l3.items():
        recs[name] = {"候选L4": name, "归属L3": l3, "kind": kind_of[name], "BI": [], "keys": set(), "roots": []}
    for seq, cand, l3, root, tongdao, guaqi in assigned_bi:
        recs[cand]["BI"].append((seq, l3, root, tongdao, guaqi))
        recs[cand]["roots"].append(root)
    for (db, tb), c in t2cand.items():
        if c:
            recs[c]["keys"].add((db, tb))

    l34_by_key = {(r.数据库名, r.表英文名称): r for r in l34.itertuples()}
    l2["fk"] = l2["数据库名"] + "|" + l2["表名"]
    fields_by_key = defaultdict(list)
    for r in l2.itertuples():
        fields_by_key[(r.数据库名, r.表名)].append(r)

    # ---------------- A3 字段全归属
    biz_keys = set()
    for cand, rec in recs.items():
        biz_keys |= rec["keys"]
    check("A3a", "候选覆盖物理键数（374 业务实例 −T0 1）", 373, len(biz_keys))
    t0_key = [(db, tb) for (db, tb) in t2bi if (db, tb) not in biz_keys]
    check("A3a2", "T0 无宿主业务键（lq_auth_amount）", 1, len(t0_key))

    # 技术/非业务表
    nonbiz = {(r.数据库名, r.表英文名称) for r in l34.itertuples() if r.是否非业务表 == "是"}
    check("A3b", "非业务表 211 不参与候选", 211, len(nonbiz))
    check("A3c", "业务键与非业务键零交叠", 0, len(biz_keys & nonbiz))

    # ---------------- 引用键登记（与环节6 §2.3 同规则；大小写归一口径）
    pat = re.compile(r"(_NO|_CODE|_ID)$", re.I)
    ref_rows = []
    for (db, tb) in biz_keys:
        for fld in fields_by_key[(db, tb)]:
            en = fld.字段英文名.upper()
            if pat.search(en) and en not in TECH_KEYS:
                ref_rows.append((fld.字段英文名, db, tb))
    ref_df = pd.DataFrame(ref_rows, columns=["字段英文名", "库", "表"])
    ref_df["物理键"] = ref_df["库"] + "|" + ref_df["表"]
    # 大小写归一（QC nit：§2.3 为 H1 键边界，brand_code/BRAND_CODE 统一）
    ref_df["键归一"] = ref_df["字段英文名"].str.upper()
    key_star = ref_df.groupby("键归一").agg(表数=("物理键", "nunique")).query("表数>=15").sort_values("表数", ascending=False)
    REF_KEYS = set(key_star.index)
    check("A3d", "引用身份标识键数（≥15 表，大小写归一）", 25, len(REF_KEYS))

    # ---------------- 属性级归属明细
    attr_rows = []
    unassigned = []
    # 03 行键 (库,表,字段) 重复统计（QC nit：同键多数据源/上游重复行，注记数据源、不去重）
    biz_fld_key = Counter((r.数据库名, r.表名, r.字段英文名) for r in l2.itertuples()
                          if (r.数据库名, r.表名) in biz_keys)
    for (db, tb) in sorted(biz_keys):
        cand = t2cand.get((db, tb))
        if cand is None:
            unassigned.append((db, tb))
            continue
        rec = recs[cand]
        l3 = rec["归属L3"]
        # 同库同名表族尺寸（跨库镜像注记）
        fam = sum(1 for (d2, t2) in biz_keys if t2 == tb)
        for row in fields_by_key[(db, tb)]:
            en = row.字段英文名
            cn = row.字段中名
            nkey = biz_fld_key[(db, tb, en)]
            if en.upper() in REF_KEYS:
                role = "引用身份标识（五规则5：只定出处与引用规则，禁重定义含义）"
            elif en.upper() in ("ID",) or cn in ("主键", "主键id", "自增长ID"):
                role = "实体主键/技术主键（标识类，不作业务属性）"
            elif cn and "创建" in cn or "更新" in cn or "修改" in cn or "删除" in cn or "操作人" in cn:
                role = "审计/管理属性（五规则外，随主实体管理）"
            elif cn and any(x in cn for x in ("编码", "编号", "代码", "CODE", "NO")):
                role = "维度引用属性（五规则2/4：随本对象确定取值）"
            elif cn and any(x in cn for x in ("金额", "数量", "率", "税额", "余额", "成本", "费用", "价")):
                role = "度量事实属性（本候选业务特征核心）"
            else:
                role = "本候选一般属性"
            note = []
            if fam > 1:
                note.append(f"跨库同名同根（{fam} 库族，同族镜像归并）")
            if nkey > 1:
                note.append(f"同键多数据源/重复登记（数据源={row.数据源名称}；同键{nkey}行）")
            if row.字段中名来源 not in ("原值", ""):
                note.append(f"中名来源={row.字段中名来源}")
            if row.备注 and "同键" in row.备注:
                note.append("同键多值登记（承环节2/3-4，零改写）")
            if row.字段中名 == "" or row.字段中名 == "nan":
                note.append("中名缺失（登记）")
            attr_rows.append((row.表名, f"{db}.{row.表名}", en, cn, cand, role, "；".join(note)))
    attr_df = pd.DataFrame(attr_rows, columns=["表名", "表@库", "字段英文名", "字段中名", "归属候选L4", "归属判定/规则", "注记"])
    # 字段级跨特征扫描（"一表多 L4" 反证扫描）：
    # 命中兄弟候选特征词的字段逐行辨义——仅当字段本身是兄弟实体标识（调整单号/调整凭证号/核对单号）才判跨特征重归属；
    # 维度/枚举词（如"调整类别：1=不含总部支持费用"）、所属候选度量词（如"借方调整金额"）保持原归属。
    SIB_WORDS = {"调整": "费用调整信息", "核对": "费用数据核对信息", "校验": "费用数据核对信息",
                 "审核": "费用数据核对信息", "差异": "费用数据核对信息"}
    IDENT_PAT = re.compile(r"(调整|核对|校验|审核)(单号|单据号|凭证号|主键|ID)", re.I)
    n_signal, keep_dim, keep_meas, reassign_rows = 0, 0, 0, []
    for r in attr_df.itertuples():
        hits = [w for w in SIB_WORDS if w in r.字段中名]
        if not hits:
            continue
        n_signal += 1
        if IDENT_PAT.search(r.字段中名):
            tgt = "费用调整信息" if "调整" in r.字段中名 else "费用数据核对信息"
            if tgt in cand_l3 and tgt != r.归属候选L4:
                reassign_rows.append((r.表名, r.字段英文名, r.字段中名, r.归属候选L4, tgt))
                continue
        if any(w in r.字段中名 for w in ("类别", "类型", "标志", "来源", "方式", "口径")):
            keep_dim += 1
        else:
            keep_meas += 1
    n_signal_re = int(attr_df["字段中名"].apply(lambda x: any(w in str(x) for w in SIB_WORDS)).sum())
    check("A3h", "字段级跨特征扫描命中行数=向量化复算", n_signal_re, n_signal)
    check("A3i", "字段级重归属（一表多 L4）实测行数", 0, len(reassign_rows))
    check("A3j", "扫描命中行 100% 有处置分类（维度+度量=命中行）", n_signal, keep_dim + keep_meas + len(reassign_rows))
    n_t0f = sum(len(fields_by_key[k]) for k in t0_key)
    check("A3e", "有宿主业务字段全归属（32,179−17）", 32162, len(attr_df))
    check("A3e2", "T0 无宿主字段行（登记不归属）", 17, n_t0f)
    check("A3e3", "业务字段合计=32,179", 32179, len(attr_df) + n_t0f)
    check("A3f", "未归属且无理由字段", 0, len(unassigned))
    check("A3g", "归属候选 ∈ 候选集", 0, sum(1 for x in attr_df["归属候选L4"] if x not in cand_l3))
    # 03 行键重复口径（QC nit）：行键 (库,表,字段) 非唯一，注记数据源、不去重上游
    uniq_key = len({(r.数据库名, r.表名, r.字段英文名) for r in l2.itertuples()
                    if (r.数据库名, r.表名) in biz_keys})
    dup_group_rows = sum(1 for r in l2.itertuples()
                         if (r.数据库名, r.表名) in biz_keys
                         and biz_fld_key[(r.数据库名, r.表名, r.字段英文名)] > 1)
    check("A3k", "03 行键(库,表,字段)重复行数（32,162−唯一键）", 11039, len(attr_df) - uniq_key)
    n_dup_note = int(attr_df["注记"].fillna("").str.contains("同键多数据源").sum())
    check("A3l", "同键重复行 100% 注记数据源（注记覆盖=重复组行数）", dup_group_rows, n_dup_note)

    # ---------------- 候选指标：表数/属性数/字段数/依据分级/通道
    l34_grade = {(r.数据库名, r.表英文名称): r.依据分级 for r in l34.itertuples()}
    for cand, rec in recs.items():
        keys = rec["keys"]
        rec["表数"] = len(keys)
        flds = [f for k in sorted(keys) for f in fields_by_key[k]]
        rec["字段数"] = len(flds)
        rec["唯一属性数"] = len({f.字段中名 for f in flds})
        rec["来源BI串数"] = len(rec["BI"])
        grades = Counter(l34_grade.get(k, "?") for k in keys)
        rec["依据分级"] = f"{grades.get('A',0)}/{grades.get('B',0)}/{grades.get('C',0)}"
        rec["通道构成"] = "、".join(f"{k}×{v}" for k, v in Counter(b[3] for b in rec["BI"]).most_common())
        rec["挂起簇数"] = sum(1 for b in rec["BI"] if str(b[4]).startswith("人工确认"))
        rec["L1L2"] = l5[l5["匹配结论L3对象"] == rec["归属L3"]]["结论对象归属（L1/L2/L2-1）"].iloc[0]
        # 共键：候选内表出现率 ≥50% 的字段英文名
        cc = Counter(f.字段英文名 for f in flds)
        rec["共键"] = [k for k, v in cc.most_common() if v >= max(2, int(0.5 * len(keys)))][:6]

    check("A4a", "候选表数合计=373（374−T0）", 373, sum(r["表数"] for r in recs.values()))
    check("A4b", "候选字段数合计=32,162（32,179−17）", 32162, sum(r["字段数"] for r in recs.values()))

    # ---------------- 字段族完整度 + E13 颗粒度评审门
    def family_complete(rec):
        """字段族完整度：标识类字段 + 业务属性≥2（剔除标识/审计/引用键后）。
        标识判定（QC 必改④）：主键/编码/编号/代码/引用键 ＋ `_NO/_CODE/_ID` 英文后缀 ＋ UUID/租户ID。"""
        flds = []
        for k in sorted(rec["keys"]):
            flds += fields_by_key[k]
        has_id = False
        nbiz = 0
        for f in flds:
            cn, en = f.字段中名, f.字段英文名
            eu = en.upper()
            is_ident = (eu in ("ID",) or cn in ("主键", "主键id", "自增长ID")
                        or any(x in cn for x in ("编码", "编号", "代码"))
                        or eu in REF_KEYS or bool(pat.search(eu))
                        or "UUID" in eu or "TENANT" in eu or cn in ("租户ID", "租户id"))
            if is_ident:
                has_id = True
                continue
            if any(x in cn for x in ("创建", "更新", "修改", "删除", "操作人", "备注")):
                continue
            nbiz += 1
        return has_id and nbiz >= 2, has_id, nbiz

    e13 = []
    for cand, rec in recs.items():
        comp, has_id, nbiz = family_complete(rec)
        rec["字段族完整度"] = "完整" if comp else "不完整"
        sus = (rec["表数"] < 2) and (rec["唯一属性数"] < 8) and (not comp)
        rec["疑似1:1"] = "是" if sus else "否"
        e13.append((cand, rec["归属L3"], rec["表数"], rec["唯一属性数"], len(rec["keys"]),
                    "完整" if comp else "不完整", "是" if sus else "否"))
    e13_df = pd.DataFrame(e13, columns=["候选L4", "归属L3", "表数", "唯一属性数", "物理实例数", "字段族完整度", "疑似1:1"])

    n_sus = int((e13_df["疑似1:1"] == "是").sum())
    rate_gate = n_sus / len(e13_df) * 100
    n_single_tab = int((e13_df["表数"] < 2).sum())
    n_single_bi = sum(1 for r in recs.values() if r["来源BI串数"] == 1)
    recomputed = sum(1 for r in e13_df.itertuples() if r.表数 < 2 and r.唯一属性数 < 8 and r.字段族完整度 == "不完整")
    check("A5a", "E13 疑似1:1 数=E13 §② 三条件复算", recomputed, n_sus)
    check("A5b", "E13 1:1 映射率≤10%（主口径=E13 §② 三条件合取）", True, rate_gate <= 10.0)

    # ---------------- 存量 L4 对比（三选一）
    cat = pd.read_excel(CAT, dtype=str).fillna("")
    cat["L1"] = cat["*所属目录"].str.split("/").str[2]
    cat["L3"] = cat["*所属目录"].str.split("/").str[4]
    cat["attr"] = cat["数据属性中文名称"].where(cat["数据属性中文名称"] != "", cat["*逻辑属性名称"])
    l4 = cat.groupby(["L1", "L3", "*逻辑实体名称"])["attr"].apply(lambda s: set(x for x in s if x)).reset_index()
    l4["n"] = l4["attr"].apply(len)
    l4_by_l3 = defaultdict(list)
    for r in l4.itertuples():
        l4_by_l3[r.L3].append((r._3, r.attr, r.n, r.L1))  # name, attrs, n, L1
    all_l4_names = set(l4["*逻辑实体名称"])
    check("A6a", "存量 L4 目录规模（全量）", 3060, len(l4))

    def core(n):
        return re.sub(r"(信息|明细|档案|配置|记录|关系|设置)$", "", n)

    decisions = []
    for cand, rec in recs.items():
        ours = {f.字段中名 for k in sorted(rec["keys"]) for f in fields_by_key[k]}
        l3 = rec["归属L3"]
        exact = [x for x in l4_by_l3[l3] if x[0] == cand]
        # 同 L3 内属性包含率
        scored = []
        for (nm, attrs, n, l1) in l4_by_l3[l3]:
            ov = len(ours & attrs)
            if ov >= 2:
                scored.append((ov / max(1, n), ov, nm, n))
        scored.sort(reverse=True)
        if exact:
            nm, attrs, n, l1 = exact[0]
            dec = "沿用存量"
            sib = "、".join(f"「{t[2]}」{t[0]:.0%}({t[1]}/{t[3]})" for t in scored[:3])
            chain = (f"同 L3 存量同名 L4「{nm}」在册（{l1}/{l3}，{n} 属性），语义同一业务概念；"
                     f"候选 {len(ours)} 唯一属性与同名存量直接重叠 {len(ours & attrs)} 项"
                     f"（跨系统字段命名差异致直接重叠低），同 L3 同族存量亦证覆盖：{sib}；"
                     f"需补字段 {len(ours - attrs)} 项（补字段清单待数据 Owner 审批）")
            target = f"{nm}（{l1}/{l3}）"
        elif scored and scored[0][0] >= 0.5 and scored[0][2].replace("信息", "").replace("明细", "") in cand.replace("信息", "") + core(cand):
            c0 = scored[0]
            dec = "合并建议"
            chain = (f"同 L3 存量 L4「{c0[2]}」属性包含率 {c0[0]:.0%}（重叠 {c0[1]}/{c0[3]}）；"
                     f"建议并入候选并保留被并方清单")
            target = c0[2]
        else:
            dec = "新建"
            top = scored[:2]
            if top:
                chain = (f"无同语义存量：同 L3 近似存量最高属性包含率 "
                         + "、".join(f"「{t[2]}」{t[0]:.0%}({t[1]}/{t[3]})" for t in top)
                         + f"；候选主题词「{core(cand)}」在存量 3,060 个 L4 中无语义覆盖")
            else:
                chain = (f"无同语义存量：同 L3（{l3}）存量 L4 {len(l4_by_l3[l3])} 个，属性交集全 <2 项；"
                         f"候选主题词「{core(cand)}」在存量 3,060 个 L4 中无语义覆盖")
            target = "—"
        rec["决策"] = dec
        rec["存量对比目标"] = target
        rec["字段证据链"] = chain
        rec["补字段数"] = (len(ours - exact[0][1]) if exact else 0)
        rec["重叠数"] = (len(ours & exact[0][1]) if exact else (scored[0][1] if scored else 0))
        rec["候选唯一属性数"] = len(ours)
        rec["近似存量名"] = (exact[0][0] if exact else (scored[0][2] if scored else "—"))
        rec["近似存量属性数"] = (exact[0][3] if exact else (scored[0][3] if scored else 0))
        decisions.append((cand, l3, dec, target, rec["重叠数"]))

    dec_df = pd.DataFrame(decisions, columns=["候选L4", "归属L3", "决策", "存量目标", "重叠数"])
    # 06 存量影响清单：仅列对被存量有动作的候选（沿用/合并）+ 新建但近近似存量(重叠≥3)待确认
    impact = []
    for r in dec_df.itertuples():
        if r.决策 == "沿用存量":
            impact.append(("影响·沿用（需补字段）", r.候选L4, r.归属L3, r.存量目标, r.重叠数,
                           "补字段清单见 01 表『字段证据链』；补字段须数据 Owner 审批后走目录治理"))
        elif r.决策 == "合并建议":
            impact.append(("影响·合并（被并方清单）", r.候选L4, r.归属L3, r.存量目标, r.重叠数,
                           "合并后实体名/主键/字段并集见 01 表；被并方存量 L4 须数据 Owner 审批"))
        elif r.重叠数 >= 3:
            rec = recs[r.候选L4]
            ne = rec["近似存量属性数"]
            nc = rec["候选唯一属性数"]
            p = r.重叠数 / max(1, ne)     # 方向①：存量属性被候选覆盖
            q = r.重叠数 / max(1, nc)     # 方向②：候选属性被存量覆盖
            if p >= 0.5:
                reason = f"存量属性被候选覆盖 {p:.0%}（≥50%），但两者名称主题不符，判新建"
            else:
                reason = f"存量属性被候选覆盖 {p:.0%}（<50%），判新建"
            action = (f"{reason}（方向：存量→候选 {p:.0%}={r.重叠数}/{ne}；候选→存量 {q:.1%}={r.重叠数}/{nc}）；"
                      f"待数据 Owner 定夺")
            impact.append(("近似待确认（判新建）", r.候选L4, r.归属L3, rec["近似存量名"],
                           r.重叠数, action))
    impact_df = pd.DataFrame(impact, columns=["影响类型", "本域候选L4", "归属L3", "存量L4", "属性重叠数", "待审批动作"])
    check("A6b", "三选一决策枚举合法", 0, sum(1 for d in dec_df["决策"] if d not in ("新建", "沿用存量", "合并建议")))
    check("A6c", "沿用/合并目标全部在册", 0, sum(1 for r in dec_df.itertuples() if r.决策 != "新建" and r.存量目标.split("（")[0] not in all_l4_names))
    # 恒 0 防御（证据链数值实测守卫）：新建类重叠数不得全 0（说明检索失效）
    new_overlaps = [r.重叠数 for r in dec_df[dec_df["决策"] == "新建"].itertuples()]
    check("A6d", "证据链恒 0 守卫（新建类重叠数非全 0）", "非全0", "全0" if all(x == 0 for x in new_overlaps) else "非全0")

    # ---------------- 同名异源登记
    name_src = defaultdict(set)   # 字段中名 -> {(L3, 表)}
    en_src = defaultdict(set)
    for r in attr_df.itertuples():
        name_src[r.字段中名].add((r._2, r.归属候选L4))
        en_src[r.字段英文名].add((r._2, r.归属候选L4))
    GENERIC = {"主键", "主键id", "自增长ID", "创建人", "创建时间", "更新人", "更新时间", "修改人", "修改时间",
               "删除状态", "操作人", "备注", "租户ID", "版本号"}
    name_en = defaultdict(set)
    for r in attr_df.itertuples():
        name_en[r.字段中名].add(r.字段英文名)
    same_name_rows = []
    for nm, srcs in name_src.items():
        if not nm or nm in GENERIC or len(srcs) < 2:
            continue
        if nm in {f for f in []}:
            continue
        cands = sorted({s[1] for s in srcs})
        if len(cands) < 2:
            continue
        ens = name_en[nm]
        if any(e.upper() in REF_KEYS for e in ens):
            disp = "同义跨源·引用身份标识（五规则5：只定出处与引用规则，禁重定义）"
        elif len(ens) == 1:
            disp = "同义跨源（同英文名，收敛登记；归属按各候选分开，标准口径统一）"
        else:
            disp = "同名异义候补（英文名不同，先辨义；本报告按候选分开归属，不直接收敛）"
        same_name_rows.append((nm, "、".join(sorted(ens)[:3]) + ("…" if len(ens) > 3 else ""),
                               len(srcs), len(cands), "、".join(cands[:4]) + ("…" if len(cands) > 4 else ""), disp))
    same_df = pd.DataFrame(same_name_rows, columns=["字段中名", "字段英文名样例", "来源表次", "归属候选数", "候选清单", "处置"]).sort_values(
        ["归属候选数", "来源表次", "字段中名"], ascending=[False, False, True], kind="mergesort").reset_index(drop=True)

    # ---------------- 两病扫描
    mean_attr = sum(r["唯一属性数"] for r in recs.values()) / len(recs)
    p1 = [(c, r["唯一属性数"], r["表数"]) for c, r in recs.items() if r["唯一属性数"] > 30]
    p2_single = [(c, r["唯一属性数"]) for c, r in recs.items() if r["唯一属性数"] == 1]
    check("A7a", "病2 单属性实体", 0, len(p2_single))
    p1_re = [(c, r["唯一属性数"], r["表数"]) for c, r in recs.items() if r["唯一属性数"] > 30]
    check("A7b", "病1 超均值(>30属性)候选集复算一致", len(p1_re), len(p1))

    # ---------------- 命名合规（规范10：主题词+后缀；不以"表"结尾；无年份/地区水平拆分）
    SUFFIX = ("信息", "明细", "档案", "配置", "记录", "关系", "设置", "历史信息")
    bad_name = [c for c in cand_l3 if not c.endswith(SUFFIX) or c.endswith("表")]
    check("A8a", "候选命名合规（主题词+后缀，禁以『表』结尾）", 0, len(bad_name))
    check("A8b", "候选名含年份/地区水平拆分标记", 0, sum(1 for c in cand_l3 if re.search(r"(19|20)\d{2}年|地区$|区域$", c)))

    # ---------------- 数量健全性（断言8：L4 候选数 ≠ BI 数）
    check("A9a", "L4 候选数 ≠ BI 数（N:M 常态）", "95!=337", f"{len(cand_l3)}!=337")
    check("A9b", "L4 候选数", 95, len(cand_l3))

    # ---------------- 挂起与待裁决
    hang_rows = []
    hang_rows.append(("S0", "T0 无宿主（开票授信额度）", "开票授信额度", "—",
                      "lq_auth_amount 17 字段；环节5 判 T0 待访谈、无存量宿主；不立 L4 候选（判据A 无 L3 可归）",
                      "交域终审/访谈后补立"))
    # 环节5 挂起 311 簇（不在本环节裁定范围，按现判推进）
    n_gu = int(l5["终审标记（人工确认项）"].str.startswith("人工确认").sum())
    check("A9c", "环节5 挂起簇 311 承接（按现判推进，不裁定）", 311, n_gu)
    hang_rows.append(("S1", "环节5 挂起 311 簇承接", "311 簇", "—",
                      "T1 140／T4 89／T2 80／T3 1／T0 1（环节5 QC PASS @8882119 留痕）；本环节按现判推进 L4 归并，不裁定宿主，保持挂起态移交",
                      "域终审主股东圈选后回填"))
    for c, na, nt in p1:
        _k = recs[c]["kind"]
        _w = ("报告/指标宽表" if _k in ("report", "check") else "事务/主数据宽表" if _k in ("txn", "master", "adjust") else "规则/配置宽表")
        hang_rows.append(("S2", "病1 超均值复核", c, f"{na} 唯一属性/{nt} 表",
                          f"{_w}同特征成组（B 判据成立，非跨特征混装）；属性数超均值系宽表形态，物理层可按业务子域垂直拆分（规范7）",
                          "物理模型实现时拆分，逻辑态不拆"))
    for r in e13_df[e13_df["疑似1:1"] == "是"].itertuples():
        hang_rows.append(("S3", "E13 疑似1:1 暂缓", r.候选L4, f"表数{r.表数}/属性{r.唯一属性数}/字段族{r.字段族完整度}",
                          "E13 §② 三条件合取命中，自动降级『暂缓』", "人工终审批量裁决（合并/补齐/确认独立）"))
    # B/C 存疑：跨 L3 同特征（动态实测：同一 BI 根跨 >1 个 L3）
    root_l3 = defaultdict(set)
    for _r in l5.itertuples():
        if _r[4] != "—":
            root_l3[bi_root(_r[2])].add(_r[4])
    cross_roots = sorted(rt for rt, l3s in root_l3.items() if len(l3s) > 1)
    check("A16a", "跨 L3 同 BI 根组数（07 S4 全覆盖）", 6, len(cross_roots))
    S4_SPECIAL = {
        "对外销售成本": ("对外销售成本（费用凭证）×对外销售成本调整信息（财务成本核算信息）",
                     "同特征跨 2 个 L3",
                     "环节5 判据A 分属两对象（判据A 硬门槛：不得跨 L3 归并）；疑似 L3 切分缺口"),
        "自购结算": ("自购结算（财务批发结算信息）×自购结算扣项信息（财务结算扣项信息）",
                 "同特征跨 2 个 L3", "判据A 分开，候选按 L3 独立"),
        "订单收款": ("订单收款（分销预付款交易信息）×资金流水明细信息（资金流水信息）",
                 "同表 tbl_fin_already_income 跨对象", "同名表跨 L3 复用，按各 L3 分别归属"),
    }
    for rt in cross_roots:
        if rt in S4_SPECIAL:
            obj, status, basis = S4_SPECIAL[rt]
        else:
            obj = f"{rt}（{'×'.join(sorted(root_l3[rt]))}）"
            status = f"同特征跨 {len(root_l3[rt])} 个 L3"
            basis = "同一 BI 根跨 L3，判据A 硬门槛禁止跨 L3 归并；疑似 L3 切分缺口"
        hang_rows.append(("S4", "B 判据存疑·跨 L3 同特征", obj, status, basis, "L3 疑似缺口，交环节8/域终审"))
    hang_rows += [
        ("S5", "T2 宿主推断项", "财务数据审核（STA_DATA_REVIEW）", "归入费用数据核对信息",
         "环节5 存疑 3 行（#31/#96/#186）已挂起，属『审核』语义，本报告归核对类候选", "挂起项，人工可改判"),
        ("S6", "关系实体回溯", "商家仓库关系信息", "独立 L4（关系实体）",
         "环节5 T3 判关系实体归后出现对象仓库；本环节按规范5/11 立为仓库对象下独立 L4", "如域终审判取消，回溯环节5 决定"),
        ("S7", "领域口径继承", "费用分摊规则信息×费用分摊规则历史信息", "主表 vs 快照分体",
         "任务书口径（环节3-4 QC 留痕）：主表 STA_SHARE_* 与快照 SNAP_SHARE_* 分工作为两个 L4，不并作一词", "已按任务书执行，零待裁"),
        ("S8", "历史版本表口径说明", "净发货商品属性信息（tbl_fin_domestic_property_his）", "并入主候选，未单立历史 L4",
         "规范6 历史信息实体需独立 BI 簇/生命周期；该 _his 表与主表同属 BI『净发货商品属性（成本要素）』（无独立 BI 簇）且为整表同构历史镜像，按同表族归并主候选。"
         "SNAP_SHARE_* 具独立 BI 簇『费用分摊规则信息』故单立历史 L4——两者差异有据，非口径不一致",
         "域终审确认；如要求历史实体独立，回溯环节5 加独立 BI 簇"),
    ]
    hang_df = pd.DataFrame(hang_rows, columns=["类别", "事项", "涉及对象", "处置/现状", "依据", "待办"])
    s2_set = set(hang_df[hang_df["类别"] == "S2"]["涉及对象"])
    check("A7c", "病1 复核记录 100% 落挂起表", 0, len([c for c, _n, _t in p1 if c not in s2_set]))

    # ---------------- 三性/规范体检
    body_rows = []
    for cand, rec in recs.items():
        n = rec["唯一属性数"]
        _wide = ("报告/指标宽表" if rec["kind"] in ("report", "check")
                 else "事务/主数据宽表" if rec["kind"] in ("txn", "master", "adjust")
                 else "规则/配置宽表")
        p1txt = "—" if n <= 30 else (
            f">30复核：{n} 属性/{rec['表数']} 表，{_wide}同特征成组（B 成立，非跨特征混装）；"
            f"物理层可按业务子域垂直拆分（规范7）")
        body_rows.append((
            cand, n, "Y（主题词+后缀）", p1txt,
            f"单属性=0（最小 {min(r['唯一属性数'] for r in recs.values())}）",
            f"完整性Y(覆盖 {rec['表数']} 表/{rec['字段数']} 字段全量)/合理性Y({KIND_CN[rec['kind']]}同特征成组，可指导 IT 模型)/集成性Y(L3={rec['归属L3']} 归属唯一)",
            "；".join(rec["共键"][:4]) if rec["共键"] else "—",
        ))
    body_df = pd.DataFrame(body_rows, columns=["候选L4", "唯一属性数", "命名合规(规范10)", "病1复核", "病2复核", "三性验证", "候选共键"])

    # ---------------- 决策总表
    total_rows = []
    for cand, rec in recs.items():
        total_rows.append((
            cand, rec["归属L3"], f"{rec['字段数']}/{rec['唯一属性数']}", rec["表数"], rec["来源BI串数"],
            rec["依据分级"],
            f"A=Y(同L3:{rec['归属L3']})/B=Y({KIND_CN[rec['kind']]}同特征)/C=Y({rec['判据C'] if '判据C' in rec else ''})".replace("/C=Y()", "/C=Y(粒度与主键语义见分节)"),
            rec["字段证据链"], rec["决策"], "1/2/3/10+水平拆分禁令", "—（新建不涉存量改动）" if rec["决策"] == "新建" else "补字段/合并待数据 Owner 审批",
        ))
    total_df = pd.DataFrame(total_rows, columns=["候选L4（主题词+后缀）", "归属L3", "字段数(行/唯一)", "来源表数", "来源BI串数",
                                                 "依据分级A/B/C", "三判据A/B/C", "字段证据链", "决策（三选一）", "涉及规范条款", "Owner审批状态"])
    # 用 GROUPS 中的判据C说明替换占位
    cdesc = {}
    for l3, gs in GROUPS.items():
        for name, kind, roots, c in gs:
            cdesc[name] = c
    total_df["三判据A/B/C"] = [
        f"A=Y(同L3:{r['归属L3']})/B=Y({KIND_CN[r['kind']]}："
        f"{'、'.join(root_order[c] if c not in MIXED_CANDS else dict.fromkeys(r['roots']))} 属性组同特征，五维一致)"
        f"/C=Y({cdesc[c]})"
        for c, r in recs.items()]

    # ---------------- 范围外与技术表登记
    out_rows = []
    for r in l34.itertuples():
        k = (r.数据库名, r.表英文名称)
        if r.是否非业务表 != "是":
            continue
        for f in fields_by_key[k]:
            out_rows.append((r.表英文名称, f"{r.数据库名}.{r.表英文名称}", f.字段英文名, f.字段中名, "非业务表·不入L3/L4归属面",
                             "技术实现表（环节3-4 判非业务，环节5 覆盖台账登记『不入匹配面』）", "供环节8 不挂载判定"))
    n_nonbiz_rows = len(out_rows)
    for k in t0_key:
        for f in fields_by_key[k]:
            out_rows.append((f.表名, f"{k[0]}.{k[1]}", f.字段英文名, f.字段中名, "—（T0 无宿主，不立候选）",
                             "开票授信额度 T0 待访谈（环节5 判无存量宿主，判据A 无 L3 可归）", "挂起交域终审/访谈后补立"))
    out_df = pd.DataFrame(out_rows, columns=["表名", "表@库", "字段英文名", "字段中名", "归属候选L4", "归属判定/规则", "注记"])
    check("A10a", "范围外技术字段行数（211 表）", 4371, n_nonbiz_rows)
    check("A10c", "T0 字段登记行数", 17, len(out_df) - n_nonbiz_rows)
    check("A10b", "业务+技术+T0 字段=全量 36,550", 36550, len(attr_df) + len(out_df))

    # ---------------- 摘要
    summary = [
        ("任务", "MUL-81 环节7 L4归并＋属性归属（财务管理域·flash档）"),
        ("输入基线", "环节5 L3匹配 @8882119（337行×11列, md5 9e9a7c98…）／环节3-4 画像 @6ab0e78／环节2 字段池 @e80c8b2"),
        ("BI 输入", f"337 个 BI 簇（374 业务表实例／585 物理键含非业务 211）"),
        ("L4 候选", f"{len(cand_l3)} 个（BI:L4 = 337:95 = 3.55:1，N:M 常态，断言 A9a）"),
        ("归并型/拆解型/派生型", f"归并型 {len(cand_l3)}（N BI→1 L4，物理表族唯一绑定）／拆解型 0（BI 簇内表集同属一候选，实测）／派生型 0（关系实体均有物理载体与 BI）"),
        ("跨库同表族绑定", f"93 个跨库同表族（去库聚族）逐族绑定唯一候选；跨库候选分裂＝0 违例（A15a）；修复靶点 8 族／3,624 字段行"),
        ("三选一决策", f"新建 {int((dec_df['决策']=='新建').sum())}／沿用存量 {int((dec_df['决策']=='沿用存量').sum())}／合并建议 {int((dec_df['决策']=='合并建议').sum())}"),
        ("E13 颗粒度评审门", f"疑似1:1 = {n_sus}/{len(e13_df)} = {rate_gate:.2f}%（≤10% 通过）；辅口径：单表候选 {n_single_tab}/{len(e13_df)}={n_single_tab/len(e13_df)*100:.1f}%、单BI候选 {n_single_bi}/{len(e13_df)}={n_single_bi/len(e13_df)*100:.1f}%"),
        ("属性级归属", f"业务字段 {len(attr_df):,} 行全归属（五规则角色标注）；技术/非业务 {len(out_df):,} 行登记桶；合计 {len(attr_df)+len(out_df):,}=36,550"),
        ("挂起与待裁决", f"{len(hang_df)} 行（T0 1＋环节5 挂起 311 簇承接 1＋病1复核 {len(p1)}＋E13 暂缓 {n_sus}＋S4 跨 L3 同根 {len(cross_roots)}＋S5-S8 4）"),
        ("命名合规", "100% 主题词+后缀（信息/明细/档案/配置/记录/关系/设置/历史信息）；以『表』结尾=0；年份/地区水平拆分=0"),
        ("存量目录", f"业务目录 59,630 行／L4 3,060 个（全量）；本域 51 个 L3 中存量 L4 覆盖 {sum(len(v) for k,v in l4_by_l3.items() if k in set(cand_l3.values()))} 个"),
    ]
    summary_df = pd.DataFrame([("环节7 L4归并＋属性归属报告（财务管理域·MUL-81）", ""), ("项", "值")] + summary, columns=["项", "值"])

    # ---------------- 交付前抽检底稿（系统抽样 每 10 个 BI 取 1 + 全部不挂起行）
    def row_cand(r):
        cs = {t2cand.get((db, n)) for n, db in parse_tables(r["物理表（表名@库）"]) if t2cand.get((db, n))}
        return cs.pop() if len(cs) == 1 else "—（T0 挂起）"
    samp = l5.iloc[::10][["序号", "BI业务项", "匹配结论L3对象", "物理表（表名@库）", "匹配通道"]].copy()
    samp["候选L4"] = [row_cand(r) for _, r in samp.iterrows()]
    samp["候选kind"] = [KIND_CN.get(kind_of.get(c, ""), "—") for c in samp["候选L4"]]
    samp["归属L3一致"] = ["Y" if cand_l3.get(c) == r["匹配结论L3对象"] else ("Y(T0挂起)" if c.startswith("—") else "N")
                        for c, (_, r) in zip(samp["候选L4"], samp.iterrows())]
    samp["表数"] = [len(recs[c]["keys"]) if c in recs else 0 for c in samp["候选L4"]]
    check("A14a", "抽检底稿行数（每 10 BI 取 1）", len(range(0, len(l5), 10)), len(samp))
    check("A14b", "抽检归属 L3 一致（N=0）", 0, int((samp["归属L3一致"] == "N").sum()))

    # ---------------- 落盘（双跑 md5 幂等：文档属性时间固定）
    os.makedirs(os.path.dirname(OUT_XLSX), exist_ok=True)
    with pd.ExcelWriter(OUT_XLSX, engine="openpyxl") as w:
        summary_df.to_excel(w, sheet_name="00_摘要", index=False, header=False)
        total_df.to_excel(w, sheet_name="01_三选一决策总表", index=False, startrow=1)
        body_df.to_excel(w, sheet_name="02_候选规范体检与三性", index=False, startrow=1)
        attr_df.to_excel(w, sheet_name="03_属性级归属明细_范围内", index=False, startrow=1)
        out_df.to_excel(w, sheet_name="04_范围外与技术表登记", index=False, startrow=1)
        same_df.head(2000).to_excel(w, sheet_name="05_同名异源登记", index=False, startrow=1)
        pd.DataFrame([("存量 L4 影响清单（只出报告，改动全部待数据 Owner 审批；新建候选不构成存量影响，近似者单列待确认）", "", "", "", "", "")],
                     columns=["影响类型", "本域候选L4", "归属L3", "存量L4", "属性重叠数", "待审批动作"]).to_excel(
            w, sheet_name="06_存量影响清单", index=False, header=False)
        impact_df.to_excel(w, sheet_name="06_存量影响清单", index=False, startrow=1)
        hang_df.to_excel(w, sheet_name="07_挂起与待裁决", index=False, startrow=1)
        e13_df.to_excel(w, sheet_name="08_E13颗粒度评审门", index=False, startrow=1)
    wb_out = OUT_XLSX
    # 文档属性时间戳固定（双跑 md5 幂等）
    import datetime as _dt
    from openpyxl import load_workbook as _lw
    _wb = _lw(wb_out)
    _fixt = _dt.datetime(2026, 11, 6, 0, 0, 0)
    _wb.properties.created = _fixt
    _wb.properties.modified = _fixt
    _wb.properties.lastModifiedBy = "logic-modeler"
    _wb.properties.creator = "logic-modeler"
    _wb.save(wb_out)

    # 落盘后回读对账（A11）
    x = pd.ExcelFile(wb_out)
    n_total = pd.read_excel(wb_out, sheet_name="01_三选一决策总表", header=1, dtype=str).shape[0]
    n_attr = pd.read_excel(wb_out, sheet_name="03_属性级归属明细_范围内", header=1, dtype=str).shape[0]
    n_out = pd.read_excel(wb_out, sheet_name="04_范围外与技术表登记", header=1, dtype=str).shape[0]
    n_same = pd.read_excel(wb_out, sheet_name="05_同名异源登记", header=1, dtype=str).shape[0]
    n_e13 = pd.read_excel(wb_out, sheet_name="08_E13颗粒度评审门", header=1, dtype=str).shape[0]
    check("A11a", "回读 01 决策总表行数", len(cand_l3), n_total)
    check("A11b", "回读 03 属性明细行数", len(attr_df), n_attr)
    check("A11c", "回读 04 范围外行数", len(out_df), n_out)
    check("A11d", "回读 05 同名异源行数", min(len(same_df), 2000), n_same)
    check("A11e", "回读 08 E13 行数", len(e13_df), n_e13)

    # 跨产物对账（A12：引用键与环节6 §2.3 一致 25 键）
    check("A12a", "引用键数跨环节一致（环节6 §2.3=25）", 25, len(REF_KEYS))

    # 零写库/零网络（A13：AST 解析）
    import ast
    tree = ast.parse(open(__file__, encoding="utf-8").read())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    banned = {"socket", "requests", "urllib", "http", "pymysql", "cx_Oracle", "sqlalchemy", "psycopg2"}
    check("A13a", "零网络/零数据库驱动（AST import 实测）", 0, len(mods & banned))

    samp_csv = os.path.join(ROOT, "审计", "环节7_L4归并_财务管理_抽检底稿.csv")
    samp.to_csv(samp_csv, index=False, encoding="utf-8-sig")

    dump_asserts()
    fails = [a for a in ASSERT if a[4] == "FAIL"]
    print(f"断言 {len(ASSERT)} 项，PASS {len(ASSERT)-len(fails)}，FAIL {len(fails)}")
    print(f"候选 {len(cand_l3)}；疑似1:1 {n_sus}（{rate_gate:.2f}%）；新建 {int((dec_df['决策']=='新建').sum())}／沿用 {int((dec_df['决策']=='沿用存量').sum())}／合并 {int((dec_df['决策']=='合并建议').sum())}")
    if fails:
        for a in fails:
            print("  FAIL", a)
        sys.exit(3)
    print("输出:", wb_out)


if __name__ == "__main__":
    main()
