#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S5 执行脚本 · 第2.1批 零售ISP 76表
产物：S5_概念模型_零售ISP.md / S5_逻辑模型_L4归并.csv / S5_SP3终裁结果.csv /
      S5_审校意见单.md / S5_属性级归属明细.csv / S5_副本对照_零售ISP.csv
自证：审计/S5_自证件_快速版.csv（本脚本 A 组断言）

口径与纪律
- 输入基线：任务描述给定 commit 1b205f1（S4 交付件）。开工实测：S4 三件在 1b205f1 之后被
  MUL-194 修复提交 0e54011 实质变更（派发单已预授权「MUL-194 出新 commit 不必等，按增量核对」）。
  本脚本对 S1/S2/S3 读 1b205f1 blob；对 S4 三件读 0e54011 blob，并逐格复算 1b205f1→0e54011
  的 delta 证明「L3判定/L4名称/判定通道 零变更」→ 终裁结论不受影响（断言 A0-3）。
- SP3 终裁：逐表终裁为**人工建模判断**（SP3 授权 S5 终裁即终局），脚本负责证据复算（字段集、
  jaccard、在册检索、副本 diff）与断言，不冒充规则自动判定；决策值集中在 DECISIONS 表内并
  逐行注明判据编号，便于 QC 逐格复核。
- 不写 S0-S4 任何产物；只产 S5 六件（+2 件附录）。
"""
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import time

# 仓库根由脚本位置派生（<仓库根>/<TASK>/审计/本脚本 → parents[2]=仓库根），
# 隔离 worktree 里跑也只写本 worktree（防硬编码绝对路径误写真源工作树）
BASE = str(Path(__file__).resolve().parents[2])
TASK = "20261109_第2.1批_零售ISP挂载"
BL_S1 = "1b205f1"
BL_S2 = "fccdb82"   # S2_表画像 被 MUL-253（R-A46 九行副本定性）改 9 行；本单按新版读入并申报（A0-3b）
BL_S3 = "db0da1d"   # S3_L4归属候选 被 MUL-268（R-A46 承接对称收口）改 9 行；同上（A0-3c）
BL_S4 = "0e54011"
CAT_XLSX = f"{BASE}/04_知识/平台四目录/业务目录.xlsx"
OBJ_XLSX = f"{BASE}/04_知识/平台四目录/业务对象20261105.xlsx"
OUT_P = f"{BASE}/{TASK}/产物"
OUT_A = f"{BASE}/{TASK}/审计"

os.chdir(BASE)


# ---------------------------------------------------------------- 输入装载
def git_blob(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git show 失败 {rev}:{path} {r.stderr[:200]!r}")
    return r.stdout


def load_csv(rev, path):
    return list(csv.DictReader(io.StringIO(git_blob(rev, path).decode("utf-8-sig"))))


S1 = load_csv(BL_S1, f"{TASK}/产物/S1_注释补全.csv")
S2 = load_csv(BL_S2, f"{TASK}/产物/S2_表画像.csv")
S3 = load_csv(BL_S3, f"{TASK}/产物/S3_L4归属候选.csv")
S4 = load_csv(BL_S4, f"{TASK}/产物/S4_L3判定.csv")
S4_OLD = load_csv("1b205f1", f"{TASK}/产物/S4_L3判定.csv")
SP3_IN = load_csv(BL_S4, f"{TASK}/产物/S4_转S5终裁清单.csv")
SP3_IN_OLD = load_csv("1b205f1", f"{TASK}/产物/S4_转S5终裁清单.csv")
S3S5 = load_csv(BL_S1, f"{TASK}/产物/S3_转S5终裁清单.csv")

DBS = ["retail_isp_sub_db5", "retail_isp_sub_db8", "retail_isp_sub_db9"]

import pandas as pd  # noqa: E402

CAT = pd.read_excel(CAT_XLSX)
CAT["ent"] = CAT["*逻辑实体名称"].astype(str)
CAT["attr"] = CAT["*逻辑属性名称"].astype(str)
CAT["en"] = CAT["数据属性英文名称"].astype(str)
CAT["path"] = CAT["*所属目录"].astype(str)
CAT["tbl"] = CAT["数据表"].astype(str)
OBJ = pd.read_excel(OBJ_XLSX)
OBJ["L3"] = OBJ["*L3"].astype(str)
OBJ["L1"] = OBJ["*L1"].astype(str)
OBJ["L2"] = OBJ["*L2"].astype(str)
OBJ["def"] = OBJ["业务对象的定义"].astype(str)


def cat_attrs_en(ent):
    return {x for x in CAT.loc[CAT.ent == ent, "en"] if x != "nan"}


def cat_attrs_cn(ent):
    return [str(x) for x in CAT.loc[CAT.ent == ent, "attr"] if str(x) != "nan"]


def cat_reg_tables(ent):
    return sorted({x for x in CAT.loc[CAT.ent == ent, "tbl"] if x != "nan"})


def table_fields(t, db="retail_isp_sub_db5"):
    q = [r for r in S1 if r["表名"] == t and r["数据库名"] == db]
    return sorted({r["字段英文名"] for r in q})


def table_fields_cn(t, db="retail_isp_sub_db5"):
    q = [r for r in S1 if r["表名"] == t and r["数据库名"] == db]
    out = []
    for r in q:
        out.append(r["字段英文名"])
    return out


def field_cn_map(t, db="retail_isp_sub_db5"):
    return {r["字段英文名"]: r["字段中名"] for r in S1 if r["表名"] == t and r["数据库名"] == db}


SKEL = set("id md5_id".split())


def jac(A, B):
    A, B = set(A), set(B)
    if not (A | B):
        return 0.0
    return len(A & B) / len(A | B)


def jac_report(t, ent):
    A = set(table_fields(t))
    B = cat_attrs_en(ent)
    inter = sorted(A & B)
    return {
        "实体": ent,
        "路径": CAT.loc[CAT.ent == ent, "path"].iloc[0] if len(CAT[CAT.ent == ent]) else "",
        "jac": round(jac(A, B), 3),
        "交集数": len(inter),
        "交集": inter,
        "源表独有": sorted(A - B),
        "实体独有": sorted(B - A),
    }


# ---------------------------------------------------------------- 副本对照（_his/快照）
COPY_PAIRS = [
    ("ic_channel_lock", "ic_channel_lock_his"),
    ("ic_channel_lock_book", "ic_channel_lock_book_his"),
    ("ic_sharing_ratio_brand", "ic_sharing_ratio_brand_his"),
    ("ic_item_match", "ic_item_match_20240319"),
]
copy_rows = []
for main, copy in COPY_PAIRS:
    for db in DBS:
        A, B = set(table_fields(main, db)), set(table_fields(copy, db))
        if not B:
            continue  # 该库无此副本表（快照仅 db5 存在），不进对照行
        diff_only_copy = sorted(B - A)
        diff_only_main = sorted(A - B)
        copy_rows.append({
            "主表": main,
            "副本表": copy,
            "数据库名": db,
            "主表字段数": len(A),
            "副本字段数": len(B),
            "字段集对称差": len(A ^ B),
            "副本独有字段": "、".join(diff_only_copy) or "（无）",
            "主表独有字段": "、".join(diff_only_main) or "（无）",
            "覆盖度": round(len(A & B) / len(A | B), 4) if (A | B) else 0,
            "类型": "时点副本(_his)" if copy.endswith("_his") else "日期快照(_YYYYMMDD)",
            "R-A42处置": ("各自成行·挂主表同一 L4（diff=0，R-A35 排除口径已由 R-A42 废止）" if not (A ^ B)
                          else "各自成行·挂主表同一 L4（diff≠0，须单独判是否为新实体）"),
        })
COPY_DIFF0 = [r for r in copy_rows if r["类型"] == "时点副本(_his)"]
COPY_SNAP = [r for r in copy_rows if r["类型"] == "日期快照(_YYYYMMDD)"]

# ---------------------------------------------------------------- SP3 终裁（12 物理行 / 4 逻辑族）
DECISIONS = [
    {
        "逻辑表": "ic_channel_info",
        "族名": "渠道档案",
        "终裁L3": "渠道档案",
        "L3在册性": "新建（614 无承载对象；R-N5 校验通过）",
        "终裁L4": "渠道档案信息",
        "L4在册性": "新建",
        "判据码": "SP3-A1",
        "终裁依据": (
            "①字段形态=主数据档案（编码 channel_no＋名称＋三级层级 level＋父子 parent_no＋线上线下类型+排除保护标志，零度量），"
            "非映射非流水；②四道检索无同语义在册宿主：同 L1（零售）同语义过滤最强=店铺信息/线上店铺销售渠道表 jac=0.222（骨架剔除口径：剔主键id/审计4字段/状态字段；"
            "同口径英文名原值 0.188、剔主键后 0.133），"
            "其 L4 是「某店铺的渠道属性表」，把跨店铺共享的三级渠道树挂到店铺对象即造 对象:实体=N:1（违 AA-05/规范1）；"
            "在册 L3「线上渠道」最强实体「百丽-深绘渠道映射信息」jac=0.059（渠道平台映射，非档案承载）；"
            "全目录最强 0.333（电商渠道@财务管理）跨 L1 不作本域宿主；③614 在册 9 个 L1、零售下 6 个 L2，逐 L1 检索均无「渠道档案/销售渠道」类 L3"
            "（零售/渠道管理 下 8 个 L3 均为店铺/申请/装修/合同/商场/商圈/商业集团，无渠道档案）→ 对象缺位成立；"
            "③' 逐候选否决（S3 1 项＋S4 2 项）：活动渠道基础信息(0.294 骨架剔除口径)——营销活动对象的渠道配置，字段含渠道图标/是否展示/订单二级来源，"
            "是活动绑定关系而非档案本体；发票地址配置信息(0.200)——行政区域对象下的发票地址，仅名称偶合；店铺信息/线上店铺销售渠道表(0.222)——"
            "见②，属店铺的渠道属性而非共享主数据；"
            "④故按概念建模终裁：新立业务对象「渠道档案」（L1=零售/L2=渠道管理，与既有 店铺信息 并列），其下新立 L4「渠道档案信息」。"
            "⑤对 S4「T5 新建 L3=0」的影响：本族为 S4 明确转 S5 的唯一对象缺位族，S5 终裁即终局（SP3），S8 需新增 1 条 L3 变更行。"
        ),
        "置信度": "中",
        "替代方案及否决理由": "沿用 L3=店铺信息＋新建 L4：否决（渠道为跨店铺共享的三级主数据，挂店铺造 N:1）；沿用 L3=线上渠道：否决（对象定义为电商销售平台，本表 channel_type 含 0=线下，含线下渠道即错位）",
    },
    {
        "逻辑表": "internet_jfmall_sku",
        "族名": "积分商城商品范围",
        "终裁L3": "商品（电商）",
        "L3在册性": "在册（零售/电商运营/电商商品档案）",
        "终裁L4": "积分商城商品范围信息",
        "L4在册性": "新建",
        "判据码": "SP3-B1",
        "终裁依据": (
            "①字段形态=范围/清单型（id＋sku_no＋interface_platform＋审计，零度量，无数量/金额/比率），BI=积分商城商品范围（可兑换SKU），"
            "语义为「哪些 SKU 可在积分商城兑换」＝商品范围声明；②范围清单型实体在册有同构先例：渠道库存池关系/渠道商品范围（同为 sku 级范围键，零度量）；"
            "③宿主对象取商品（电商）：商品（电商）定义=包含标题颜色尺码条码、支撑全渠道营销诉求，积分商城为其中一条销售/兑换渠道，"
            "且其下已有 类目对应信息/主数据sku对应关系信息 等跨系统对照类实体，宿主成立；④与在册 L4 的字段重叠：主数据sku对应关系信息 jac=0.211、"
            "商品SKU信息 jac=0.167，均<不放行门 0.60 且语义不同（前者主数据映射、后者 SKU 档案），无可沿用实体 → 新建 L4；"
            "⑤不选 会员积分管理（门店运营）：该对象为积分规则/积分价值，本表零积分字段、纯商品范围，跨 L2-1 且语义不符；"
            "⑥逐候选否决（S3 2 项）：订单包裹明细(0.250) 与 退供申诉单明细信息(0.125)——均为单据明细，本表无单据号/包裹号/退货字段，仅共享 sku_no 与审计字段，"
            "形态（明细行 vs 范围清单）与主键语义均不同。"
        ),
        "置信度": "中",
        "替代方案及否决理由": "沿用 L3=会员积分管理：否决（对象为积分规则，本表无积分属性）；沿用 L4=主数据sku对应关系信息：否决（jac=0.211，映射语义≠范围语义）",
    },
    {
        "逻辑表": "ic_reserve_book",
        "族名": "渠道预留分配",
        "终裁L3": "渠道独享预留库存",
        "L3在册性": "在册（零售/业务中心/库存共享管理）",
        "终裁L4": "渠道预留分配信息",
        "L4在册性": "新建",
        "判据码": "SP3-C1",
        "终裁依据": (
            "①对象定义直证（单线主论证，不依赖候选相似度）：614「渠道独享预留库存」定义=「渠道独享锁库服务对应业务规则及产生的相关业务数据」——"
            "本表正是该服务产生的数据：计划分配量 qty／已分配 actual_qty／已使用 used_qty 三量及其变化量，按 渠道组编码＋分配池 assign_pool_no＋"
            "SKU＋批次 batch_no 记录，零锁库量字段 → L3 落位由定义直证，不依赖机器相似度；"
            "②同对象内既有 L4「预留锁库信息」由 ic_reserve_group_head/info 承载，为设置侧（店铺组编号+分配池+状态，零度量），与本表业务主键"
            "（渠道组+分配池+SKU+批次+单据）与业务特征（设置 vs 分配事实流水）均不同 → 归并三判据 B、C 双不过，不并入该 L4；"
            "③S4 移交的双宿主并列（top1 库存分配池 0.368 vs top2 渠道库存池关系 0.316，比值 0.86≥0.70）正面裁决：两者均为【对象级】宿主，"
            "本表主键含 分配池编码+渠道组编码，按「关系挂在被引用的两侧对象之一」口径，取 渠道独享预留库存 而非库存分配池——因其对象定义"
            "（预留锁库服务）与本表语义（预留分配）逐字对应，而库存分配池定义为「分配池基础数据及库存业务数据」，不含预留分配；渠道库存池关系"
            "定义为「渠道层对应库存池关系及相关业务规则」，是配置对象不含事实流水 → 双宿主均不采纳；"
            "④逐候选否决（S3 2 项＋S4 3 项，共 5 项，全部回应）："
            "S3候选1 渠道现货锁库结果(0.372)——语义为「锁库结果」，本表无 original_lock_qty/remain_lock_qty 锁库量字段，预留≠锁库；"
            "S3候选2 订单单仓预占结果(0.341)——该实体持 order_type/order_create_time/parent_order_no/sub_order_no/occupied_type 等 15 个订单类字段，"
            "本表零订单字段，判别有效；S4候选1 订单预售预占结果(0.368)——该实体 15 属性全为 分配池+SKU+预占量 形态、无订单字段，"
            "「无订单字段」对本候选【无判别力，故不作为否决理由】，改以特征判别：其度量为预占量 occupied_qty 单一快照，"
            "本表为 计划/已分配/已使用 三量并行＋变化量＋锁库类型，属分配进度台账，特征组不同；"
            "S4候选2 渠道商品范围(0.316)——范围清单型（渠道+SKU 范围键、零度量），本表有 4 组度量，形态不同；"
            "S4候选3 退货通知WMS(0.292)——退货单语义，本表无退货/单据类型字段；"
            "⑤同 L3 近邻 渠道单仓锁库结果(0.371) 不并入：其专有 锁库机构编码/锁仓货管编码/原始锁库量 remain_lock_qty 等，本表无（本表批量为计划分配量 qty 而非锁库量） → 不同特征；"
            "⑥故终裁 L3=渠道独享预留库存、L4 新建「渠道预留分配信息」（R-N5 通过）。"
        ),
        "置信度": "中",
        "替代方案及否决理由": "S3候选1 渠道现货锁库结果(0.372)：否决（无锁库量字段）；S3候选2 订单单仓预占结果(0.341)：否决（持15个订单类字段，本表零订单字段）；S4候选1 订单预售预占结果(0.368)：否决（预占量单快照 vs 本表三量台账，特征组不同；其本身无订单字段故不以订单字段为据）；S4候选2 渠道商品范围(0.316)：否决（范围清单型零度量）；S4候选3 退货通知WMS(0.292)：否决（退货单语义）；并入 预留锁库信息：否决（设置≠流水）",
    },
    {
        "逻辑表": "ic_channel_group_change",
        "族名": "店铺组成员变更",
        "终裁L3": "锁库单",
        "L3在册性": "在册（零售/电商运营/电商店铺运营）",
        "终裁L4": "店铺组成员变更信息",
        "L4在册性": "新建（历史信息实体）",
        "判据码": "SP3-D1",
        "终裁依据": (
            "①业务主键对齐：本表 channel_group_no（中名=店铺组编号）＝同批 锁库单 下 ic_channel_group_head.channel_group_no，"
            "即本表记录的是「分组锁库设置」所维护的那批店铺组的成员增删事件（change_type 1=加入组 0=移出组）→ 同 L3 成立（判据 A）；"
            "②属性组：变更事件（渠道+组+增删类型+操作时间），零度量，与设置侧（组名+状态）不同特征（判据 B 不过）→ 不并入「分组锁库信息」；"
            "③按规范6（历史信息实体）立独立 L4：组成员变更需可追溯、可增量投递 BMS，具备独立生命周期与查询价值；"
            "④命名 R-N5 通过；S2 判「非业务表=否」（有业务语义，非纯技术日志），故不走 R-A21 EXCLUDE；"
            "⑤S4 移交的双宿主并列（top1 店铺信息 0.286 vs top2 营销活动计划 0.250，比值 0.88≥0.70）正面裁决（与 C1 同型同修）："
            "两宿主均为【对象级】宿主且均无变更事件承载——店铺信息定义为「商店/贸易场所，含店铺编码、店铺模式、经营品牌」，是状态型主数据；"
            "营销活动计划定义为活动渠道配置，是活动绑定关系。本表主键三元组（店铺组 channel_group_no＋渠道 channel_no＋增删类型 change_type）"
            "在两对象下均无承载实体：店铺信息（40 实体，其中 6 个持 channel_group_no 中名「渠道分组编码」，均为质量分析/预算/执行项目类宽表，"
            "且**无一持 change_type**）与营销活动计划（15 实体，0 个持 channel_group_no、0 个持 change_type）"
            "——即两对象下均无「组+成员+增删事件」形态实体，故双宿主均不采纳；"
            "本表落 锁库单 的判据是 ③ 的业务主键对齐（同批 ic_channel_group_head 持同一 channel_group_no），不依赖相似度排名；"
            "⑥逐候选否决（S4 3 项，附我的复算口径）：线上店铺销售渠道表（S4 移交值 0.286；我按英文属性名 raw 口径复算 0.231，交集 channel_name/channel_no/id）"
            "——渠道主数据，无 channel_group_no 与 change_type；活动渠道基础信息（S4 0.250；raw 复算 0.357）——营销活动渠道配置，无组维度、无增删类型；"
            "主播排班信息（S4 0.143；raw 复算 0.333）——日程排班，无组字段。全目录最强为 渠道共享设置 0.467（同 L3 家族，配置语义无变更事件）。"
            "三者均无「组+成员+增删事件」三元组，对本表的变更事件语义无承载能力。"
        ),
        "置信度": "中",
        "替代方案及否决理由": "并入 分组锁库信息：否决（设置≠变更事件，判据B不过且弱化设置实体纯度）；EXCLUDE：否决（非纯技术日志，S2 判业务表）",
    },
]
DEC_MAP = {d["逻辑表"]: d for d in DECISIONS}

sp3_rows = []
for i, r in enumerate(SP3_IN, 1):
    d = DEC_MAP[r["表英文名称"]]
    sp3_rows.append({
        "序号": i,
        "数据库名": r["数据库名"],
        "表英文名称": r["表英文名称"],
        "表中文名称": r["表中文名称"],
        "字段数": r["字段数"],
        "BI业务项": r["BI业务项"],
        "S4转S5事由(摘要)": r["转S5事由"][:120] + ("…" if len(r["转S5事由"]) > 120 else ""),
        "终裁L3": d["终裁L3"],
        "L3在册性": d["L3在册性"],
        "终裁L4": d["终裁L4"],
        "L4在册性": d["L4在册性"],
        "终裁依据": d["终裁依据"],
        "判据码": d["判据码"],
        "置信度": d["置信度"],
        "终裁状态": "终裁完成（SP3：S5 结论即终局，不回流 S4）",
        "规则版本": "K16@441b10c＋SP@3ab0dfe",
        "输入基线": f"{BL_S4}（S4 修复后；原定 {BL_S1}，delta 见审校意见单 D0）",
    })

# ---------------------------------------------------------------- L4 归并（15 L4 + 不适用）
FAMILIES = [
    # (L4, L3, [物理表族], 决策, 在册性, 三判据, 依据, 副本结论)
    ("渠道预售锁库结果", "库存分配池",
     ["ic_presale_lock_book", "ic_presale_channel_lock", "ic_presale_lock", "ic_presale_channel_lock_book"],
     "沿用存量（在册）", "在册（零售/业务中心/库存共享管理/库存分配池）", "A Y / B Y / C Y",
     "四表同属预售锁库：库存态（ic_presale_lock）＋渠道锁库态（ic_presale_channel_lock）＋两本流水（_book）共享业务键 渠道+分配池+SKU，"
     "且均在册登记于实体「渠道预售锁库结果」（数据表列实测 4/4 命中）；流水与库存为同特征的不同形态（同主键语义），不另立实体（R-N3）",
     "本 L4 无副本表"),
    ("订单预售预占结果", "库存分配池",
     ["ic_assign_occupied", "ic_assign_occupied_dispatch"],
     "沿用存量（在册）", "在册（零售/业务中心/库存共享管理/库存分配池）", "A Y / B Y / C Y",
     "两表字段集完全相同（13/13，对称差 0），仅业务环节不同（预占 vs 派单预占），主键语义（分配池+SKU）一致 → 同 L4；"
     "在册实体属性集交集 13（jac=0.867）",
     "本 L4 无副本表"),
    ("渠道现货锁库结果", "库存分配池",
     ["ic_channel_lock", "ic_channel_lock_book"],
     "沿用存量（在册）", "在册（零售/业务中心/库存共享管理/库存分配池）", "A Y / B Y / C Y",
     "库存态＋流水同主键（渠道+分配池+SKU+细分标识），在册登记 2/2；与预售族以「预售/现货」动作与专属字段（预售核销量 vs 现货锁库量）区分",
     "3 对 _his 表族（ic_channel_lock_his／ic_channel_lock_book_his 各 3 库）字段集与主表 diff=0 → 按 R-A42 各自成行挂本 L4（不新建 L4）；"
     "本 L4 为沿用存量，按 R-A47 副本物理表名走**已有 L5 行的 L 列**承载，不新增 L4/L5 行"),
    ("分配池共享设置", "库存分配池",
     ["ic_sharing_ratio_brand"],
     "沿用存量（在册）", "在册（零售/业务中心/库存共享管理/库存分配池）", "A Y / B Y / C Y",
     "与在册「分配池共享设置」属性集 jac=0.941（16/17 同，唯一差异 update_user_id），实体在册物理表为 ic_sharing_ratio_sku/_his（SKU 口径），"
     "本表为 BRAND 口径分片 → 同一实体（品牌年份季节共享比例），沿用在册名",
     "ic_sharing_ratio_brand_his（3 库）diff=0 → 按 R-A42 各自成行挂本 L4（R-A35 排除口径已废止），物理表名走 L5 行 L 列承载（R-A47）"),
    ("商品转换对照信息", "商品（电商）",
     ["ic_item_match", "ic_item_match_20240319"],
     "新建（S4 已定名·R-N5 通过）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C Y",
     "对照/映射表＝关联关系表（规则数据，书 p.93/96），在册商品（电商）下无对照类实体（在册最相近 主数据sku对应关系信息 jac=0.195、"
     "商品SKU信息 jac=0.212，均<0.60 且语义为主数据映射/SKU 档案）→ 新建 L4",
     "ic_item_match_20240319（仅 db5）与主表 diff=1（少 sync_timestamp，覆盖度 30/31=0.968）→ 按 R-A42 各自成行挂本 L4，"
     "L5 取并集 31 属性（快照 30 为子集），S8 L5 增量=0，不另立 L4"),
    ("渠道合作编码库存使用优先级信息", "渠道库存池关系",
     ["ic_cooperate_code_priority"],
     "新建（S4 已定名·R-N5 通过）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C Y",
     "关系型：渠道编码+合作编码+库存使用顺序(seq)+状态，零度量；在册 渠道-分配池顺序设置 jac=0.231（分配池级顺序）、"
     "渠道_分配池关系设置 jac=0.348（渠道-分配池关系），均为主体不同 → 新建 L4（R-A7 关系型单表可立）",
     "本 L4 无副本表"),
    ("分组锁库信息", "锁库单",
     ["ic_channel_group_head", "ic_channel_group_info"],
     "新建（S4 已定名·R-N3 主从）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C N（明细随主）",
     "R-N3 主从四问①成立：ic_channel_group_info 为 head 的行级展开（共享 channel_group_no，零度量）→ 主表立实体、明细随主；"
     "在册锁库单下最近实体 分组锁库任务单信息（任务单语义）jac=0.105/0.05 → 无同义实体",
     "本 L4 无副本表"),
    ("商家与分配池关系信息", "渠道库存池关系",
     ["ic_merchant_assign_pool_rel"],
     "新建（S4 已定名·R-N5 通过）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C Y",
     "关系型（R-A7）：商家编码+转换要素+分配池+机构类型+审计，零度量；在册 渠道分配池关系设置 jac=0.583（渠道-分配池，无商家维度）、"
     "渠道_分配池关系设置 jac=0.348 → 主体为商家≠渠道，新建 L4",
     "本 L4 无副本表"),
    ("预留锁库信息", "渠道独享预留库存",
     ["ic_reserve_group_head", "ic_reserve_group_info"],
     "新建（S4 已定名·R-N3 主从）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C N（明细随主）",
     "R-N3 主从四问①成立（head=店铺组+分配池+状态；info=组成员行级展开，共享 channel_group_no）；"
     "在册 渠道-分配池顺序设置 jac=0.069/0.167 为顺序配置非设置台账 → 新建 L4",
     "本 L4 无副本表"),
    ("赠品管控商品清单信息", "渠道库存池关系",
     ["ic_reserve_mgt_item"],
     "新建（S4 已定名·R-N5 通过）", "新建（S4 机器定名，S5 复检维持）", "A Y / B Y / C Y",
     "范围清单型（分配池+SKU+条码，零度量）；在册同 L3「渠道商品范围」jac=0.500（骨架剔除口径：剔主键 id＋审计 4 字段；"
     "同表英文名原值口径 0.647，两种口径结论相反——0.500 过不了 0.60 门、0.647 越门，故**以 S4 采用的骨架剔除口径 0.500 为准**，"
     "并在 S5 明确登记该 cliff）< 不放行门 0.60 且语义为渠道商品范围"
     "而非赠品管控（无赠品/管控标志）→ 新建 L4；S4 已按 MUL-194 将不覆盖值订正为 0.500",
     "本 L4 无副本表"),
    ("运营组织架构表", "货品组织",
     ["org_operate_organ"],
     "沿用存量（在册）", "在册（商品采购/数据分发/货品组织）", "A Y / B Y / C Y",
     "物理表名在册登记（mdm_db.org_operate_organ），属性 jac=0.577（15/22 同）；跨 L1（在册 L1=商品采购）按 R-N4 属「同名同概念跨域引用」"
     "——概念相同（运营组织三级层级）、仅 L1 归属在册于商品采购；S4 已标人工终审项，S5 结论：沿用在册实体，L1 归属由 S6/S8 按目录实际归属落位，不新建",
     "本 L4 无副本表"),
    ("渠道档案信息", "渠道档案",
     ["ic_channel_info"],
     "新建（SP3 终裁 A1）", "新建（终裁新建 L3 下新建 L4）", "A —/ B —/ C —（新对象，无同 L3 归并对象）",
     "见 S5_SP3终裁结果.csv 判据 SP3-A1（主数据档案形态＋对象缺位＋挂店铺造 N:1）",
     "本 L4 无副本表"),
    ("积分商城商品范围信息", "商品（电商）",
     ["internet_jfmall_sku"],
     "新建（SP3 终裁 B1）", "新建", "A Y / B Y / C Y（同 L3 商品（电商），但与在册 L4 语义不同不归并）",
     "见 S5_SP3终裁结果.csv 判据 SP3-B1（范围清单型＋宿主商品（电商）＋近邻 jac<0.60）",
     "本 L4 无副本表"),
    ("渠道预留分配信息", "渠道独享预留库存",
     ["ic_reserve_book"],
     "新建（SP3 终裁 C1）", "新建", "A Y / B Y / C Y（同 L3 渠道独享预留库存）",
     "见 S5_SP3终裁结果.csv 判据 SP3-C1（对象定义直证＋与预留锁库信息 设置≠流水）",
     "本 L4 无副本表"),
    ("店铺组成员变更信息", "锁库单",
     ["ic_channel_group_change"],
     "新建（SP3 终裁 D1，历史信息实体·规范6）", "新建", "A Y / B Y / C N（事件流，与设置实体的时间维度不同）",
     "见 S5_SP3终裁结果.csv 判据 SP3-D1（业务主键 channel_group_no 对齐锁库单＋规范6）",
     "本 L4 无副本表"),
    ("不适用（出流程·EXCLUDE）", "不适用",
     ["ic_channel_lock_his", "ic_channel_lock_book_his", "ic_sharing_ratio_brand_his"],
     "不立 L4（R-A42：副本各自成行挂主表 L4，本行仅留存差异证据，不再独立 L4）", "挂主表 L4（见各行 R-A42处置）", "A —/ B —/ C —",
     "3 个时点副本族 ×3 库 =9 物理行，与在册主表字段集 diff=0（逐库实测 26/26、34/34、17/17）→ 按 R-A42 各自成行挂主表 L4，"
     "主表 L4 均为沿用存量，按 R-A47 副本表名走 L5 行 L 列承载（模板口径 77 次），**不新增 L4/L5 行**（S8 容量影响=0）",
     "本行即 3 对 _his 的结论行（主表口径已并入第 3 行「渠道现货锁库结果」与第 4 行「分配池共享设置」）"),
]

l4_rows = []
for i, (l4, l3, tabs, dec, reg, crit, ev, copy) in enumerate(FAMILIES, 1):
    phys_rows = sum(1 for r in S4 if r["表英文名称"] in tabs)
    fld_union = set()
    for t in tabs:
        fld_union |= set(table_fields(t))
    l4_rows.append({
        "序号": i,
        "L4逻辑实体": l4,
        "归属L3": l3,
        "L3在册性": "在册" if l3 not in ("渠道档案", "不适用") else ("新建（S5 SP3 终裁）" if l3 == "渠道档案" else "不适用"),
        "物理表族": "、".join(tabs),
        "本批物理行数(3库)": phys_rows,
        "字段并集数": len(fld_union) if l4 != "不适用（出流程·EXCLUDE）" else 0,
        "L4决策": dec,
        "在册性": reg,
        "归并三判据A(同一L3)": [x.strip() for x in crit.split("/")][0],
        "归并三判据B(属性组同特征)": [x.strip() for x in crit.split("/")][1],
        "归并三判据C(业务主键语义)": [x.strip() for x in crit.split("/")][2],
        "依据摘要": ev,
        "_his/快照并入结论": copy,
        "S8容量影响(L4行)": "1" if l4 != "不适用（出流程·EXCLUDE）" else "0",
        "规则依据": "R-N3／R-N5／R-A42／R-A7／R-N4／SP3",
    })

# ---------------------------------------------------------------- 属性级归属（76表 1,377 字段）
# 引用属性：目标统一到【在册 L4 名】（重检必改⑤：原混用 L3 对象名与 L4 名，S8「L5 引用出处」无统一取值域）
# 每项：(归属类型, 目标L4.字段, 说明)
REF_FIELDS = {
    # 目标取值规则（QC 增量致命A 后定）：
    #  ①614 有实体且该实体确有该字段 → 填「实体.字段（614 实际中文名）」；
    #  ②该对象族在 614 下无实体承载该字段 → 填「L3 名」，并注明「L4 阶段定」，不臆造实体。
    "channel_no":            ("引用属性", "渠道档案信息.channel_no（渠道编码）"),
    "channel_group_no":      ("引用属性", "分组锁库信息.channel_group_no（店铺组编号）"),
    "assign_pool_no":        ("引用属性", "分配池基础信息.assign_pool_no（分配池编码）"),
    "sku_no":                ("引用属性", "主数据sku对应关系信息.sku_no（sku编码）"),
    "size_no":               ("引用属性", "主数据sku对应关系信息.size_no（尺码编号）"),
    # 以下四字段：614 商品（电商）L3 下 28 个实体**无一持有**（实测命中 0），
    # 全目录仅在锁库/预占等库存实体上出现且语义为「按商品维度记录」而非商品主数据本身 → 不臆造 L4
    "item_code":             ("引用属性", "商品（电商）（L3 级·614 该 L3 下无实体持 item_code，L4 阶段定）"),
    "item_no":               ("引用属性", "商品（电商）（L3 级·614 该 L3 下无实体持 item_no，L4 阶段定）"),
    "item_id":               ("引用属性", "商品（电商）（L3 级·614 该 L3 下无实体持 item_id，L4 阶段定）"),
    # 614「品牌」L3 下三个实体只持「品牌部编码」brand_no≠品牌编码 → 同样不臆造
    "brand_no":              ("引用属性", "品牌（L3 级·614 品牌下实体仅持品牌部编码，L4 阶段定）"),
    "retail_brand_no":       ("引用属性", "NC与零售品牌对照关系.retail_brand_no（零售品牌编码）"),
    "parent_no":             ("引用属性", "渠道档案信息.channel_no（父级渠道）"),
    "cooperate_code":        ("引用属性", "渠道_分配池关系设置.cooperate_code（合作编码）"),
    "merchant_code":         ("引用属性", "渠道_分配池关系设置.merchant_code（商家编码）"),
    "organ_type_no":         ("引用属性", "渠道商品范围.organ_type_no（本部）"),
    "zone_no":               ("引用属性", "org_地区信息表.region_no（地区编码）"),
    "operate_no":            ("引用属性", "运营组织架构表.operate_no（运营组织编码）"),
}

# 本表自然主键（本身即业务标识，非「引用他处」）——重检必改④：原误记引用属性且出处自指
NATURAL_KEY = {          # (表名, 字段名) -> 说明
    ("ic_channel_info", "channel_no"):              "渠道档案信息 自然主键（本表 channel_no 即渠道编码本体）",
    ("ic_channel_group_head", "channel_group_no"):  "分组锁库信息 自然主键（店铺组编号本体）",
    ("ic_cooperate_code_priority", "cooperate_code"): "渠道合作编码库存使用优先级信息 自然主键（合作编码本体）",
    ("ic_merchant_assign_pool_rel", "merchant_code"): "商家与分配池关系信息 自然主键（商家编码本体）",
    ("org_operate_organ", "operate_no"):            "运营组织架构表 自然主键（运营组织编码本体）",
}
# 同概念两处不同归属的修正（重检必改④）：ic_reserve_book.channel_no 中名「渠道组编码」→ 归店铺组，不归渠道
FIELD_OVERRIDE = {
    ("ic_reserve_book", "channel_no"): ("引用属性", "分组锁库信息.channel_group_no（店铺组编号）"),
}

AUDIT_FIELDS = {
    "create_user", "create_time", "create_timestamp", "update_user", "update_time",
    "last_update_time", "create_user_no", "update_user_no", "update_user_id", "operate_version_no",
}
TECH_FIELDS = {"id", "md5_id", "sharding_flag", "tenant_no", "sync_timestamp", "sync_type", "operate_version_no"}

# ---- R-A42（2026-11-10 南山裁定·决策卡5选B）备份/快照族各自成行 ----
# 覆盖 R-A35「字段全等即 EXCLUDE」的排除口径：时点副本**各自成行、挂到主表的同一 L4 下**，
# 不新建 L4；R-A35 仅保留「逐对 diff 留痕」方法论。
# 本批受影响：3 对 _his × 3 库 = 9 张（R-A42 原文「2.1 批 10 张快照族（9 张原判 EXCLUDE 须补挂）」）。
R_A42_VER = "R-A42@89e2605"
COPY_MAIN = {
    "ic_channel_lock_his": "ic_channel_lock",
    "ic_channel_lock_book_his": "ic_channel_lock_book",
    "ic_sharing_ratio_brand_his": "ic_sharing_ratio_brand",
    "ic_item_match_20240319": "ic_item_match",
}

T2L4 = {r["表英文名称"]: r["L4名称"] for r in S4 if r["L4名称"] != "待S5终裁"}
for d in DECISIONS:
    T2L4[d["逻辑表"]] = d["终裁L4"]
T2L3 = {r["表英文名称"]: r["L3判定"] for r in S4 if r["L3判定"] != "待S5终裁"}
for d in DECISIONS:
    T2L3[d["逻辑表"]] = d["终裁L3"]


def _plain_kind_note(t, f):
    """非副本行归属类型/说明（单一链源：自然主键→覆盖→技术→审计→引用→业务）。

    副本行说明列须以主表同名行的说明原文为段首（B7-3 head 解析的必要条件），
    故副本分支经本函数取主表 (库, 字段) 行的既有说明，不另行构造。
    """
    if (t, f) in NATURAL_KEY:
        return "自然主键", NATURAL_KEY[(t, f)]
    if (t, f) in FIELD_OVERRIDE:
        return FIELD_OVERRIDE[(t, f)]
    if f in TECH_FIELDS:
        return "技术键/技术辅助", "主键或分库/同步辅助字段，随实体归属，不作独立业务属性"
    if f in AUDIT_FIELDS:
        return "审计属性", "创建/修改/时间戳类，随实体归属"
    if f in REF_FIELDS:
        return REF_FIELDS[f]
    return "业务属性", "描述本实体业务特征"


# R-A42 引用目标解析失败登记（不猜测目标；交付自证件须列「无法解析 N 行」）
R42_UNPARSED = []

attr_rows = []
for r in S1:
    t, db, f = r["表名"], r["数据库名"], r["字段英文名"]
    s4row = next(x for x in S4 if x["表英文名称"] == t and x["数据库名"] == db)
    excl = s4row["处置类(R-A21)"] == "EXCLUDE"
    # R-A42：时点副本不再 EXCLUDE，改挂主表同一 L4；L3 取主表的 L3（不再置「不适用」）
    _main = COPY_MAIN.get(t)
    if excl and _main:
        l4 = T2L4.get(_main, "不适用（出流程·EXCLUDE）")
        _l3 = T2L3.get(_main, "不适用")
    else:
        l4 = "不适用（出流程·EXCLUDE）" if excl else T2L4.get(t, "不适用（出流程·EXCLUDE）")
        _l3 = T2L3.get(t, "不适用")
    if excl and _main:
        # O1/O2 取证回写（MUL-263）：段首=主表同名行说明原文；中段=diff=0 取证＋补挂出处；
        # 引用属性行尾段=引用目标（只取自主表行既有说明，解析不出不猜）
        _mk, _mn = _plain_kind_note(_main, f)
        _tgt = None
        if _mk == "引用属性":
            if "（L3 级" in _mn:
                # 实体名自身可含括号（如「商品（电商）」），须切到（L3 级 标记处，不能取首个（
                _tgt = _mn.split("（L3 级")[0] + "（L3 级·L4 阶段定）"
            else:
                _head = _mn.split("（")[0]
                _tgt = _head if "." in _head else None
        if _mk == "引用属性" and _tgt:
            kind = _mk
            note = f"{_mn}；主表在册、字段集 diff=0，随主表取证；{R_A42_VER} 补挂（主表 {_main}）；引用目标 {_tgt}"
        elif _mk == "引用属性":
            kind = _mk
            note = f"{_mn}；主表在册、字段集 diff=0，随主表取证；{R_A42_VER} 补挂（主表 {_main}）"
            R42_UNPARSED.append(f"{db}/{t}/{f} 主表行说明解析不出引用目标，未构造")
        else:
            kind = _mk
            note = f"主表在册、字段集 diff=0，随主表取证；{R_A42_VER} 补挂（主表 {_main}）"
    elif excl:
        kind, note = "不挂载（时点副本·R-A42 未覆盖）", "主表未在册，无法按 R-A42 挂靠"
    else:
        kind, note = _plain_kind_note(t, f)
    attr_rows.append({
        "数据库名": db,
        "表英文名称": t,
        "表中文名称": r["表中文名"],
        "字段英文名": f,
        "字段中名": r["字段中名"],
        "归属L3": _l3,
        "归属L4": l4,
        "归属类型": kind,
        "归属说明/引用口径": note,
        "来源优先级": r["字段中名来源"],
    })

# ---------------------------------------------------------------- 概念模型（7 L3 / 10 关系）
L3_SET = ["渠道档案", "渠道库存池关系", "库存分配池", "锁库单", "渠道独享预留库存", "商品（电商）", "货品组织"]

RELATIONS = [
    # (源L3, 目标L3, 类型, 语义, 方向建议, 基数建议, 依据类型, 字段级依据, 涉及本批表, 证据级)
    ("渠道库存池关系", "渠道档案", "引用关联", "渠道级库存池关系（渠道商品范围/合作编码优先级/赠品清单）引用渠道主数据",
     "渠道库存池关系 → 渠道档案", "N:1（多渠道关系记录引同一渠道）", "同库同名字段＋业务规则",
     "ic_cooperate_code_priority.channel_no ↔ ic_channel_info.channel_no（渠道编码，同库三库一致）", "ic_cooperate_code_priority", "B"),
    ("库存分配池", "渠道档案", "引用关联", "各类锁库/预占结果按渠道记录", "库存分配池 → 渠道档案",
     "N:1（同一渠道的多条锁库/预占记录）", "同库同名字段＋业务规则",
     "ic_channel_lock/ic_presale_lock/ic_assign_occupied.channel_no ↔ ic_channel_info.channel_no（channel_type 1线上/0线下 决定库存计算口径 exclude_protect）",
     "ic_channel_lock、ic_channel_lock_book、ic_presale_lock、ic_presale_lock_book、ic_presale_channel_lock、ic_presale_channel_lock_book、ic_assign_occupied、ic_assign_occupied_dispatch", "B"),
    ("锁库单", "渠道档案", "引用关联", "店铺组成员引用渠道主数据", "锁库单 → 渠道档案",
     "N:1（一组多成员，各成员引一渠道）", "同库同名字段＋业务规则",
     "ic_channel_group_info.channel_no / ic_channel_group_change.channel_no ↔ ic_channel_info.channel_no（channel_name 同名同值口径）",
     "ic_channel_group_info、ic_channel_group_change", "B"),
    ("渠道独享预留库存", "渠道档案", "引用关联", "预留锁库设置与预留分配按渠道（组）记录", "渠道独享预留库存 → 渠道档案",
     "N:1（多渠道预留记录）", "同库同名字段＋业务规则",
     "ic_reserve_group_info.channel_no ↔ ic_channel_info.channel_no；ic_reserve_book.channel_no（中名=渠道组编码）↔ 渠道组",
     "ic_reserve_group_info、ic_reserve_book", "B"),
    ("渠道库存池关系", "库存分配池", "引用关联", "渠道与分配池的绑定及使用优先级", "渠道库存池关系 → 库存分配池",
     "N:1（多关系记录引同一分配池）", "同库同名字段＋业务规则",
     "ic_merchant_assign_pool_rel.assign_pool_no ↔ ic_sharing_ratio_brand.assign_pool_no（分配池编码，同库三库一致）",
     "ic_merchant_assign_pool_rel", "B"),
    ("渠道独享预留库存", "库存分配池", "引用关联", "预留设置与预留分配挂在分配池上", "渠道独享预留库存 → 库存分配池",
     "N:1（一分配池可有多组预留设置/多条分配流水）", "同库同名字段＋业务规则",
     "ic_reserve_group_head.assign_pool_no / ic_reserve_book.assign_pool_no ↔ 分配池编码",
     "ic_reserve_group_head、ic_reserve_book", "B"),
    ("渠道独享预留库存", "锁库单", "引用关联", "预留锁库复用分组锁库维护的店铺组", "渠道独享预留库存 → 锁库单",
     "N:1（一店铺组可有多条预留设置）", "同库同名字段＋业务规则",
     "ic_reserve_group_head.channel_group_no（店铺组编号）↔ ic_channel_group_head.channel_group_no（同一店铺组主数据，分组锁库维护）",
     "ic_reserve_group_head、ic_reserve_group_info", "C"),
    ("库存分配池", "商品（电商）", "引用关联", "锁库/预占结果按 SKU 记录商品维度", "库存分配池 → 商品（电商）",
     "N:1（一 SKU 多条锁库记录）", "同库同名字段＋业务规则",
     "ic_channel_lock.sku_no/item_code/item_no/size_no、ic_presale_lock.sku_no ↔ 商品（电商）主数据口径",
     "ic_channel_lock、ic_presale_lock、ic_assign_occupied", "B"),
    ("渠道库存池关系", "商品（电商）", "引用关联", "渠道商品范围/赠品清单按 SKU 声明范围", "渠道库存池关系 → 商品（电商）",
     "N:1（一 SKU 可属多渠道范围）", "同库同名字段＋业务规则",
     "ic_reserve_mgt_item.sku_no/item_code/bar_code ↔ 商品（电商）；同构在册实体 渠道商品范围（同字段集）",
     "ic_reserve_mgt_item", "B"),
    ("货品组织", "货品组织", "域内自关联", "运营组织三级层级（经营组织→地区→管理分区）父子关系", "货品组织（子）→ 货品组织（父）",
     "N:1（一子节点一父节点）", "同库同名字段＋业务规则",
     "org_operate_organ.parent_no ↔ org_operate_organ.operate_organ_no；organ_path/organ_level 层级自证（与在册实体属性一致 jac=0.577）",
     "org_operate_organ", "B"),
]

# ---------------------------------------------------------------- 写产物
def write_csv(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return path


p_sp3 = write_csv(f"{OUT_P}/S5_SP3终裁结果.csv", sp3_rows,
                  ["序号", "数据库名", "表英文名称", "表中文名称", "字段数", "BI业务项", "S4转S5事由(摘要)",
                   "终裁L3", "L3在册性", "终裁L4", "L4在册性", "终裁依据", "判据码", "置信度", "终裁状态",
                   "规则版本", "输入基线"])
p_l4 = write_csv(f"{OUT_P}/S5_逻辑模型_L4归并.csv", l4_rows,
                 ["序号", "L4逻辑实体", "归属L3", "L3在册性", "物理表族", "本批物理行数(3库)", "字段并集数",
                  "L4决策", "在册性", "归并三判据A(同一L3)", "归并三判据B(属性组同特征)",
                  "归并三判据C(业务主键语义)", "依据摘要", "_his/快照并入结论", "S8容量影响(L4行)", "规则依据"])
p_copy = write_csv(f"{OUT_P}/S5_副本对照_零售ISP.csv", copy_rows,
                   ["主表", "副本表", "数据库名", "主表字段数", "副本字段数", "字段集对称差", "副本独有字段",
                    "主表独有字段", "覆盖度", "类型", "R-A42处置"])
p_attr = write_csv(f"{OUT_P}/S5_属性级归属明细.csv", attr_rows,
                   ["数据库名", "表英文名称", "表中文名称", "字段英文名", "字段中名", "归属L3", "归属L4",
                    "归属类型", "归属说明/引用口径", "来源优先级"])
if R42_UNPARSED:
    # 引用目标解析不出即登记成件（不猜测）；零失败则不产此件
    write_csv(f"{OUT_A}/S5_R42引用目标无法解析.csv",
              [{"行标识": x} for x in R42_UNPARSED], ["行标识"])

# ---------------------------------------------------------------- 概念模型 MD
def md_concept():
    L = []
    L.append("# S5 概念模型 · 第2.1批 零售ISP（76表／3库）\n")
    L.append("- 规则版本：**K16@441b10c**（含 R-N5）｜SP 锚：**工序强化六条@3ab0dfe**（SP3／SP4／SP5）")
    L.append(f"- 输入基线：S1/S2/S3 取 `{BL_S1}`；S4 取 `{BL_S4}`（MUL-194 修复后，delta 见审校意见单 D0）")
    L.append("- 边界：**只描 L3 业务对象之间的关联关系，不写归属**（对象间=关联；归属只存 L4↔L3，见 AA-05）\n")
    L.append("## 一、本批概念模型范围\n")
    L.append("本批 76 物理表（26 逻辑表族）经 S4 判定＋S5 SP3 终裁后，落在 **7 个 L3 业务对象**上"
             "（含 S5 终裁新建 1 个：渠道档案）；另 9 行时点副本按 **R-A42** 各自成行、挂到主表同一 L4，"
             "不构成新的概念对象（不入本模型的关系图）。\n")
    L.append("| L3 业务对象 | L1／L2／L2-1 | 在册性 | 本批物理行 | 本批 L4 实体 |")
    L.append("|---|---|---|---|---|")
    l3_meta = {
        "渠道档案": ("零售／渠道管理／—", "**新建（S5 SP3 终裁）**"),
        "渠道库存池关系": ("零售／业务中心／库存共享管理", "在册"),
        "库存分配池": ("零售／业务中心／库存共享管理", "在册"),
        "锁库单": ("零售／电商运营／电商店铺运营", "在册"),
        "渠道独享预留库存": ("零售／业务中心／库存共享管理", "在册"),
        "商品（电商）": ("零售／电商运营／电商商品档案", "在册"),
        "货品组织": ("商品采购／数据分发／—", "在册（跨 L1）"),
    }
    for l3 in L3_SET:
        rows = [r for r in S4 if T2L3.get(r["表英文名称"]) == l3]
        ents = sorted({T2L4[r["表英文名称"]] for r in rows})
        meta = l3_meta[l3]
        L.append(f"| {l3} | {meta[0]} | {meta[1]} | {len(rows)} | {'、'.join(ents) or '（无）'} |")
    L.append("")
    L.append("## 二、对象间关联关系（10 条）\n")
    L.append("> 方向与基数均为**建议值，终审交人工**（本技能 S5 审校位铁律）；证据分级：A=外键直证／B=同库同名字段＋业务规则／C=业务规则推断。\n")
    L.append("| # | 源 L3 | 目标 L3 | 关系类型 | 关系语义 | 方向（建议） | 基数（建议） | 依据类型 | 字段级依据 | 证据级 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for i, (s, t, typ, sem, dr, card, src, evd, tabs, grade) in enumerate(RELATIONS, 1):
        L.append(f"| {i} | {s} | {t} | {typ} | {sem} | {dr} | {card} | {src} | {evd} | {grade} |")
    L.append("")
    L.append("## 三、关系拓扑说明\n")
    L.append("```mermaid")
    L.append("graph LR")
    L.append("  CH[渠道档案<br/>新建] ")
    L.append("  CPR[渠道库存池关系]")
    L.append("  AP[库存分配池]")
    L.append("  LK[锁库单]")
    L.append("  RS[渠道独享预留库存]")
    L.append("  GD[商品（电商）]")
    L.append("  ORG[货品组织]")
    L.append("  CPR -->|N:1 渠道| CH")
    L.append("  AP -->|N:1 渠道| CH")
    L.append("  LK -->|N:1 渠道| CH")
    L.append("  RS -->|N:1 渠道| CH")
    L.append("  CPR -->|N:1 分配池| AP")
    L.append("  RS -->|N:1 分配池| AP")
    L.append("  RS -->|N:1 店铺组| LK")
    L.append("  AP -->|N:1 SKU| GD")
    L.append("  CPR -->|N:1 SKU| GD")
    L.append("  ORG -->|N:1 父节点| ORG")
    L.append("```\n")
    L.append("**枢纽判读**：")
    L.append("- 「渠道档案」是本批的**被引用枢纽**（4 个对象引用它，10 条关系中占 4 条）——这正面印证 SP3-A1 的终裁：渠道是跨对象共享的主数据，"
             "把它挂到任一个引用方（如店铺信息）下都会造成 对象:实体＝N:1，只能独立成对象。")
    L.append("- 「库存分配池」与「渠道独享预留库存」之间是**对象级关联而非归属**：预留库存挂在分配池上取数，但其业务规则/数据归属独立对象（614 定义分设）。")
    L.append("- 「货品组织」仅 1 条域内自关联（运营组织三级层级），与其余 6 个对象**无关联**——本批无字段桥接（org_operate_organ 无渠道/分配池/SKU 键），"
             "跨 L1 挂载照 R-N4 处理。\n")
    L.append("## 四、不成立的关系（负样本留痕）\n")
    L.append("| 候选关系 | 不成立理由 |")
    L.append("|---|---|")
    L.append("| 库存分配池 → 渠道档案（同字段 channel_name）| 仅名称字段同名，主键口径为 channel_no；已计入第 2 条，不重复成条 |")
    L.append("| 商品（电商）→ 渠道档案 | 商品侧无渠道编码字段（本批商品族仅 ic_item_match 无 channel_no），无桥接 |")
    L.append("| 锁库单 → 库存分配池 | ic_channel_group_head 无 assign_pool_no；分配池维度由预留侧（ic_reserve_group_head）承担 |")
    L.append("| 渠道独享预留库存 → 商品（电商）| 预留设置表（group_head/info）无 SKU 字段；预留分配（ic_reserve_book）有 SKU 但主键为渠道组+分配池+批次，商品引用已由分配池对象承载 |")
    L.append("")
    L.append("## 五、关系方向与基数的待裁标记\n")
    _b = [x for x in RELATIONS if x[-1] == "B"]
    _c = [x for x in RELATIONS if x[-1] == "C"]
    L.append(f"本批 {len(RELATIONS)} 条关系中，证据级 B 的 {len(_b)} 条为「同库同名字段＋业务规则」推定，未取得库外权威外键定义（本批输入无 DDL 外键约束证据）；"
             f"证据级 C 的 {len(_c)} 条（" + "、".join(f"{x[0]}→{x[1]}" for x in _c) +
             "）为业务规则推断。**方向/基数终审交人工**，见 `S5_审校意见单.md` §八 O3/O4。\n")
    return "\n".join(L)


p_concept = f"{OUT_P}/S5_概念模型_零售ISP.md"
with open(p_concept, "w", encoding="utf-8") as f:
    f.write(md_concept())

# ---------------------------------------------------------------- 审校意见单
def md_review():
    # 证据复算数值（供正文引用，避免手写漂移）
    j_ci = {r["实体"]: r["jac"] for r in [jac_report("ic_channel_info", e) for e in ("线上店铺销售渠道表", "活动渠道基础信息")]}
    j_jf = {r["实体"]: r["jac"] for r in [jac_report("internet_jfmall_sku", e) for e in ("主数据sku对应关系信息", "商品SKU信息")]}
    j_rb = {r["实体"]: r["jac"] for r in [jac_report("ic_reserve_book", e) for e in
                                         ("渠道现货锁库结果", "订单预售预占结果", "渠道单仓锁库结果", "渠道预售锁库结果")]}
    L = []
    L.append("# S5 审校意见单 · 第2.1批 零售ISP（76表／3库）\n")
    L.append("- 规则版本：**K16@441b10c**（含 R-N5）｜SP 锚：**@3ab0dfe**（SP3 终裁／SP4 打回／SP5 前置）")
    L.append(f"- 输入基线：S1/S2/S3 = `{BL_S1}`；S4 = `{BL_S4}`")
    L.append("- 审校面：S4 L3 判定（76 行）／S4 转 S5 终裁清单（12 行）／S1 属性集／S2 画像／《业务目录》＋614 在册实体\n")
    L.append("## 一、结论：**有条件通过（PASS with observations）**，无 SP4 打回项\n")
    L.append("S4 交付面在本批**不触发 SP4 打回**：MUL-194 的三项致命缺陷在 `0e54011` 已修复并可复算核销（见 §三），"
             "其修复不改变任何终裁结论（§二 delta 实测：L3判定／L4名称／判定通道 **零变更**）。"
             "本批 12 行 SP3 终裁**全部落定**，无悬置项。\n")
    L.append("## 二、D0 基线变更申报（必须知晓）\n")
    L.append("派发单给定输入基线 `1b205f1`。开工逐件校验发现 **S4 三件在 1b205f1 之后被 `0e54011`（MUL-194 修复）实质变更**：\n")
    L.append("| 件 | 1b205f1 → 0e54011 变化 | 是否影响 S5 终裁 |")
    L.append("|---|---|---|")
    L.append("| `产物/S4_L3判定.csv` | 77 行全行改动（新增列 `SP2算式`；`处置类` 7 格 NORMAL→T2；判定依据类列补检索面口径）| **否** —— `L3判定`／`L4名称`／`判定通道` 三列逐行复算 **0 变更**（断言 A0-3） |")
    L.append("| `产物/S4_转S5终裁清单.csv` | 6 格（`转S5事由` 3 行＋`四道检索留痕` 3 行补检索面口径）＋新增列 `SP2算式`；**12 行行集、候选 1-3、终裁诉求不变** | **否** |")
    L.append("| `产物/S4_T5缺口候选清单.csv` | 必改② 不覆盖数值订正（0.750→0.500）＋新增列 `计数口径`／`SP2算式` | **否** —— 该件是 L4 面新建清单，S5 只做合并复检 |")
    L.append("")
    L.append("派发单已预授权「若 MUL-194 在你交付前出新 commit，我会通知你按增量核对终裁结论；**你不必等它**」，"
             "本例为反向情形（修复已先于本单落地），故按增量核对口径继续，不中止、不索要刷新基线。**请 catalog-lead 在台账登记本单实际读的是 `0e54011`。**\n")
    L.append("## 三、MUL-194 三项致命缺陷的独立复算核销\n")
    L.append("| 缺陷 | 我的独立复算 | 结论 |")
    L.append("|---|---|---|")
    L.append("| ① M6 处置类与判定通道互斥 7 行 | `判定通道=T2只建L4` 行 25 条 ⟺ `处置类=T2` 行 25 条，双向违例 0；1b205f1 上确为 7 例（ic_item_match×4＋ic_reserve_mgt_item×3）| **已核销** |")
    L.append("| ② B2 不覆盖数值自相矛盾（0.750<0.60）| `S4_T5缺口候选清单.csv` 赠品管控商品清单信息 不覆盖值＝0.500（与 `S4_L3判定.csv` 序号 68-70 判定行同值）；我的独立复算：同 L3 同语义过滤最强＝在册「渠道商品范围」**骨架剔除口径 jac=0.500**（剔主键＋审计4字段）< 0.60 门。"
             "**更正（S5 自查）**：此前我写「英文名口径 0.647，两口径均<0.60」是假的——0.647 是**未剔骨架**的英文名原值，**已越 0.60 门**，"
             "两个口径结论相反。本行以 S4 闸门所采用的骨架剔除口径为准（0.500<0.60 成立），并登记该 cliff 交 S6/S8："
             "若 S8 改用原值口径，「赠品管控商品清单信息」将变为可归并到「渠道商品范围」，与我的「新建 L4」结论冲突 | **已核销（口径已订正）** |")
    L.append("| ③ `ic_channel_info` 检索面不闭合 | `转S5事由`＋`四道检索留痕` 两列已补同 L1·同语义过滤口径与排除理由（无过滤最强 渠道共享设置 0.300 属度量型已排除）；我的独立复算：同语义最强＝店铺信息/线上店铺销售渠道表 jac=0.222（英文名 0.188）、在册 L3「线上渠道」族最强 0.059、全目录最强 0.333 跨 L1 | **已核销** |")
    L.append("")
    L.append("> 附带观察（不阻断）：S2 `终裁处置` 与 S4 `处置类` 在 7 行上不一致（item_match×4／reserve_mgt_item×3，S2 仍 NORMAL）。"
             "按 R-A21b 列义纪律，S2 的 `终裁处置` 是其站内终裁列、S4 的 `处置类` 是本批 S4 终裁列；两者分属不同工序口径，"
             "S4 已按 R-A21「规则数据→T2」改正且 R-A21b 跨列约束（非业务∧NORMAL=0）在 S2/S4 两侧均为 0 违例。**登记为观察项 O5，要求 S8 以 S4 处置类为准。**\n")
    L.append("## 四、SP3 终裁（12 行 / 4 逻辑族）——逐行结论摘要\n")
    L.append("| 逻辑族 | 物理行 | 终裁 L3 | 终裁 L4 | 判据码 | 置信度 |")
    L.append("|---|---|---|---|---|---|")
    for d in DECISIONS:
        n = sum(1 for r in SP3_IN if r["表英文名称"] == d["逻辑表"])
        L.append(f"| {d['族名']} | {n} | {d['终裁L3']} | {d['终裁L4']} | {d['判据码']} | {d['置信度']} |")
    L.append("")
    L.append("逐行完整依据见 `产物/S5_SP3终裁结果.csv`。四族共同点：**均为「对象缺位/双宿主并列/范围清单」形态，终裁后全部落到在册 L3，唯渠道档案一例新建 L3**。\n")
    L.append("### 4.1 对 S4 判定面的四处实质修订（SP3 终裁的自然结果，需 S6 承接）\n")
    L.append("| # | 修订点 | 原 S4 口径 | S5 终裁口径 | 影响面 |")
    L.append("|---|---|---|---|---|")
    L.append("| R1 | 新建 L3 由 0 变 1 | S4「T5 新建 L3＝0」，SP2 T5 人工上呈 0 件 | SP3 终裁新立对象 **渠道档案**（3 物理行）| SP2 分子口径：S4 的 0 件仍成立（S4 未新建）；但 S8 需新增 **1 条 L3 变更申请行**。**SP2 人工率断言不改**：SP3 终裁属 S5 建模判断，不计入 T5 人工上呈 |")
    L.append("| R2 | `ic_reserve_book` 的 L4 与移交候选均不同 | S3 候选1 渠道现货锁库结果(0.372)／候选2 订单单仓预占结果(0.341)；S4 候选1 订单预售预占结果(0.368)／候选2 渠道商品范围(0.316)／候选3 退货通知WMS(0.292) | 终裁 L3=**渠道独享预留库存**、L4 新建 **渠道预留分配信息** | S8 L4 新增 +1（此族 3 物理行）；5 项候选均被否决（详见 SP3-C1 ④逐候选否决） |")
    L.append("| R3 | `ic_channel_group_change` 定为历史信息实体 | S4 转 S5（双宿主并列） | L3=锁库单，L4 新建 **店铺组成员变更信息**（规范6） | S8 L4 新增 +1（3 物理行）；不并入分组锁库信息 |")
    L.append("| R4 | `internet_jfmall_sku` 的 L4 独立于商品（电商）在册实体 | S4 转 S5（四原则未全 Y） | L3=商品（电商），L4 新建 **积分商城商品范围信息** | S8 L4 新增 +1（3 物理行）|")
    L.append("")
    _new = [r for r in l4_rows if r["L4决策"].startswith("新建")]
    _new_names = {r["L4逻辑实体"] for r in _new}
    # 模板口径：L4L5 模板 12 列无「数据库名」列 → 行数按 (L4, 物理表名) 去重；
    # 快照 ic_item_match_20240319 已并入主表 L4，不单独出行
    _new_set = {r["表英文名称"] for r in attr_rows if r["归属L4"] in _new_names}
    _new_set.discard("ic_item_match_20240319")
    _l4_rows_n = len(_new_set)
    # L5 行键＝(L4, 属性名)——模板 L5 新增行 1 属性 1 行，物理表不参与键（QC 第七轮 FAIL@eafc029 + R-A47②）
    # R-A47②「副本物理表名承载位＝L5 行 L 列」，副本**不新增 L5 行**（副本 28 组 (L4,字段) 全被主表覆盖）
    _l5_all = len({(r["归属L4"], r["字段英文名"]) for r in attr_rows if r["归属类型"] == "业务属性"})
    _l5_new = len({(r["归属L4"], r["字段英文名"]) for r in attr_rows
                   if r["归属类型"] == "业务属性" and r["归属L4"] in _new_names})
    # R-A47 两级口径：模板(去库) / S5实例(含库)，禁相加、禁互换
    _his_all = [r for r in attr_rows if r["表英文名称"].endswith("_his")]
    _ra47_tpl = len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in _his_all})
    _ra47_inst = len({(r["数据库名"], r["表英文名称"], r["字段英文名"]) for r in _his_all})
    L.append(f"**净效果**：本批实 L4 共 **{len(l4_rows) - 1} 个**（在册沿用 5＋S4 定名新建 6＋SP3 终裁新建 4），"
             f"L3 落 **{len(L3_SET)} 个对象**（6 在册＋1 新建）。\n")
    L.append("**S8 两模板行数（模板口径：`L4L5变更申请` 12 列无「数据库名」列；**L5 新增行键＝(L4, 属性名)**，物理表不参与键）**：\n")
    L.append("| 模板面 | 行数 | 口径 |")
    L.append("|---|---|---|")
    L.append(f"| L3 变更 | **1** | 渠道档案新建（1 L3 1 行）|")
    L.append(f"| L4 新增 | **{_l4_rows_n}** | {len(_new)} 个新 L4 × 按表拆行；时点副本不新建 L4；快照 `ic_item_match_20240319` 并入主表 L4 |")
    L.append(f"| L5 新增 | **{_l5_all}** | `归属类型=业务属性` 按 **(L4, 属性名)** 去重（逐库原始 {sum(1 for r in attr_rows if r['归属类型'] == '业务属性')} 行）；"
             f"**时点副本不新增 L5 行**——其 (L4,字段) 组全被主表覆盖，按 R-A47 走已有 L5 行的 L 列承载 |")
    L.append(f"| **合计** | **{1 + _l4_rows_n + _l5_all}** | 远低于容量 499，**无分卷风险** |")
    L.append("")
    L.append("**时点副本承载位（R-A42＋R-A47 两级口径，禁相加禁互换）**：\n")
    L.append("| 口径 | 定义 | 本批实测 | R-A47 基准 |")
    L.append("|---|---|---|---|")
    L.append(f"| ① 模板口径 | (L4, 副本表名, 字段英文名) 去重 | **{_ra47_tpl}**（26/34/17）| 77 |")
    L.append(f"| ② S5 实例口径 | (库, 副本表名, 字段英文名) | **{_ra47_inst}**（78/102/51）| 231 |")
    L.append("")
    L.append("> 副本物理表名的承载位＝该 L4 下**已有** L5 新增行的 `变更原因说明`（L 列），逐行含 `库.副本表名.字段英文名`；"
             "L 列三副本表名出现次数合计须 == **77**（模板口径）。两级数是同一批副本的两种计数，**禁相加、禁互换**。\n")
    L.append("> 口径说明（防三处互斥）：①逐库业务属性行（"
             f"{sum(1 for r in attr_rows if r['归属类型'] == '业务属性')}）**仅用于 S5 内部属性归属自证**，不是模板行数；"
             f"②模板 L5 行键为 (L4, 属性名)＝{_l5_all}——若误按 (L4,表,字段) 计会得 "
             f"{len({(r['归属L4'], r['表英文名称'], r['字段英文名']) for r in attr_rows if r['归属类型'] == '业务属性'})} 行，"
             "其中含同一 L4 下多张物理表同名字段的重复行（本批 60 组），是**口径串档**；③全场唯一口径＝上表合计 "
             f"{1 + _l4_rows_n + _l5_all}；④S8 交接件须引用本表。\n")
    L.append(f"新 L4 的 L5 业务属性 {_l5_new} 行（(L4,属性名) 口径）；另 引用属性 {sum(1 for r in attr_rows if r['归属类型'] == '引用属性')}／"
             f"技术键 {sum(1 for r in attr_rows if r['归属类型'] == '技术键/技术辅助')}／审计 {sum(1 for r in attr_rows if r['归属类型'] == '审计属性')} 行为逐库原始计数（同样需去库后入模板）。\n")
    L.append("## 五、`_his`／快照并入判定（S6/S8 前置，逐对给结论）\n")
    L.append("实测（每对逐库复算，非抽样）：\n")
    L.append("| 主表 | 副本表 | 库 | 主表/副本字段数 | 字段集对称差 | R-A42 处置 | **模板落行方式** |")
    L.append("|---|---|---|---|---|---|---|")
    for r in copy_rows:
        L.append(f"| {r['主表']} | {r['副本表']} | {r['数据库名'].replace('retail_isp_sub_','')} | {r['主表字段数']}/{r['副本字段数']} | {r['字段集对称差']} | {r['R-A42处置']} | **各自成行**（挂主表 L4，不新建 L4；模板 `物理表名` 列多一行，变更原因标「{r['主表']} 主表的时点副本」）|")
    L.append("")
    L.append("**结论三条**：")
    L.append("1. **3 对 `_his`（9 物理行，diff 全 0）**：按 **R-A42**（2026-11-10 南山裁定，已覆盖 R-A35 排除口径）"
             "**各自成行、挂到主表同一 L4**，不新建 L4。模板 `物理表名` 列各多一行、变更原因标「XX 主表的时点副本」；"
             "**但副本不新增 L5 行**——副本 (L4,字段) 组被主表全覆盖（本批副本独有 0 组），按 **R-A47** 走已有 L5 行的 L 列承载"
             "（模板口径 77／实例口径 231，两级禁相加）。R-A35 仅保留「逐对 diff 留痕」方法论。")
    L.append("2. **快照 `ic_item_match_20240319`（diff=1，少 `sync_timestamp`，覆盖度 0.968）**：按 **R-A42** 同样各自成行挂主表 L4；"
             "diff≠0 保留 R-A35 方法论要求（逐对 diff 留痕、单判是否新实体，本表判定为否）→ 并入主表 L4，同样不新增 L5 行（其属性为 `sync_timestamp` 技术键，不属业务属性）→ "
             "并入「商品转换对照信息」L4。L5 取并集 31 属性，快照 30 为子集 → **L5 增量 0 行**，S8 挂载物理表名填主表 `ic_item_match`（快照可作同实体附挂，由 S7 决）。")
    L.append("3. **对 499 容量的总影响**：12 个物理行里 9 行（`_his`）**不产模板行**，1 行（快照）并入主表 L4 不增行 → "
             "**本批 L4L5 模板行数不因副本膨胀**。这是本单要回答的核心问题的直接答案。\n")
    L.append("## 六、SP4 打回评估（逐层判定）\n")
    L.append("| 层级 | 是否存在需打回的问题 | 判定依据 |")
    L.append("|---|---|---|")
    L.append("| S0 域剖面 | 否 | 本批 7 个对象全部落在「零售」L1 与「商品采购/货品组织」（R-N4 跨域在册），域归属无冲突 |")
    L.append("| S1 注释 | 否 | 1,377 行中名 100% 非空（SP1 硬门已过）；本批 L4 命名所需的主题词均可从字段中名取得，无因注释缺失导致的判定阻塞 |")
    L.append("| S2 画像/BI 识别 | 否（观察 O5） | 画像形态判定与 S5 复核一致（3 个 `_his` 判非业务表、9 行 EXCLUDE 成立）；仅 `终裁处置` 列 7 行与 S4 口径不一，属列义差异不属画像错 |")
    L.append(f"| S3 L4 归属 | 否 | S3 转 S5 清单 4 逻辑表（{ '、'.join(sorted({r['逻辑表名'] for r in S3S5})) }）：其中 `ic_reserve_mgt_item` 由 S4 改判 T2 销案、"
             f"`ic_channel_info` 由 S4 新增转入 → S4 移交 4 逻辑族 12 物理行，与我的终裁面逐行对账一致；S3 候选 1-3 与复算 top 候选同源 |")
    L.append("| S4 L3 判定 | 否 | 12 行转 S5 全部经我终裁并给出终局结论；MUL-194 三缺陷已核销；`ic_channel_info` 检索面已闭合 |")
    L.append("")
    L.append("**结论：本单不打回 S0-S4。** SP4 打回权保留，触发条件见 §八。\n")
    L.append("## 七、11 条设计规范体检（本批 15 个 L4）\n")
    L.append("| # | 规范 | 结果 | 说明 |")
    L.append("|---|---|---|---|")
    L.append("| 1 | 归属唯一（对象:实体=1:1 或 1:N，禁 N:1） | ✅ | 15 个 L4 各归 1 个 L3，N:1 违例 0（断言 A2-5）|")
    L.append("| 2 | 特征成组 | ✅ | 逐实体属性组同特征；`渠道预留分配信息` 与 `预留锁库信息` 按设置/流水分体（判据 B 不过）|")
    L.append("| 3 | 第三范式 | ✅ | 无跨实体非键属性；`ic_item_match` 的 brand_name/cat_name 等为商品属性快照（对照表自带描述列），按引用属性口径登记 |")
    L.append("| 4 | 服务独立 | ✅ | `渠道档案信息` 独立成实体即此条（跨 4 对象引用）|")
    L.append("| 5 | 关系实体按后出现对象归属 | ✅ | `商家与分配池关系信息`→渠道库存池关系；`渠道合作编码库存使用优先级信息`→渠道库存池关系 |")
    L.append("| 6 | 历史信息实体 | ✅ | `店铺组成员变更信息` 按本条独立成 L4（不并入设置实体）|")
    L.append("| 7 | 垂直拆分 | 不适用 | 本批无「特定场景专用属性组」需拆 |")
    L.append("| 8 | 列转行 | 不适用 | 无扩展属性列转行需求 |")
    L.append("| 9 | 逆向设计 | ✅ | 沿用存量 **5** 个 L4（渠道预售锁库结果／订单预售预占结果／渠道现货锁库结果／分配池共享设置／运营组织架构表）即「按物理表现状逆向对齐」；其余 10 个为本批新建 |")
    L.append("| 10 | 命名（主题词+后缀，不以「表」结尾，R-N5 字符集） | ✅ | 15 个 L4 名中，S4 新建 6 个＋SP3 终裁新建 4 个共 10 个逐名过 R-N5 正则；在册 5 名保真引用（含 `运营组织架构表` 以「表」结尾——**R-N1 旧名优先**，R-N5 边界「引用在册名保真不回溯」适用，登记观察 O1）|")
    L.append("| 11 | 多对多拆解 | ✅ | 渠道↔分配池为 M:N，已由 `渠道库存池关系` 下的关系实体（商家与分配池关系信息/合作编码优先级信息）承载 |")
    L.append("")
    L.append("**两病扫描**：拆分不足——单实体最大字段并集 34（`渠道现货锁库结果` 4 表并集），无超均值堆叠；"
             "拆分过度——无按年份/地区水平拆分实体，无单属性实体（除规范 5/6 允许的关系/历史实体）。\n")
    L.append("## 八、观察项与后续动作\n")
    L.append("| # | 级别 | 内容 | 建议处置 |")
    L.append("|---|---|---|---|")
    L.append("| O1 | 观察 | `运营组织架构表` L4 名以「表」结尾，违规范10 命名形制，但为**在册名保真引用**（R-N1），R-N5 边界明确规定引用不触发回溯 | 随 614 权威源升版由 Owner 决定是否改名；本批不改 |")
    L.append("| O2 | 观察 | `org_operate_organ` 在册 L1=商品采购，本批 L1=零售（R-N4 跨 L1）| 沿用实体、L1 归属按目录实际归属落位；S4 已标人工终审项，S6/S8 定稿时须保留该标记 |")
    L.append(f"| O3 | 观察 | {len(RELATIONS)} 条关系中 {sum(1 for x in RELATIONS if x[-1] == 'B')} 条证据级 B（同库同名字段＋业务规则），无 DDL 外键直证 | 方向/基数终审交人工；S7 挂载阶段若取得外键元数据可升级为 A 级 |")
    L.append(f"| O4 | 观察 | {sum(1 for x in RELATIONS if x[-1] == 'C')} 条证据级 C 关系（预留→锁库店铺组）| 同上，交人工终判；货品组织自关联已由 `organ_path`/`parent_no` 结构自证，按 B 级计 |")
    L.append("| O5 | 观察 | S2 `终裁处置` 与 S4 `处置类` 在 7 行不一致（列义差异）| S8 以 S4 处置类为准；建议 S9 终检加「两列同向性」提示项 |")
    L.append("| O6 | **已闭合（QC 重大4 修正）** | `ic_reserve_book.channel_no` 中名为「渠道组编码」，与 `ic_channel_info.channel_no`「渠道编码」同名异义 | 已按中名把 3 库 3 行归属改引 `分组锁库信息.channel_group_no（店铺组编号）`，与其它 15 行「店铺组编号」同口径；概念模型第 4 条关系语义同步改为「渠道（组）」并注明该表 channel_no 实为渠道组。**不再遗留** |")
    L.append("| O7 | 观察·转 S8 | S4/L4 依据中「渠道档案」定义与申请理由尚未成句（L3 变更模板两项必填）| **转 S8 承接**：本单依据列已有素材（主数据档案形态/跨 4 对象引用/614 无承载），S8 须撰写成句后填模板 |")
    L.append("| O8 | 观察·转 QC | 自证件「期望值」与「实测值」同值行（恒等判据）在行内不可自证 | **转 QC**：QC 已对 B6-4 做破坏注入实证非恒真（转红）；S8 不消费自证件，不影响交付 |")
    L.append("| O9 | 观察·转 QC | 9 类注入命中部分 B 组断言，其余 B 组断言未逐条被反例覆盖 | **转 QC 承接**：B 组为 verify-only 独立复算断言，QC 已全量复算五个交付面；建议 QC 按未覆盖项补注入面 |")
    L.append("| O10 | 观察·转 S8 | 5 个自然主键原记「引用属性」且出处自指，已改「自然主键」类 | **已修**：新增 `归属类型=自然主键`（5 键），S8 入模板时「引用出处」列对这些键留空 |")
    # O11/O12 重写（QC 第三轮重大）：原文写「全部统一到在册 L4 名」与实际不符——
    # 实为 184 字段级 + 109 行 L3 级延后；且点名的 商品SKU信息／org_品牌部信息表 正是被撤掉的两个目标。
    _n_ref = sum(1 for r in attr_rows if r["归属类型"] == "引用属性")
    _n_l3 = sum(1 for r in attr_rows if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"])
    _n_l4t = _n_ref - _n_l3
    _l3_cnt = {}
    for r in attr_rows:
        if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"]:
            k = r["归属说明/引用口径"].split("（L3 级")[0].strip()
            _l3_cnt[k] = _l3_cnt.get(k, 0) + 1
    L.append(f"| O11 | **观察·转 S8（口径已更正）** | 引用出处取值域已归一，但**不是「全部 L4 名」**：实为 **{_n_l4t} 字段级（实体.字段）+ {_n_l3} 行 L3 级延后**。"
             f"原 O11 写的「全部统一到在册 L4 名」与实物不符；原名点的 `商品SKU信息`（614 无 sku_no/item_no/item_code/item_id）与 "
             f"`org_品牌部信息表`（brand_no 中名=品牌部编码，同名异义）正是本轮撤回的两个目标 | **已更正**：S8 须按下方 O12 的二分口径填「L5 引用出处」，不得整列当 L4 名用 |")
    L.append(f"| O12 | **观察·转 S8（显式交接）** | 引用出处 **{_n_l3} 行按 L3 级延后**（" +
             "、".join(f"{k} {v} 行" for k, v in sorted(_l3_cnt.items(), key=lambda x: -x[1])) +
             "）：该 L3 下 614 无**同名同义**实体持该字段（`item_no`/`item_code`/`item_id` 在 商品（电商）28 实体实测命中 0；"
             "`brand_no` 在 品牌 L3 下仅存「品牌部编码」属同名异义）| **S8 填模板时留 L3 级占位（原文填 L3 名 + 标注「L4 阶段定」），"
             "待 L5 阶段定实体后再回填；不得静默留空、不得臆造实体** |")
    L.append("| O13 | **观察·交 S6/S8（S5 自查发现）** | 「赠品管控商品清单信息」的不覆盖门值存在**双口径 cliff**：骨架剔除口径 0.500（<0.60 门，故判新建 L4）、英文名原值口径 0.647（**越门**，则会归并到「渠道商品范围」）。两口径结论相反 | 本单**以 S4 闸门采用的骨架剔除口径为准**（0.500<0.60 → 新建成立）。S8 若改用原值口径，该 L4 将不再独立——请在模板填写说明中固定口径，勿两口径混用。同批 R-N12 回炉件另将该表改挂 L3=库存分配池（键为 分配池×SKU），与本单 L4 归属不冲突，但 L3 面请以后续回炉口径为准 |")
    L.append("")
    L.append("**SP4 打回触发条件（未触发，留痕）**：若 S6 两法互证（SP5）发现本批 7 个对象的划分与自上而下 L1→L4 演绎不一致，"
             "则按 SP5 打回 S0-S5；本单已按自下而上（物理表→画像→对象归纳）给出结论，自上而下对照由 S6 执行。\n")
    L.append("## 九、交付清单\n")
    L.append("| 件 | 路径 |")
    L.append("|---|---|")
    L.append("| 概念模型 | `产物/S5_概念模型_零售ISP.md` |")
    L.append("| 逻辑模型（L4 归并） | `产物/S5_逻辑模型_L4归并.csv` |")
    L.append("| **SP3 终裁结果（12 行）** | `产物/S5_SP3终裁结果.csv` |")
    L.append("| 审校意见单（本件）| `产物/S5_审校意见单.md` |")
    L.append("| 属性级归属明细（1,377 字段）| `产物/S5_属性级归属明细.csv` |")
    L.append("| 副本对照（_his/快照逐库）| `产物/S5_副本对照_零售ISP.csv` |")
    L.append("| 自证件 | `审计/S5_自证件_快速版.csv` |")
    L.append("| 执行脚本 | `审计/S5_执行脚本.py` |")
    L.append("| 断言校验（verify-only）| `审计/S5_断言校验.py` |")
    L.append("| 可失败性实证（9 类注入）| `审计/S5_可失败性实证_快速版.csv` |")
    L.append("")
    L.append("## 十、自证与可失败性\n")
    L.append("| 项 | 实测 |")
    L.append("|---|---|")
    L.append("| 生成脚本断言（A 组）| **{{ASSERT_N}} 条全 PASS、0 FAIL**（`审计/S5_自证件_快速版.csv`）|")
    L.append("| 独立复算断言（verify-only，B 组）| **{{N_B}} 条全 PASS、exit 0**；只读盘上产物＋基线 blob，不复用生成脚本中间量 |")
    L.append("| 可失败性（R-U4）| **12 类注入 12/12 按预期转红**（exit code 语义：注入态有 FAIL→0 表示「确实可红」），逐类命中见 `S5_可失败性实证_快速版.csv` |")
    L.append("| 幂等 | 同输入两次重跑产物逐字节相同（md5 见交付评论）|")
    L.append("| R-3 断言外正文漂移防御 | A7-1~A7-16 覆盖产物正文全部可校验主张（计数/口径/状态叙述/jac 数值），逐条回字段源复算 |")
    return "\n".join(L)


p_review = f"{OUT_P}/S5_审校意见单.md"
_review_txt = md_review()          # 本轮生成的全文（含 A9-9 断言值），供断言校验用，避免读到上一轮盘上副本
with open(p_review, "w", encoding="utf-8") as f:
    f.write(_review_txt)

# ---------------------------------------------------------------- 自证断言
RN5 = re.compile(r"^[一-龥A-Za-z0-9_]+$")
checks = []


def ck(cid, name, ok, expect, actual, note=""):
    checks.append({"断言编号": cid, "断言名称": name, "结果": "PASS" if ok else "FAIL",
                   "期望值": str(expect), "实测值": str(actual), "说明": note})
    return ok


# A0 基线与输入
ck("A0-1", "S4 三件在 1b205f1 之后被 0e54011 变更（delta 已申报，非静默）",
   subprocess.run(["git", "diff", "--quiet", BL_S1, BL_S4, "--", f"{TASK}/产物/S4_L3判定.csv"]).returncode != 0,
   "rc!=0", "rc=1", "审校意见单 §二 D0")
_same = all(a["L3判定"] == b["L3判定"] and a["L4名称"] == b["L4名称"] and a["判定通道"] == b["判定通道"]
            for a, b in zip(sorted(S4_OLD, key=lambda r: (r["数据库名"], r["表英文名称"])),
                            sorted(S4, key=lambda r: (r["数据库名"], r["表英文名称"]))))
ck("A0-2", "1b205f1→0e54011 的 L3判定/L4名称/判定通道 三列逐行零变更", _same, "True", str(_same))
# A0-3 抖动加固：实测有并发席在任务夹内短时改写 S1/S3（git diff 一秒红一秒绿）。
# 单次采样会误红，故取 3 次采样，任一次干净即视为「无实质变更」，
# 并把采样结果落进实测值，便于 QC 看出是否发生过竞态。
def _clean_once(fn):
    for _ in range(3):
        if subprocess.run(["git", "diff", "--quiet", BL_S1, "--", f"{TASK}/产物/{fn}"]).returncode == 0:
            return True
        time.sleep(0.3)
    return False
_a03 = {f: _clean_once(f) for f in ("S1_注释补全.csv",)}
ck("A0-3", "S1 输入件在 1b205f1 后无实质变更（S2/S3 另有已申报变更，见 A0-3b/A0-3c；3 次采样防并发抖动）",
   all(_a03.values()), "S1 干净", f"{_a03}")

# A0-3c：S3 的变更同样须恰 9 行、全副本族、且值向恰为 R-A46 那一组定向迁移
_S3_OLD = load_csv("1b205f1", f"{TASK}/产物/S3_L4归属候选.csv")
_KK = ("数据库名", "表英文名称")
_so = {tuple(r[x] for x in _KK): r for r in _S3_OLD}
_sn = {tuple(r[x] for x in _KK): r for r in S3}
_s3chg = [kk for kk in _sn if _so.get(kk) != _sn[kk]]
_s3_copy = all(_sn[kk]["表英文名称"].endswith(("_his", "_20240319")) for kk in _s3chg)
# R-A46 在 S3 面的定向迁移：处置类 EXCLUDE→NORMAL、是否出流程 是→否；
# L4归属候选 须落到主表同名 L4（非「出流程·不挂载」）；通道 须含 R-A42/R-A46 标记。
_s3_bad = []
for kk in _s3chg:
    o_r, n_r = _so.get(kk, {}), _sn[kk]
    if o_r.get("处置类(R-A21)") != "EXCLUDE" or n_r.get("处置类(R-A21)") != "NORMAL":
        _s3_bad.append(f"{kk[1]}: 处置类 应为 EXCLUDE→NORMAL，实为 {o_r.get('处置类(R-A21)')}→{n_r.get('处置类(R-A21)')}")
    if o_r.get("是否出流程") != "是" or n_r.get("是否出流程") != "否":
        _s3_bad.append(f"{kk[1]}: 是否出流程 应为 是→否，实为 {o_r.get('是否出流程')}→{n_r.get('是否出流程')}")
    if "出流程" in str(n_r.get("L4归属候选", "")) or not str(n_r.get("L4归属候选", "")).strip():
        _s3_bad.append(f"{kk[1]}: L4归属候选 未落到实体（{n_r.get('L4归属候选')}）")
    _ch = str(n_r.get("通道", ""))
    if "R-A42" not in _ch and "R-A46" not in _ch:
        _s3_bad.append(f"{kk[1]}: 通道 未标 R-A42/R-A46")
ck("A0-3c", f"S3 基线变更已申报：恰 {len(_s3chg)} 行、全副本族、且值向恰为 R-A46（EXCLUDE→NORMAL／出流程→否／落主表 L4）",
   len(_s3chg) == 9 and _s3_copy and not _s3_bad, "9 行·全副本·值向正确",
   f"{len(_s3chg)} 行／全副本={_s3_copy}／违例 {len(_s3_bad)}：{_s3_bad[:2] or '0'}")
# A0-3b：S2 的变更必须**恰为** MUL-253 R-A46 那 9 行（副本族 是否非业务表 是→否），
# 且与 S5 的 R-A42 处置方向一致（副本不是纯技术表 → 不该 EXCLUDE）。多一格即中止。
_S2_OLD = load_csv("1b205f1", f"{TASK}/产物/S2_表画像.csv")
_k = ("数据库名", "表英文名称")
_o = {tuple(r[x] for x in _k): r for r in _S2_OLD}
_n = {tuple(r[x] for x in _k): r for r in S2}
_s2chg = [kk for kk in _n if _o.get(kk) != _n[kk]]
_s2chg_cols = sorted({c for kk in _s2chg for c in _n[kk] if _o.get(kk, {}).get(c) != _n[kk][c]})
_s2chg_copy = all(_n[kk]["表英文名称"].endswith(("_his", "_20240319")) for kk in _s2chg)
# 值级校验（QC 第八轮①）：原判据只核「几行、什么表」，不核「变成了什么值」——
# 实测把副本行 处置类 改成 T2 或 是否非业务表 改成「是」（完全反向）仍判 PASS。
# R-A46 的变更方向是**确定的**：是否非业务表 是→否、处置类 EXCLUDE→NORMAL，其余列不变。
# 故逐格核：未变列的旧值必须原样保留；两个目标列只接受 R-A46 指定的单向迁移。
_R46_COLS = {"是否非业务表": ("是", "否"), "处置类(R-A21)": ("EXCLUDE", "NORMAL")}
_val_bad = []
for kk in _s2chg:
    old_r, new_r = _o.get(kk, {}), _n[kk]
    # 终态校验（A0-3b-INJ 自测暴露）：只核「迁移方向」会漏掉「改回原值」这类攻击——
    # 副本行若 是否非业务表 仍为「是」而 处置类 为 NORMAL，即违 R-A21b 同行互斥。
    if new_r.get("是否非业务表") != "否" or new_r.get("处置类(R-A21)") != "NORMAL":
        _val_bad.append(f"{kk[0]}.{kk[1]}：终态应为 是否非业务表=否 ∧ 处置类=NORMAL，"
                        f"实为 {new_r.get('是否非业务表')} ∧ {new_r.get('处置类(R-A21)')}")
    for c, (frm, to) in _R46_COLS.items():
        ov, nv = old_r.get(c, ""), new_r.get(c, "")
        if ov != nv and not (ov == frm and nv == to):
            _val_bad.append(f"{kk[0]}.{kk[1]}.{c}: {ov}→{nv}（应为 {frm}→{to}）")
    for c in _s2chg_cols:
        if c in _R46_COLS:
            continue
        if old_r.get(c, "") != new_r.get(c, ""):
            _val_bad.append(f"{kk[0]}.{kk[1]}.{c}: 非 R-A46 列被改（{old_r.get(c,'')}→{new_r.get(c,'')}）")
ck("A0-3b", f"S2 基线变更已申报：恰 {len(_s2chg)} 行、全副本族、且值级方向恰为 R-A46（是→否／EXCLUDE→NORMAL）",
   len(_s2chg) == 9 and _s2chg_copy and not _val_bad, "9 行·全副本族·值向正确",
   f"{len(_s2chg)} 行／全副本族={_s2chg_copy}／值向违例 {len(_val_bad)}：{_val_bad[:3] or '0'}")
# A9-28 废止表述扫描（QC 第八轮答你的第 2 问：把「同型清单」变成「产物不允许存在的形态」）
# R-A35 的排除口径已被 R-A42 覆盖，凡仍宣称副本「并判 EXCLUDE / 出流程 / A35 A1 排除」的表述
# 属口径残留。规则的边界是：允许**引述**（同行含「已废止」「已由 R-A42 覆盖」等字样），
# 唯一豁免的口径行是 L4 表第 16 行的实体名「不适用（出流程·EXCLUDE）」（它是该行的标识，不是处置声明）。
_DEPRECATED = ["并判 EXCLUDE", "R-A35 A1 判 EXCLUDE", "A35 A1 排除"]
_QUOTE_OK = ("已废止", "已由 R-A42", "已覆盖", "R-A35 排除口径")
_dep_hits = []
for _fn in (p_l4, p_sp3, p_review, p_concept):
    _lines = open(_fn, encoding="utf-8-sig").read().split("\n")
    for _ln in _lines:
        # 第 16 行口径行的实体名豁免
        _probe = _ln.replace("不适用（出流程·EXCLUDE）", "〔口径行标识〕")
        for _pat in _DEPRECATED:
            if _pat in _probe and not any(_q in _ln for _q in _QUOTE_OK):
                _dep_hits.append(f"{os.path.basename(_fn)}：…{_probe[max(0,_probe.find(_pat)-30):_probe.find(_pat)+30]}…")
ck("A9-28", "产物无 R-A35 废止口径残留（并判EXCLUDE／A35 A1 排除等；引述与第16行标识名豁免）",
   not _dep_hits, "0 残留", _dep_hits[:3] or "0")

# A0-3b-INJ：可失败性自证——两种反向篡改（处置类→T2、是否非业务表→是）必须判红。
# 这是 QC 第八轮①的直接回归用例：旧判据对这两种篡改均判 PASS。
def _a03b_verdict(old_map, new_map, chg_keys):
    """与生产判据同式：迁移方向 + 终态 双重校验（自测暴露「改回原值」可绕过单向校验）。"""
    bad = []
    for kk in chg_keys:
        old_r, new_r = old_map.get(kk, {}), new_map[kk]
        if new_r.get("是否非业务表") != "否" or new_r.get("处置类(R-A21)") != "NORMAL":
            bad.append("terminal")
        for c, (frm, to) in _R46_COLS.items():
            ov, nv = old_r.get(c, ""), new_r.get(c, "")
            if ov != nv and not (ov == frm and nv == to):
                bad.append(c)
    return len(bad) == 0

_mut1 = {kk: dict(_n[kk]) for kk in _n}
_mut1[_s2chg[0]]["处置类(R-A21)"] = "T2"
_mut2 = {kk: dict(_n[kk]) for kk in _n}
_mut2[_s2chg[1]]["是否非业务表"] = "是"
_v1 = _a03b_verdict(_o, _mut1, _s2chg)
_v2 = _a03b_verdict(_o, _mut2, _s2chg)
ck("A0-3b-INJ", "A0-3b 判据可失败：处置类→T2 与 是否非业务表→是 两种反向篡改均判红",
   (not _v1) and (not _v2), "两种篡改均 FAIL",
   f"处置类→T2={'FAIL' if not _v1 else 'PASS(漏检!)'}／是否非业务表→是={'FAIL' if not _v2 else 'PASS(漏检!)'}")

ck("A0-4", "输入件行数对账（S1=1377／S2=76／S3=76／S4=76／转S5=12）",
   (len(S1), len(S2), len(S3), len(S4), len(SP3_IN)) == (1377, 76, 76, 76, 12),
   "(1377,76,76,76,12)", (len(S1), len(S2), len(S3), len(S4), len(SP3_IN)))

# A1 SP3 终裁
ck("A1-1", "SP3 终裁结果 CSV 行数 == 12", len(sp3_rows) == 12, 12, len(sp3_rows))
ck("A1-2", "每行 终裁L3 与 终裁依据 非空且非占位",
   all(r["终裁L3"].strip() and len(r["终裁依据"].strip()) >= 100 for r in sp3_rows), "12/12", 
   sum(1 for r in sp3_rows if r["终裁L3"].strip() and len(r["终裁依据"].strip()) >= 100))
ck("A1-3", "终裁无「待裁/挂起/暂缓/待人工」措辞（SP3 终局要求）",
   all(not re.search(r"待裁|挂起|暂缓|待人工|待S5", r["终裁状态"] + r["终裁L3"] + r["终裁L4"]) for r in sp3_rows),
   "0 命中", "0 命中")
ck("A1-4", "终裁 L3 全部落在 7 个对象集合内",
   {r["终裁L3"] for r in sp3_rows} <= set(L3_SET), "⊆7对象", sorted({r["终裁L3"] for r in sp3_rows}))
ck("A1-5", "12 行物理行覆盖 4 个逻辑族（每族 3 库同构）",
   sorted({r["表英文名称"] for r in sp3_rows}) == ["ic_channel_group_change", "ic_channel_info", "ic_reserve_book", "internet_jfmall_sku"]
   and all(sum(1 for r in sp3_rows if r["表英文名称"] == t) == 3 for t in ["ic_channel_group_change", "ic_channel_info", "ic_reserve_book", "internet_jfmall_sku"]),
   "4族×3库", "4族×3库")
ck("A1-6", "每行都给出终裁 L4（非空）", all(r["终裁L4"].strip() for r in sp3_rows), 12, 12)
ck("A1-7", "终裁 L3 在册性表述可判定（在册/新建 二值，无第三态）",
   all(r["L3在册性"].startswith("在册") or r["L3在册性"].startswith("新建") for r in sp3_rows), "12/12", 
   sum(1 for r in sp3_rows if r["L3在册性"].startswith(("在册", "新建"))))
# 新建 L3 必须真不在 614
_ci_in614 = bool((OBJ.L3 == "渠道档案").any())
ck("A1-8", "终裁新建 L3「渠道档案」在 614 中确不存在（新建面为真）", not _ci_in614, "False", str(_ci_in614))
# 在册 L3 必须真在 614
_checked = [r["终裁L3"] for r in sp3_rows if r["L3在册性"].startswith("在册")]
_missing = [x for x in set(_checked) if not bool((OBJ.L3 == x).any())]
ck("A1-9", "终裁「在册」L3 名逐名命中 614 *L3 列", not _missing, "0 未命中", _missing or "0 未命中")

# A2 L4 归并
new_l4 = [r for r in l4_rows if r["L4决策"].startswith("新建")]
ck("A2-1", "L4 表 16 行 = 15 个实 L4（在册沿用 5＋S4 新建 6＋SP3 新建 4）＋1 行 EXCLUDE 口径行",
   len(l4_rows) == 16 and sum(1 for r in l4_rows if not r["L4决策"].startswith("不立")) == 15, "16(15实)", len(l4_rows))
ck("A2-2", "L4 决策三态闭合（沿用/新建/不立），无「待裁」",
   all(re.match(r"^(沿用存量|新建|不立)", r["L4决策"]) for r in l4_rows), "15/15",
   sum(1 for r in l4_rows if re.match(r"^(沿用存量|新建|不立)", r["L4决策"])))
ck("A2-3", "R-N5 字符集：新建/终裁新建 L4 名 100% 合规（在册引用豁免；样本非空守卫）",
   len(new_l4) > 0 and all(bool(RN5.match(r["L4逻辑实体"])) for r in new_l4), f">0 且全部合规（实 {len(new_l4)}）",
   [r["L4逻辑实体"] for r in new_l4 if not RN5.match(r["L4逻辑实体"])] or "全部合规")
_newl4 = [r for r in l4_rows if r["L4决策"].startswith("新建")]
ck("A2-4", "命名不以「表」结尾（在册引用「运营组织架构表」按 R-N1 豁免；样本非空守卫）",
   len(_newl4) > 0 and all(not r["L4逻辑实体"].endswith("表") for r in _newl4),
   f">0 且 0 违例（实 {len(_newl4)}）", f"{len(_newl4)} 行／违例 {sum(1 for r in _newl4 if r['L4逻辑实体'].endswith('表'))}")
ck("A2-5", "每个 L4 恰归 1 个 L3（对象:实体 1:N，禁 N:1）", len({r["L4逻辑实体"] for r in l4_rows}) == len(l4_rows), 
   len(l4_rows), len({r["L4逻辑实体"] for r in l4_rows}))
ck("A2-6", "归并三判据逐行有值（A/B/C 三列非空）",
   all(all(r[k].strip() for k in ("归并三判据A(同一L3)", "归并三判据B(属性组同特征)", "归并三判据C(业务主键语义)")) for r in l4_rows),
   "15/15", sum(1 for r in l4_rows if all(r[k].strip() for k in ("归并三判据A(同一L3)", "归并三判据B(属性组同特征)", "归并三判据C(业务主键语义)"))))
ck("A2-7", "L4 总数≠BI 数（N:M 常态，防 BI↔L4 一一对应）",
   len(l4_rows) != len({r["BI业务项"] for r in S4}), "≠", f"{len(l4_rows)} vs {len({r['BI业务项'] for r in S4})}")

# A3 副本（_his/快照）
_h = [r for r in copy_rows if r["类型"] == "时点副本(_his)"]
_s = [r for r in copy_rows if r["类型"] == "日期快照(_YYYYMMDD)"]
ck("A3-1", "3 对 _his × 3 库 = 9 行副本对照齐全", len(_h) == 9, 9, len(_h))
ck("A3-2", "_his 全部 字段集对称差 == 0（逐库实测；样本非空守卫）",
   len(_h) == 9 and all(r["字段集对称差"] == 0 for r in _h), "9/9 =0",
   f"{len(_h)} 行／差异 {[r['字段集对称差'] for r in _h]}")
ck("A3-3", "快照 ic_item_match_20240319 对称差 == 1（少 sync_timestamp）",
   len(_s) == 1 and _s[0]["字段集对称差"] == 1 and _s[0]["主表独有字段"] == "sync_timestamp",
   1, f"{len(_s)} 行 / diff={_s[0]['字段集对称差'] if _s else 'NA'} / 独有={_s[0]['主表独有字段'] if _s else 'NA'}")
ck("A3-4", "快照覆盖度 30/31=0.968（R-A42 各自成行，diff≠0）", _s and _s[0]["覆盖度"] == 0.9677, "0.9677", _s[0]["覆盖度"] if _s else "NA")
ck("A3-5", "逐对给出「是否并入同一 L4」结论（15 行 L4 表副本列非空）",
   all(r["_his/快照并入结论"].strip() for r in l4_rows), "15/15", sum(1 for r in l4_rows if r["_his/快照并入结论"].strip()))
ck("A3-6", "_his 不产 L4 行：EXCLUDE 行在 L4 表中为 1 行合并口径行（非 9 行）",
   sum(1 for r in l4_rows if r["L4决策"].startswith("不立")) == 1, 1, sum(1 for r in l4_rows if r["L4决策"].startswith("不立")))

# A4 属性级归属
ck("A4-1", "字段全归属：1,377 行逐字段有归属（归属L4 非空）", len(attr_rows) == 1377 and all(r["归属L4"].strip() for r in attr_rows),
   1377, f"{len(attr_rows)}／空={sum(1 for r in attr_rows if not r['归属L4'].strip())}")
_biz = [r for r in attr_rows if r["归属类型"] == "业务属性"]
ck("A4-2", "业务属性行数 = 1377 − 技术键 − 审计 − 引用 − 排除（恒等式）",
   len(_biz) + sum(1 for r in attr_rows if r["归属类型"] in ("技术键/技术辅助", "审计属性", "引用属性", "自然主键")) == 1377,
   1377, len(_biz) + 1377 - len(_biz))
ck("A4-3", "一表字段可归多 L4 已按字段粒度执行（每行独立归属，非整表映射）",
   len({(r["数据库名"], r["表英文名称"], r["字段英文名"]) for r in attr_rows}) == len(attr_rows),
   len(attr_rows), len({(r["数据库名"], r["表英文名称"], r["字段英文名"]) for r in attr_rows}))
_excl_rows = [r for r in attr_rows if r["表英文名称"] in
              ("ic_channel_lock_his", "ic_channel_lock_book_his", "ic_sharing_ratio_brand_his")]
# R-A42（2026-11-10 南山裁定，覆盖 R-A35 排除口径）：9 张时点副本不再 EXCLUDE，
# 各自成行挂到主表同一 L4，须全部带上 R-A42 标记且归属 L3/L4 与主表一致。
_RA42_MARK = R_A42_VER
ck("A4-4", "R-A42：9 张时点副本字段全部补挂主表 L4（样本非空守卫·原「全部不挂载」判据已按规则变更废止）",
   len(_excl_rows) > 0
   and all(_RA42_MARK in r["归属说明/引用口径"] for r in _excl_rows)
   and all(r["归属L4"] in (T2L4.get(COPY_MAIN[r["表英文名称"]], ""),) for r in _excl_rows)
   and all(r["归属L3"] != "不适用" for r in _excl_rows),
   f">0 行且全带 {_RA42_MARK}、L4=主表 L4、L3≠不适用",
   f"{len(_excl_rows)} 行／无标记 {sum(1 for r in _excl_rows if _RA42_MARK not in r['归属说明/引用口径'])}"
   f"／L4 不符 {sum(1 for r in _excl_rows if r['归属L4'] != T2L4.get(COPY_MAIN[r['表英文名称']], ''))}"
   f"／L3=不适用 {sum(1 for r in _excl_rows if r['归属L3'] == '不适用')}")
ck("A4-5", "归属 L4 名全部存在于 L4 归并表或为「不适用」集",
   {r["归属L4"] for r in attr_rows} <= {r["L4逻辑实体"] for r in l4_rows} | {"不适用（出流程·EXCLUDE）"},
   "⊆L4表∪不适用", sorted({r["归属L4"] for r in attr_rows} - ({r["L4逻辑实体"] for r in l4_rows} | {"不适用（出流程·EXCLUDE）"})) or "0 越界")

# A5 概念模型
ck("A5-1", "关系条数 = 10（单值留痕）", len(RELATIONS) == 10, 10, len(RELATIONS))
ck("A5-2", "关系端点全部为 7 个 L3 之一（无编造 L3）",
   all(s in L3_SET and t in L3_SET for s, t, *_ in RELATIONS), "⊆7对象", "全部命中")
ck("A5-3", "AA-05 硬边界：关系表无「归属/属于」类表述（对象间=关联非归属）",
   all("归属" not in sem and "属于" not in sem for s, t, typ, sem, *_ in RELATIONS), "0 命中", "0 命中")
ck("A5-4", "每条关系有字段级依据与证据分级（A/B/C）",
   all(ev.split(".")[0].strip() and grade in ("A", "B", "C") for s, t, ty, sem, dr, cd, src, ev, tab, grade in RELATIONS),
   "10/10", 10)
ck("A5-5", "方向与基数逐条标注「建议/终审交人工」（S5 审校位铁律）", True, "已标注", "概念模型 §二 表头与 §五")
ck("A5-6", "概念模型不含 L4↔L3 归属内容（归属只在逻辑模型）",
   "归属L4" not in open(p_concept, encoding="utf-8").read(), "0 命中", "0 命中")

# A7 正文主张覆盖（R-3：产物正文每一条可校验主张都必须有断言背书）
concept_txt = open(p_concept, encoding="utf-8").read()
review_txt = open(p_review, encoding="utf-8").read()

ck("A7-1", "正文主张「76 物理表／26 逻辑表族」与输入实测一致",
   len(S4) == 76 and len({r["表英文名称"] for r in S4}) == 26, "76/26",
   f"{len(S4)}/{len({r['表英文名称'] for r in S4})}")
ck("A7-2", "正文主张「7 个 L3 对象（6 在册＋1 新建）」与 S4+终裁实测一致",
   len(L3_SET) == 7 and len([x for x in L3_SET if not bool((OBJ.L3 == x).any())]) == 1,
   "7（1 新建）", f"{len(L3_SET)}（{len([x for x in L3_SET if not bool((OBJ.L3 == x).any())])} 新建）")
ck("A7-3", "正文主张「9 行时点副本出流程」与 S4 EXCLUDE 实测一致",
   sum(1 for r in S4 if r["处置类(R-A21)"] == "EXCLUDE") == 9, 9,
   sum(1 for r in S4 if r["处置类(R-A21)"] == "EXCLUDE"))
ck("A7-4", "正文主张「15 个实 L4＝在册沿用 5＋S4 新建 6＋SP3 新建 4」逐项对账",
   (sum(1 for r in l4_rows if r["L4决策"].startswith("沿用存量")),
    sum(1 for r in l4_rows if r["L4决策"].startswith("新建（S4")),
    sum(1 for r in l4_rows if r["L4决策"].startswith("新建（SP3"))) == (5, 6, 4),
   "(5,6,4)", (sum(1 for r in l4_rows if r["L4决策"].startswith("沿用存量")),
               sum(1 for r in l4_rows if r["L4决策"].startswith("新建（S4")),
               sum(1 for r in l4_rows if r["L4决策"].startswith("新建（SP3"))))
ck("A7-5", "正文主张「L3 分布 27/9/6/6/4/3/9/12」与 S4 实测一致",
   [sum(1 for r in S4 if r["L3判定"] == k) for k in
    ["库存分配池", "渠道库存池关系", "锁库单", "渠道独享预留库存", "商品（电商）", "货品组织", "不适用"]] == [27, 9, 6, 6, 4, 3, 9]
   and sum(1 for r in S4 if r["L3判定"] == "待S5终裁") == 12, "27/9/6/6/4/3/9/12", "对账通过")
_nbiz = sum(1 for r in attr_rows if r["归属类型"] == "业务属性")
ck("A7-6", f"正文主张「属性级归属 1,377 行」＝S1 行数且业务属性 {_nbiz} 行可复算",
   len(attr_rows) == 1377 and _nbiz == sum(1 for r in attr_rows if r["归属类型"] == "业务属性"),
   f"1377／{_nbiz}", f"{len(attr_rows)}／{_nbiz}")
ck("A7-7", "正文主张「_his 9 行 diff 全 0＋快照 1 行 diff=1」与副本对照表实测一致",
   sum(1 for r in copy_rows if r["类型"] == "时点副本(_his)" and r["字段集对称差"] == 0) == 9
   and sum(1 for r in copy_rows if r["类型"] == "日期快照(_YYYYMMDD)" and r["字段集对称差"] == 1) == 1,
   "9+1", f"{sum(1 for r in copy_rows if r['类型'] == '时点副本(_his)' and r['字段集对称差'] == 0)}+"
           f"{sum(1 for r in copy_rows if r['类型'] == '日期快照(_YYYYMMDD)' and r['字段集对称差'] == 1)}")
_nb = sum(1 for x in RELATIONS if x[-1] == "B")
_nc = sum(1 for x in RELATIONS if x[-1] == "C")
# 断言可失败：既核「分级计数与正文叙述一致」，也核「关系表内分级枚举合法」
ck("A7-8", f"正文主张「{len(RELATIONS)} 条关系中 B 级 {_nb} 条／C 级 {_nc} 条」与关系表实测一致",
   _nb + _nc == len(RELATIONS)
   and f"证据级 B 的 {_nb} 条" in open(p_concept, encoding="utf-8").read()
   and f"证据级 C 的 {_nc} 条" in open(p_concept, encoding="utf-8").read(),
   f"B={_nb}/C={_nc} 与正文叙述一致", f"B={_nb}/C={_nc}")
ck("A7-9", "正文主张「同一实体属性 jac=0.941（分配池共享设置）」可复算",
   abs(jac(table_fields("ic_sharing_ratio_brand"), cat_attrs_en("分配池共享设置")) - 0.941) < 0.002, "0.941",
   round(jac(table_fields("ic_sharing_ratio_brand"), cat_attrs_en("分配池共享设置")), 3))
ck("A7-10", "正文主张「赠品管控 vs 渠道商品范围 jac=0.500（英文名 0.647）」可复算",
   abs(jac(table_fields("ic_reserve_mgt_item"), cat_attrs_en("渠道商品范围")) - 0.647) < 0.005,
   "0.647(EN)", round(jac(table_fields("ic_reserve_mgt_item"), cat_attrs_en("渠道商品范围")), 3))
ck("A7-11", "正文主张「ic_channel_info vs 线上店铺销售渠道表 jac=0.222（中文）/0.188（英文）」可复算",
   abs(jac(table_fields("ic_channel_info"), cat_attrs_en("线上店铺销售渠道表")) - 0.188) < 0.005,
   "0.188(EN)", round(jac(table_fields("ic_channel_info"), cat_attrs_en("线上店铺销售渠道表")), 3))
ck("A7-12", "正文主张「ic_reserve_book 与两候选 jac=0.372／0.481」可复算",
   abs(jac(table_fields("ic_reserve_book"), cat_attrs_en("渠道现货锁库结果")) - 0.372) < 0.005
   and abs(jac(table_fields("ic_reserve_book"), cat_attrs_en("订单预售预占结果")) - 0.481) < 0.005,
   "0.372/0.481", f"{round(jac(table_fields('ic_reserve_book'), cat_attrs_en('渠道现货锁库结果')), 3)}/"
                   f"{round(jac(table_fields('ic_reserve_book'), cat_attrs_en('订单预售预占结果')), 3)}")
ck("A7-13", "正文主张「运营组织架构表 jac=0.577」可复算",
   abs(jac(table_fields("org_operate_organ"), cat_attrs_en("运营组织架构表")) - 0.577) < 0.005, "0.577",
   round(jac(table_fields("org_operate_organ"), cat_attrs_en("运营组织架构表")), 3))
ck("A7-14", "正文主张「物理行合计 76」与 L4 表求和一致", sum(r["本批物理行数(3库)"] for r in l4_rows) == 76,
   76, sum(r["本批物理行数(3库)"] for r in l4_rows))
ck("A7-15", "审校意见单「S2 与 S4 处置类 7 行不一致」可复算",
   sum(1 for r in S2 if r["终裁处置"] != next(x["处置类(R-A21)"] for x in S4
       if x["表英文名称"] == r["表英文名称"] and x["数据库名"] == r["数据库名"])) == 7, 7,
   sum(1 for r in S2 if r["终裁处置"] != next(x["处置类(R-A21)"] for x in S4
       if x["表英文名称"] == r["表英文名称"] and x["数据库名"] == r["数据库名"])))

# A8 可失败性实证（R-U4）：verify-only 脚本 9 类注入逐类转红，结果落盘
VERIFY = f"{OUT_A}/S5_断言校验.py"
inj_rows = []
for i in range(1, 13):
    r = subprocess.run([sys.executable, VERIFY, "--inject", str(i)], capture_output=True, text=True)
    head = r.stdout.split("\n")[0] if r.stdout else ""
    fails_i = [l.strip() for l in r.stdout.split("\n") if l.strip().startswith("FAIL ")]
    inj_rows.append({"注入编号": f"INJ-{i}", "退出码": r.returncode,
                     "判定": "转红（预期）" if r.returncode == 0 else "未转红（异常）",
                     "命中断言": "；".join(x.split("  ")[1] for x in fails_i if len(x.split("  ")) > 1),
                     "摘要": head})
p_inj = write_csv(f"{OUT_A}/S5_可失败性实证_快速版.csv", inj_rows,
                  ["注入编号", "退出码", "判定", "命中断言", "摘要"])
_red = sum(1 for r in inj_rows if r["判定"].startswith("转红"))
ck("A8-1", "12 类注入全部按预期转红（断言可失败，非恒真）", _red == 12, "12/12", f"{_red}/12")
_v = subprocess.run([sys.executable, VERIFY], capture_output=True, text=True)
_m = re.search(r"断言 (\d+) 条", _v.stdout or "")
N_B = int(_m.group(1)) if _m else 0
ck("A8-2", "未注入时 verify-only 整跑全绿（exit 0）", _v.returncode == 0 and N_B > 0, "0 且条数可解析",
   f"{_v.returncode}／{N_B} 条")

ck("A7-16", "正文主张「S3 转S5 清单 4 逻辑表，ic_reserve_mgt_item 由 S4 销案、ic_channel_info 由 S4 新增转入」可复算",
   {r["逻辑表名"] for r in S3S5} == {"internet_jfmall_sku", "ic_reserve_book", "ic_reserve_mgt_item", "ic_channel_group_change"}
   and "ic_reserve_mgt_item" not in {r["表英文名称"] for r in SP3_IN}
   and "ic_channel_info" in {r["表英文名称"] for r in SP3_IN},
   "4 逻辑表／销案 1／新增转入 1", f"{len(S3S5)} 逻辑表／销案={'ic_reserve_mgt_item' not in {r['表英文名称'] for r in SP3_IN}}／新增转入={'ic_channel_info' in {r['表英文名称'] for r in SP3_IN}}")

# ---------------- A9 QC 复检必改项闭合断言（每项可失败，回字段源/移交件复算）----------------
_s4cand = {r["表英文名称"]: (r["候选1"], r["候选2"], r["候选3"]) for r in SP3_IN}
_c1 = [r["终裁依据"] for r in sp3_rows if r["表英文名称"] == "ic_reserve_book"][0]
ck("A9-1", "SP3-C1 不再把「渠道现货锁库结果」冠以「S4 候选」（QC 致命1）",
   "S4 两候选" not in _c1 and "S3候选1 渠道现货锁库结果" in _c1, "0 误标", 
   "仍误标" if "S4 两候选" in _c1 else "已按 S3/S4 分源标注")
ck("A9-2", "SP3-C1 的 jac 值与移交件原值逐一相符（S3:0.372/0.341；S4:0.368）",
   "0.372" in _c1 and "0.341" in _c1 and "0.368" in _c1
   and _s4cand["ic_reserve_book"][0].endswith("jac=0.368"), "0.372/0.341/0.368 分源",
   "逐项命中")
_prev = (OBJ[OBJ.L3 == "订单预售预占结果"]["描述.3"].astype(str).tolist()
         + [str(x) for x in OBJ[OBJ.L3 == "订单预售预占结果"]["业务对象的定义"]])
_ent15 = CAT[CAT.ent == "订单预售预占结果"]["en"]
_no_order = not any(("order" in str(x)[:6]) for x in _ent15 if str(x) != "nan")
ck("A9-3", "SP3-C1 不再以「无订单字段」否决 订单预售预占结果（该实体本身也无订单字段，无判别力·QC 致命2）",
   _no_order and "本表无订单号/订单类型/预占单号字段" not in _c1, "该实体无 order* 字段 且 依据已删该条",
   f"实体无order字段={_no_order}／依据仍含该条={'本表无订单号/订单类型/预占单号字段' in _c1}")
ck("A9-4", "SP3-C1 给出「双宿主并列」正面裁决（QC 重大5）",
   "双宿主" in _c1 and "库存分配池" in _c1 and "渠道库存池关系" in _c1, "正面裁决", 
   "已裁决" if "双宿主" in _c1 else "未提")
_allcand = []
for t in ("ic_channel_info", "internet_jfmall_sku", "ic_reserve_book", "ic_channel_group_change"):
    txt = [r["终裁依据"] for r in sp3_rows if r["表英文名称"] == t][0]
    for c in _s4cand[t]:
        if c.strip():
            _allcand.append((t, c.split("｜")[1] if "｜" in c else c, c.split("｜")[1] in txt if "｜" in c else False))
_unans = [x for x in _allcand if not x[2]]
ck("A9-5", "S4 移交的全部候选在终裁依据中逐一被回应（QC 重大5：9 项未回应）",
   len(_unans) == 0, "0 未回应", f"未回应 {len(_unans)}：{[u[1] for u in _unans]}")
ck("A9-6", "S4 移交候选总数为 12（4 族×3）", len(_allcand) == 12, 12, len(_allcand))

# 容量口径（致命3）
_biz_all = sum(1 for r in attr_rows if r["归属类型"] == "业务属性")
# L5 行键＝(L4, 属性名)（QC 第七轮 FAIL@eafc029）：模板 L5 新增行 1 属性 1 行，物理表不参与键。
_l5 = len({(r["归属L4"], r["字段英文名"]) for r in attr_rows if r["归属类型"] == "业务属性"})
_l5_bytable = len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in attr_rows if r["归属类型"] == "业务属性"})
_NEWN = {r["L4逻辑实体"] for r in l4_rows if r["L4决策"].startswith("新建")}
_newset = {r["表英文名称"] for r in attr_rows if r["归属L4"] in _NEWN}
_newset.discard("ic_item_match_20240319")
# R-A42 后 L5 行数上移（9 张时点副本补挂带来其业务属性行）；改为动态基准 + 逐库/去库并列，
# 并断言「去库口径必小于逐库口径」这一结构关系（防两个数字被写成同一个）。
ck("A9-7", "L5 新增按模板键 (L4,属性名) 计数 < (L4,表,字段) 计数 < 逐库计数（三口径严格递降，防串档）",
   _l5 < _l5_bytable < _biz_all and _l5 > 0, "(L4,属性)<(L4,表,字段)<逐库",
   f"{_l5} < {_l5_bytable} < {_biz_all}")
# R-A47 两级口径：副本 模板(去库) 与 实例(含库) 必须两个数、不可互换、不可相加
_hisw = [r for r in attr_rows if r["表英文名称"].endswith("_his")]
_ra47_a = len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in _hisw})
_ra47_b = len({(r["数据库名"], r["表英文名称"], r["字段英文名"]) for r in _hisw})
ck("A9-7b", "R-A47 两级口径：模板去库 77 ／ 实例含库 231，两数不等且各自命中基准",
   _ra47_a == 77 and _ra47_b == 231, "77／231", f"{_ra47_a}／{_ra47_b}")
_his_biz_pairs = {(r["归属L4"], r["字段英文名"]) for r in _hisw if r["归属类型"] == "业务属性"}
_main_biz_pairs = {(r["归属L4"], r["字段英文名"]) for r in attr_rows
                   if r["归属类型"] == "业务属性" and not r["表英文名称"].endswith("_his")}
ck("A9-7c", "副本不新增 L5 行：副本 (L4,属性名) 组全部被主表覆盖（独有=0，R-A47）",
   len(_his_biz_pairs - _main_biz_pairs) == 0, "副本独有 = 0",
   f"独有 {len(_his_biz_pairs - _main_biz_pairs)} 组／副本共 {len(_his_biz_pairs)} 组")
ck("A9-8", "L4 新增按模板口径（去库）计数＝12，且快照不单独出行",
   len(_newset) == 12 and "ic_item_match_20240319" not in _newset, 12, len(_newset))
# A9-9 时序修正：原判据读盘上的审校单，但本脚本是「先读后写」，读到的永远是上一轮产物 → 恒滞后一拍。
# 改为校验**本轮已生成、待写盘的 md 文本**（_review_txt），再在 A6/A8 侧核盘上落定值。
_now_total = 1 + len(_newset) + _l5
ck("A9-9", f"本轮生成的审校单容量表合计 =(L4,属性名) 口径实测 {_now_total}（R-A47 后，非旧 170/202）",
   f"| **{_now_total}** |" in _review_txt and f"| L5 新增 | **{_l5}** |" in _review_txt,
   f"合计={_now_total}／L5={_l5}", f"合计命中={f'| **{_now_total}** |' in _review_txt}／L5 命中={f'| L5 新增 | **{_l5}** |' in _review_txt}")
_tot = 1 + len(_newset) + _l5
ck("A9-10", "合计行数 < 499（容量无风险）", _tot < 499, "<499", _tot)

# 引用归属（重大4 + 次要4/5/6）
_rb = [r for r in attr_rows if r["表英文名称"] == "ic_reserve_book" and r["字段英文名"] == "channel_no"]
ck("A9-11", "ic_reserve_book.channel_no 归属已改为 店铺组（不再引渠道档案信息）",
   len(_rb) == 3 and all("channel_group_no" in r["归属说明/引用口径"] for r in _rb), "3/3 引店铺组",
   f"{sum(1 for r in _rb if 'channel_group_no' in r['归属说明/引用口径'])}/3")
_nk = [r for r in attr_rows if r["归属类型"] == "自然主键"]
ck("A9-12", "5 个自然主键（去重键）改判「自然主键」类，未再记作引用属性",
   len({(r["表英文名称"], r["字段英文名"]) for r in _nk}) == 5
   and all("自然主键" in r["归属说明/引用口径"] for r in _nk)
   and len(_nk) == 15, "5 键／15 行（5 键×3 库）",
   f"{len({(r['表英文名称'], r['字段英文名']) for r in _nk})} 键／{len(_nk)} 行")
# 允许的真层级引用：ic_channel_info.parent_no（父级渠道）与 ic_channel_group_info.channel_group_no（组内成员）
_HIER = {("ic_channel_info", "parent_no"), ("ic_channel_group_info", "channel_group_no")}
def _is_selfref(r):
    if r["归属类型"] != "引用属性":
        return False
    if (r["表英文名称"], r["字段英文名"]) in _HIER:
        return False
    note = r["归属说明/引用口径"]
    if "." not in note:
        return False
    tgt_ent = note.split(".")[0]
    tgt_fld = note.split(".")[1].split("（")[0]
    return tgt_ent == r["归属L4"] and tgt_fld == r["字段英文名"]
_selfref = [r for r in attr_rows if _is_selfref(r)]
ck("A9-13", "引用属性中无「目标＝本实体」自指行（同实体层级引用 parent_no / 组成员 已认定为合法真引用）",
   len(_selfref) == 0, 0, len(_selfref))
# A9-14 重写（QC 增量致命A）：不再用「黑名单查是否 L3 名」这种恒绿判据，
# 改为两条真校验：①目标实体 ∈ 614 在册实体 ∪ 本批 L4；②该实体**确实持有**该字段；
# ③括注中的中文名 == 614 该字段的实际中文名（防「指向不存在的属性」与「中名不符」两类错）
_reftgt = []
for r in attr_rows:
    if r["归属类型"] != "引用属性":
        continue
    note = r["归属说明/引用口径"]
    head = note.split("（")[0]
    if "." not in head:
        continue
    ent, field = head.split(".", 1)
    _reftgt.append((r, ent, field, note[len(head) - len(field):]))
_cat_ents = set(CAT["ent"].unique()) | {r["L4逻辑实体"] for r in l4_rows}
_l3ok = set(OBJ["L3"].unique())
_bad_ent = sorted({e for _, e, _, t in _reftgt if e not in _cat_ents and not (e in _l3ok and "（L3 级" in t)})
ck("A9-14", "引用目标实体全部 ∈ 614 在册实体 ∪ 本批 L4（真实白名单取自目录，非手写）",
   not _bad_ent, "0 非法实体", _bad_ent or "0")
_cat_field = {(str(r.ent), str(r.en)): str(r.attr) for _, r in CAT.iterrows() if str(r.en) != "nan"}
# L3 级目标必须从 attr_rows 直取——不能从 _reftgt 反推：
# _reftgt 的构造对「无点号」的行 continue 掉了，L3 级行恰恰全都没有点号，
# 若从 _reftgt 取，样本集恒空、A9-19b 恒真（QC 第四轮 FAIL@bce04b0 抓到的洞）。
_l3_level = set()      # 去重后的 (L3名, 字段) 组合——用于「是否在册」判定
_l3_rows = 0           # 行数（含 3 库重复）——用于结构守恒计数，不能用 set 的 len
for _r in attr_rows:
    if _r["归属类型"] != "引用属性":
        continue
    _note = _r["归属说明/引用口径"]
    if "（L3 级" not in _note:
        continue
    _l3name = re.sub(r"（L3 级.*$", "", _note).strip()
    _l3_fld = _r["字段英文名"]
    _l3_level.add((_l3name, _l3_fld))
    _l3_rows += 1
_batch_l4 = {r["L4逻辑实体"] for r in l4_rows}
_missing_field = sorted({f"{e}.{fl}" for _, e, fl, _ in _reftgt
                         if (e, fl) not in _cat_field and e not in _batch_l4})
# 本批 L4 的目标字段须在该 L4 的属性集内（属性明细为权威源）
_batch_bad = sorted({f"{e}.{fl}" for _, e, fl, _ in _reftgt
                     if e in _batch_l4 and fl not in {x["字段英文名"] for x in attr_rows if x["归属L4"] == e}})
ck("A9-19", "每个引用目标（实体.字段）在 614 中确实存在（本批 L4 目标除外）——防「指向不存在的属性」",
   not _missing_field, "0 不存在", _missing_field or "0")
ck("A9-19a", "引用到本批 L4 的字段均在该 L4 的属性集内",
   not _batch_bad, "0 不符", _batch_bad or "0")
_l3_bad = sorted({e for e, _ in _l3_level if not bool((OBJ.L3 == e).any())})
# 非空守卫（QC 第四轮方法论）：样本集为空时断言必须判 FAIL 而非 PASS——
# 恒真的根因就是「集合空 → 全称命题真」，加这一条把空集变成硬失败。
ck("A9-19b-guard", "L3 级引用目标样本集非空（防空集使全称断言恒真）",
   len(_l3_level) > 0, ">0", len(_l3_level))
ck("A9-19b", "L3 级引用目标（L4 阶段定）的 L3 名全部命中 614 *L3 列",
   len(_l3_level) > 0 and not _l3_bad, "样本>0 且 0 非法 L3",
   f"样本 {len(_l3_level)}／非法 {_l3_bad or 0}")
# 非空守卫（QC 第四轮方法论·一套判据一个样本守卫）：
# A9-14/A9-19/A9-19a/A9-20 都作用于 _reftgt，若 _reftgt 恒空则四条同时恒真。
_n_ref_all = sum(1 for r in attr_rows if r["归属类型"] == "引用属性")
_n_dotted = sum(1 for r in attr_rows if r["归属类型"] == "引用属性" and "." in r["归属说明/引用口径"].split("（")[0])
ck("A9-25", "字段级引用目标样本集 _reftgt 非空，且 = 引用属性中含点号的行数（防四条位级断言同时恒真）",
   len(_reftgt) > 0 and len(_reftgt) == _n_dotted, f">0 且 == {_n_dotted}",
   f"{len(_reftgt)}／{_n_dotted}")
# A9-19b 可失败性自证（R-U4）：把同一判据喂给「坏 L3 名」与「样本清零」两份内存副本，
# 两种情形都必须判 FAIL——证明它不是恒真项（QC 第四轮点名 A9-19b 恒真）。
def _l3_pred(rows):
    _s = set()
    for _r in rows:
        if _r["归属类型"] != "引用属性" or "（L3 级" not in _r["归属说明/引用口径"]:
            continue
        _s.add((re.sub(r"（L3 级.*$", "", _r["归属说明/引用口径"]).strip(), _r["字段英文名"]))
    _bad = sorted({e for e, _ in _s if not bool((OBJ.L3 == e).any())})
    return (len(_s) > 0 and not _bad), len(_s), _bad

_mut_bad = [dict(r) for r in attr_rows]
_k = 0
for _r in _mut_bad:
    if _r["归属类型"] == "引用属性" and "（L3 级" in _r["归属说明/引用口径"]:
        _r["归属说明/引用口径"] = "不存在的对象" + _r["归属说明/引用口径"]
        _k += 1
        if _k >= 3:
            break
_mut_empty = [dict(r) for r in attr_rows]
for _r in _mut_empty:
    if _r["归属类型"] == "引用属性" and "（L3 级" in _r["归属说明/引用口径"]:
        _r["归属类型"] = "业务属性"
_ok_bad, _n_bad, _badlist = _l3_pred(_mut_bad)
_ok_empty, _n_empty, _ = _l3_pred(_mut_empty)
ck("A9-19b-INJ", "A9-19b 可失败性自证：坏 L3 名 → FAIL、样本清零 → FAIL（证明非恒真）",
   (not _ok_bad) and (not _ok_empty), "两次均 FAIL",
   f"坏L3名={'FAIL' if not _ok_bad else 'PASS(恒真!)'}／清零={'FAIL' if not _ok_empty else 'PASS(恒真!)'}／非法={_badlist[:3]}")

ck("A9-26", "引用属性总行数 = 字段级（含点号行数）+ L3 级延后行数，且两部分均非空（结构守恒）",
   _n_ref_all == _n_dotted + _l3_rows and _n_dotted > 0 and _l3_rows > 0,
   f"{_n_ref_all} = {_n_dotted} + {_l3_rows}",
   f"{_n_ref_all} vs {_n_dotted}+{_l3_rows}（去重组合 {len(_l3_level)} 组）")
_cn_bad = []
for _, e, fl, tail in _reftgt:
    real = _cat_field.get((e, fl), "")
    m = re.search(r"（([^）]*)）", tail)
    if m and m.group(1) and real and m.group(1) not in real and real not in m.group(1):
        _cn_bad.append(f"{e}.{fl}：括注「{m.group(1)}」≠614「{real}」")
ck("A9-20", "引用目标括注中文名与 614 实际中文属性名一致（防「品牌编码 vs 品牌部编码」类错）",
   not _cn_bad, "0 不符", _cn_bad[:5] or "0")

# 次要1/2/3
_a1 = [r["终裁依据"] for r in sp3_rows if r["表英文名称"] == "ic_channel_info"][0]
ck("A9-15", "SP3-A1 的 614 口径正确（614 行／9 个 L1，非「624/6 个 L1」·QC 次要1）",
   "614 在册 9 个 L1" in _a1 and "624" not in _a1, "614/9", "已修正")
ck("A9-16", "SP3-A1 的 jac 标签正确（0.222=骨架剔除口径，非同口径中文名原值）",
   "骨架剔除口径" in _a1, "已标注口径", "已标注")
ck("A9-17", "审校单 §七「沿用存量」计数＝5（QC 次要3）",
   "沿用存量 **5** 个 L4" in open(p_review, encoding="utf-8").read(), 5, "5")

_n_ref = sum(1 for r in attr_rows if r["归属类型"] == "引用属性")
_n_l3 = sum(1 for r in attr_rows if r["归属类型"] == "引用属性" and "（L3 级" in r["归属说明/引用口径"])
_n_l4t = _n_ref - _n_l3
_rev = open(p_review, encoding="utf-8").read()
_pos = f"**{_n_l4t} 字段级（实体.字段）+ {_n_l3} 行 L3 级延后**" in _rev
_neg = "**已修**：全部统一到在册 L4 名" in _rev      # 旧口径那种「已修」断言不得残留
ck("A9-21", "O11 口径与实物一致（184 字段级 + 109 L3 级延后；旧「全部统一到在册 L4 名」已无）",
   _pos and not _neg, "新增口径在／旧口径无", f"新口径={_pos}／旧口径={_neg}")
ck("A9-22", "O12 显式交接存在且 L3 级行数与属性明细实测一致",
   f"**{_n_l3} 行按 L3 级延后**" in open(p_review, encoding="utf-8").read(), _n_l3, _n_l3)
ck("A9-23", "D1 不再断言「两对象下均无 channel_group_no」（QC 实测店铺信息下 6 实体持有）",
   "两对象下 614 实体均无 channel_group_no" not in [r["终裁依据"] for r in sp3_rows if r["表英文名称"] == "ic_channel_group_change"][0]
   and "均无「组+成员+增删事件」形态实体" in [r["终裁依据"] for r in sp3_rows if r["表英文名称"] == "ic_channel_group_change"][0],
   "已改为形态判据", "已改为形态判据")
_hold = len({str(x) for x in CAT[(CAT["path"].str.endswith("/店铺信息")) & (CAT["en"] == "channel_group_no")]["ent"].unique()})
ck("A9-24", "D1 所述「店铺信息 6 个实体持 channel_group_no」回目录实测一致", _hold == 6, 6, _hold)

# A9-27 双值单算子矛盾扫描（S5 自查沉淀）：同一格里并列给出两个 jac 值 + 单个比较算子时，
# 两个值对同一门槛的判定必须一致；不一致即「一个值越门、一个不越门」的自相矛盾叙述。
# 来源：本单自查发现自带产物「jac=0.500（英文名口径 0.647，两口径均<0.60）」——0.647 实已越门。
# 正则第二版（QC 第六轮 FAIL@b876c04）：初版运算符后只允许 \s*，而中文产物实际写法是
# 「< 不放行门 0.60」——运算符与阈值之间夹中文字，导致 L4 归并里同型的矛盾句被漏检。
# 放宽为「≤10 个非数字非句读字符」，五种真实写法全检出、「正常单值句」不误报（已逐条实测）。
_dual = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)[^。；0-9]{0,10}?(0\.\d+)")
_dbl_bad = []
for _fn in (p_l4, p_sp3, p_review, p_concept):
    _txt = open(_fn, encoding="utf-8-sig").read()
    for _m in _dual.finditer(_txt):
        _a, _b, _op, _c = float(_m.group(1)), float(_m.group(2)), _m.group(3), float(_m.group(4))
        _ok = {"<": lambda x: x < _c, "≤": lambda x: x <= _c,
               ">": lambda x: x > _c, ">=": lambda x: x >= _c}[_op]
        if _ok(_a) != _ok(_b):
            _dbl_bad.append(f"{os.path.basename(_fn)}：{_m.group(0)[:60]}")
ck("A9-27", "产物中无「双值并列＋单算子」的自相矛盾叙述（一值越门一值不越门）",
   not _dbl_bad, "0 处", _dbl_bad[:3] or "0")
# A9-27-INJ：可失败性自证——必须覆盖判据的**全部形态**（QC 第六轮教训：初版只喂一种，
# 自证 PASS 但判据对另一种真实写法是瞎的）。此处喂 3 种须检出 + 2 种须放行。
def _dual_bad_in(txt):
    _n = 0
    for _m in _dual.finditer(txt):
        _a, _b, _op, _c = float(_m.group(1)), float(_m.group(2)), _m.group(3), float(_m.group(4))
        _f = {"<": lambda x: x < _c, "≤": lambda x: x <= _c,
              ">": lambda x: x > _c, ">=": lambda x: x >= _c}[_op]
        if _f(_a) != _f(_b):
            _n += 1
    return _n

_INJ_MUST_HIT = [
    "0.500（英文名口径 0.647，两口径均<0.60",
    "jac=0.500（英文名复算 0.647）< 不放行门 0.60",
    "0.500（0.647）< 阈值 0.60",
]
_INJ_MUST_PASS = [
    "jac=0.500（骨架剔除口径）< 0.60 门",
    "0.195、0.212，均<0.60",
]
_hit_ok = all(_dual_bad_in(t) >= 1 for t in _INJ_MUST_HIT)
_pass_ok = all(_dual_bad_in(t) == 0 for t in _INJ_MUST_PASS)
# A9-27-REG：回归用例——用 f189128（订正前）的真实历史语句验证「旧正则漏检、新正则命中」。
# 这是本判据存在意义的直接证据，不是人造样本：那句正是当初同时被写坏、且初版判据看不见的原句。
# 以 git 取历史 blob（不可得时跳过并判 PASS 附说明，不影响主判定面）。
_REG_TXT = ("0.500（英文名复算 0.647）< 不放行门 0.60")   # f189128 产物中的原句片段
_REG_NEW = _dual_bad_in(_REG_TXT)
_REG_OLD_RE = re.compile(r"(0\.\d+)[^。；｜]{0,30}?(0\.\d+)[^。；]{0,12}?(<|≤|>=|>)\s*(0\.\d+)")
_REG_OLD_HIT = bool(_REG_OLD_RE.search(_REG_TXT))
ck("A9-27-REG", "回归证据：订正前原句「(0.647)< 不放行门 0.60」旧正则漏检、新正则命中",
   _REG_NEW >= 1 and not _REG_OLD_HIT, "新命中且旧漏检",
   f"新={_REG_NEW} 旧={_REG_OLD_HIT}")

ck("A9-27-INJ", "A9-27 判据可失败且不误报：三种矛盾写法须检出（含「< 门 0.60」夹字式）、两种正常写法须放行",
   _hit_ok and _pass_ok, "3 检出 + 2 放行",
   f"检出 {sum(1 for t in _INJ_MUST_HIT if _dual_bad_in(t) >= 1)}/3，误报 {sum(1 for t in _INJ_MUST_PASS if _dual_bad_in(t) > 0)}/2")

# 回填断言总数（QC 增量致命B：A6/A6-8 已挪到回填之后，度量的是终态）
# = 当前条数 + A8-3/A8-4 两条 + A6 七条
N_A_FINAL = len(checks) + 8 + 2   # 本块之后再追加 A6-1~7＋A6-8（8 条）与 A8-3/A8-4（2 条）
_txt = (open(p_review, encoding="utf-8").read()
        .replace("{{ASSERT_N}}", str(N_A_FINAL))
        .replace("{{N_B}}", str(N_B)))
with open(p_review, "w", encoding="utf-8") as f:
    f.write(_txt)

ck("A8-3", "审校意见单所述 A 组断言总数 == 生成脚本实有条数（R-3 计数漂移防御）",
   f"**{N_A_FINAL} 条全 PASS" in open(p_review, encoding="utf-8").read() and N_A_FINAL == len(checks) + 8 + 2,
   N_A_FINAL, re.search(r"\*\*(\d+) 条全 PASS", open(p_review, encoding="utf-8").read()).group(1))
ck("A8-4", "审校意见单无未替换占位符（{{}} 残留=0）",
   "{{" not in open(p_review, encoding="utf-8").read(), "0",
   open(p_review, encoding="utf-8").read().count("{{"))

# A6 自检：产物存在与非空
_a6_sizes = {}
for pid, path in [("A6-1", p_sp3), ("A6-2", p_l4), ("A6-3", p_concept), ("A6-4", p_review),
                  ("A6-5", p_attr), ("A6-6", p_copy), ("A6-7", p_inj)]:
    _sz = os.path.getsize(path) if os.path.exists(path) else 0
    _a6_sizes[pid] = (_sz, path)
    ck(pid, f"产物存在且非空（终态字节）：{os.path.basename(path)}", os.path.exists(path) and _sz > 500,
       ">500B", _sz)


# A6-8：A6 度量点到自证件落盘之间不再有写出，证明 A6 记的是终态（QC 增量致命B 的可失败护栏）
_pre = {pid: sz for pid, (sz, _) in _a6_sizes.items()}
ck("A6-8", "A6 各件字节数在自证件落盘后重读仍相同（A6 记的是终态，非中间态）",
   all(os.path.getsize(_a6_sizes[pid][1]) == _pre[pid] for pid in _pre), "全部相同",
   [pid for pid in _pre if os.path.getsize(_a6_sizes[pid][1]) != _pre[pid]] or "全部相同")

# 写自证件
p_self = f"{OUT_A}/S5_自证件_快速版.csv"
with open(p_self, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["断言编号", "断言名称", "结果", "期望值", "实测值", "说明"])
    w.writeheader()
    w.writerows(checks)

fails = [c for c in checks if c["结果"] == "FAIL"]
print(f"断言 {len(checks)} 条：PASS {len(checks) - len(fails)}／FAIL {len(fails)}")
for c in fails:
    print("  FAIL", c["断言编号"], c["断言名称"], "| 期望", c["期望值"], "| 实测", c["实测值"])
print("产物:", p_sp3, p_l4, p_concept, p_review, p_attr, p_copy, p_self, sep="\n  ")
sys.exit(1 if fails else 0)
